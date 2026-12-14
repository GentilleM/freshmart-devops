import os
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

@pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS", "false").lower() != "true",
    reason="Set RUN_DB_TESTS=true when PostgreSQL test instance is running"
)
def test_pos_sale_and_daily_report_flow():
    products = client.get("/api/products").json()
    assert len(products) >= 1
    first_product = products[0]

    sale_resp = client.post(
        "/api/pos/sales",
        json={
            "branch_id": 1,
            "product_id": first_product["id"],
            "quantity": 1,
            "customer_phone": "+250788123456"
        }
    )
    assert sale_resp.status_code == 201
    assert sale_resp.json()["total_amount"] == float(first_product["unit_price"])

    report_resp = client.get("/api/reports/daily-sales")
    assert report_resp.status_code == 200
