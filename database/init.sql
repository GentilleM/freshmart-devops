-- FreshMart Kigali Supermarket Management System Schema
CREATE TABLE IF NOT EXISTS branches (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(80) NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,
    stock_qty INT NOT NULL DEFAULT 0,
    reorder_level INT NOT NULL DEFAULT 10
);

CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    phone VARCHAR(30) UNIQUE NOT NULL,
    loyalty_points INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sales (
    id SERIAL PRIMARY KEY,
    branch_id INT REFERENCES branches(id),
    product_id INT REFERENCES products(id),
    customer_id INT REFERENCES customers(id) NULL,
    quantity INT NOT NULL,
    total_amount NUMERIC(10, 2) NOT NULL,
    sold_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS supplier_orders (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id),
    supplier_name VARCHAR(120) NOT NULL,
    quantity INT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    ordered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed Kigali Branches
INSERT INTO branches (name, district) VALUES
('FreshMart Downtown', 'Nyarugenge'),
('FreshMart Kimironko', 'Gasabo'),
('FreshMart Kicukiro Centre', 'Kicukiro')
ON CONFLICT DO NOTHING;

-- Seed Initial Products
INSERT INTO products (sku, name, category, unit_price, stock_qty, reorder_level) VALUES
('FM-1001', 'Inyange Fresh Milk 1L', 'Dairy', 1200.00, 150, 30),
('FM-1002', 'Rwanda Mountain Coffee 500g', 'Beverages', 6500.00, 60, 15),
('FM-1003', 'Basmati Rice 5kg', 'Grains', 9500.00, 85, 20),
('FM-1004', 'Azam Wheat Flour 2kg', 'Baking', 2800.00, 120, 25)
ON CONFLICT DO NOTHING;

-- Seed Sample Loyalty Customer
INSERT INTO customers (full_name, phone, loyalty_points) VALUES
('Aline Uwase', '+250788123456', 250)
ON CONFLICT DO NOTHING;
