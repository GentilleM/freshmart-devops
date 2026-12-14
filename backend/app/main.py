import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from app.database import get_db_connection

app = FastAPI(title="FreshMart Supermarket API", version=os.getenv("APP_VERSION", "1.0.0"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class SaleRequest(BaseModel):
    branch_id: int = Field(..., gt=0)
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    customer_phone: Optional[str] = None

class SupplierOrderRequest(BaseModel):
    product_id: int = Field(..., gt=0)
    supplier_name: str = Field(..., min_length=2)
    quantity: int = Field(..., gt=0)

def calculate_loyalty_points(amount_rwf: float) -> int:
    # 1 loyalty point per 1,000 RWF spent
    return int(amount_rwf // 1000)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "freshmart-api", "version": app.version}

@app.get("/api/branches")
def list_branches():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, district FROM branches ORDER BY id;")
            return cur.fetchall()
    finally:
        conn.close()

@app.get("/api/products")
def list_products():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM products ORDER BY id;")
            return cur.fetchall()
    finally:
        conn.close()

@app.post("/api/pos/sales", status_code=201)
def record_pos_sale(sale: SaleRequest):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, unit_price, stock_qty FROM products WHERE id = %s;", (sale.product_id,))
            product = cur.fetchone()
            if not product:
                raise HTTPException(status_code=404, detail="Product not found")
            if product["stock_qty"] < sale.quantity:
                raise HTTPException(status_code=400, detail="Insufficient stock")

            total_amount = float(product["unit_price"]) * sale.quantity
            customer_id = None
            points_earned = 0

            if sale.customer_phone:
                cur.execute("SELECT id FROM customers WHERE phone = %s;", (sale.customer_phone,))
                cust = cur.fetchone()
                if cust:
                    customer_id = cust["id"]
                    points_earned = calculate_loyalty_points(total_amount)
                    cur.execute(
                        "UPDATE customers SET loyalty_points = loyalty_points + %s WHERE id = %s;",
                        (points_earned, customer_id),
                    )

            cur.execute(
                "UPDATE products SET stock_qty = stock_qty - %s WHERE id = %s;",
                (sale.quantity, sale.product_id),
            )
            cur.execute(
                '''
                INSERT INTO sales (branch_id, product_id, customer_id, quantity, total_amount)
                VALUES (%s, %s, %s, %s, %s) RETURNING id, sold_at;
                ''',
                (sale.branch_id, sale.product_id, customer_id, sale.quantity, total_amount),
            )
            record = cur.fetchone()
            conn.commit()
            return {
                "sale_id": record["id"],
                "total_amount": total_amount,
                "loyalty_points_earned": points_earned,
                "sold_at": str(record["sold_at"]),
            }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        conn.close()

@app.post("/api/suppliers/orders", status_code=201)
def create_supplier_order(order: SupplierOrderRequest):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                '''
                INSERT INTO supplier_orders (product_id, supplier_name, quantity)
                VALUES (%s, %s, %s) RETURNING id, status, ordered_at;
                ''',
                (order.product_id, order.supplier_name, order.quantity),
            )
            created = cur.fetchone()
            conn.commit()
            return dict(created)
    finally:
        conn.close()

@app.get("/api/reports/daily-sales")
def daily_sales_report():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                '''
                SELECT b.name AS branch, COUNT(s.id) AS transactions,
                       COALESCE(SUM(s.total_amount), 0) AS revenue_rwf
                FROM branches b
                LEFT JOIN sales s ON b.id = s.branch_id AND DATE(s.sold_at) = CURRENT_DATE
                GROUP BY b.name
                ORDER BY b.name;
                '''
            )
            return cur.fetchall()
    finally:
        conn.close()
