-- init.sql: Create transactional source tables

CREATE TABLE IF NOT EXISTS payments (
    payment_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL,
    payment_method VARCHAR(50),
    amount DECIMAL(10, 2) NOT NULL,
    payment_status VARCHAR(20),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS shipments (
    shipment_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL,
    carrier VARCHAR(50),
    tracking_number VARCHAR(100),
    shipment_status VARCHAR(50),
    shipped_date TIMESTAMP
);

-- Insert some dummy data to ensure the tables are populated
INSERT INTO payments (order_id, payment_method, amount, payment_status, payment_date)
SELECT 
    (random() * 5000 + 1)::INT,
    (ARRAY['Credit Card', 'PayPal', 'Debit Card', 'Cash'])[floor(random() * 4 + 1)],
    (random() * 500)::DECIMAL(10, 2),
    (ARRAY['Completed', 'Pending', 'Failed'])[floor(random() * 3 + 1)],
    NOW() - (random() * 365 || ' days')::interval
FROM generate_series(1, 1000);

INSERT INTO shipments (order_id, carrier, tracking_number, shipment_status, shipped_date)
SELECT 
    (random() * 5000 + 1)::INT,
    (ARRAY['FedEx', 'UPS', 'USPS', 'DHL'])[floor(random() * 4 + 1)],
    md5(random()::text),
    (ARRAY['Shipped', 'In Transit', 'Delivered'])[floor(random() * 3 + 1)],
    NOW() - (random() * 365 || ' days')::interval
FROM generate_series(1, 1000);
