-- Drop tables if rebuilding (safe for development)
DROP TABLE IF EXISTS order_reviews CASCADE;
DROP TABLE IF EXISTS order_payments CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS sellers CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    customer_id         VARCHAR(50) PRIMARY KEY,
    customer_city       VARCHAR(100),
    customer_state      CHAR(2),
    created_at          TIMESTAMP DEFAULT NOW()
);

CREATE TABLE sellers (
    seller_id           VARCHAR(50) PRIMARY KEY,
    seller_city         VARCHAR(100),
    seller_state        CHAR(2),
    created_at          TIMESTAMP DEFAULT NOW()
);

CREATE TABLE products (
    product_id          VARCHAR(50) PRIMARY KEY,
    category_name       VARCHAR(100),
    name_length         INTEGER,
    description_length  INTEGER,
    photos_qty          INTEGER,
    weight_g            NUMERIC(10,2),
    created_at          TIMESTAMP DEFAULT NOW()
);

CREATE TABLE orders (
    order_id            VARCHAR(50) PRIMARY KEY,
    customer_id         VARCHAR(50) REFERENCES customers(customer_id),
    order_status        VARCHAR(20) NOT NULL,
    purchase_timestamp  TIMESTAMP,
    approved_timestamp  TIMESTAMP,
    delivered_timestamp TIMESTAMP,
    estimated_delivery  TIMESTAMP,
    created_at          TIMESTAMP DEFAULT NOW()
);

CREATE TABLE order_items (
    order_id            VARCHAR(50) REFERENCES orders(order_id),
    order_item_seq      INTEGER,
    product_id          VARCHAR(50) REFERENCES products(product_id),
    seller_id           VARCHAR(50) REFERENCES sellers(seller_id),
    price               NUMERIC(10,2) NOT NULL,
    freight_value       NUMERIC(10,2),
    PRIMARY KEY (order_id, order_item_seq)
);

CREATE TABLE order_payments (
    order_id            VARCHAR(50) REFERENCES orders(order_id),
    payment_seq         INTEGER,
    payment_type        VARCHAR(20),
    installments        INTEGER,
    payment_value       NUMERIC(10,2),
    PRIMARY KEY (order_id, payment_seq)
);

CREATE TABLE order_reviews (
    review_id           VARCHAR(50),
    order_id            VARCHAR(50) REFERENCES orders(order_id),
    review_score        INTEGER CHECK (review_score BETWEEN 1 AND 5),
    review_comment      TEXT,
    created_at          TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (review_id, order_id)
);

-- Indexes for common query patterns
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_status ON orders(order_status);
CREATE INDEX idx_orders_purchase ON orders(purchase_timestamp);
CREATE INDEX idx_items_product ON order_items(product_id);
CREATE INDEX idx_items_seller ON order_items(seller_id);