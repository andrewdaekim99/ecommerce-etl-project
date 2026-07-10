-- Total Revenue by Month
SELECT 
    DATE_TRUNC('month', o.purchase_timestamp) AS month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.price + oi.freight_value)::NUMERIC, 2) AS gross_revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
    AND o.purchase_timestamp IS NOT NULL
GROUP BY 1
ORDER BY 1;

-- Average Fulfillment Time by Seller State
SELECT 
    s.seller_state,
    COUNT(DISTINCT o.order_id) AS orders_fulfilled,
    ROUND(AVG(
        EXTRACT(EPOCH FROM (o.delivered_timestamp - o.purchase_timestamp)) / 86400
    )::NUMERIC, 1) AS avg_days_to_deliver
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN sellers s ON oi.seller_id = s.seller_id
WHERE o.order_status = 'delivered'
    AND o.delivered_timestamp IS NOT NULL   
    AND o.purchase_timestamp IS NOT NULL
GROUP BY 1
HAVING COUNT(DISTINCT o.order_id) > 50
ORDER BY avg_days_to_deliver;

-- Top 10 Product Categories by Revenue
SELECT
    COALESCE(p.category_name, 'Unknown') AS category,
    COUNT(DISTINCT oi.order_id) AS order_count,
    ROUND(SUM(oi.price)::NUMERIC, 2) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY total_revenue DESC
LIMIT 10;

-- Late Delivery Rate by Month
SELECT 
    DATE_TRUNC('month', purchase_timestamp) AS month,
    COUNT(*) AS total_delivered,
    SUM(CASE WHEN delivered_timestamp > estimated_delivery THEN 1 ELSE 0 END) AS late_count,
    ROUND(100.0 * SUM(CASE WHEN delivered_timestamp > estimated_delivery THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM orders
WHERE order_status = 'delivered'
    AND delivered_timestamp IS NOT NULL
    AND estimated_delivery IS NOT NULL
    AND purchase_timestamp IS NOT NULL
GROUP BY 1
ORDER BY 1;

-- Customer Repeat Purchase Rate
WITH order_counts AS (
    SELECT customer_id, COUNT(*) AS num_orders
    FROM orders
    WHERE order_status NOT IN ('canceled', 'unavailable')
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN num_orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN num_orders > 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS repeat_rate_pct
FROM order_counts;

