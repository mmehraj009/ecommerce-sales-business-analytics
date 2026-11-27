import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "database" / "ecommerce.db"

if not DATABASE_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DATABASE_PATH}")

engine = create_engine(f"sqlite:///{DATABASE_PATH}")

print(f"Connected to database: {DATABASE_PATH}")


def run_query(query):
    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)


# --------------------------------------------------
# 1. OVERALL SELLER PERFORMANCE
# --------------------------------------------------

query = """
SELECT
    COUNT(DISTINCT seller_id) AS total_sellers,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(price), 2) AS total_product_revenue,
    ROUND(AVG(price), 2) AS average_item_price
FROM order_items;
"""

result = run_query(query)

print("\n========== 1. OVERALL SELLER PERFORMANCE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 2. TOP 15 SELLERS BY PRODUCT REVENUE
# --------------------------------------------------

query = """
SELECT
    oi.seller_id,
    s.seller_state,

    COUNT(DISTINCT oi.order_id) AS total_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(oi.price), 2) AS product_revenue,

    ROUND(AVG(oi.price), 2) AS average_item_price

FROM order_items oi

JOIN sellers s
    ON oi.seller_id = s.seller_id

JOIN orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY oi.seller_id, s.seller_state

ORDER BY product_revenue DESC

LIMIT 15;
"""

result = run_query(query)

print("\n========== 2. TOP 15 SELLERS BY PRODUCT REVENUE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 3. TOP 15 SELLERS BY NUMBER OF DELIVERED ORDERS
# --------------------------------------------------

query = """
SELECT
    oi.seller_id,
    s.seller_state,

    COUNT(DISTINCT oi.order_id) AS total_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(oi.price), 2) AS product_revenue

FROM order_items oi

JOIN sellers s
    ON oi.seller_id = s.seller_id

JOIN orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY oi.seller_id, s.seller_state

ORDER BY total_orders DESC

LIMIT 15;
"""

result = run_query(query)

print("\n========== 3. TOP 15 SELLERS BY ORDER COUNT ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 4. SELLER PERFORMANCE BY STATE
# --------------------------------------------------

query = """
SELECT
    s.seller_state,

    COUNT(DISTINCT s.seller_id) AS total_sellers,

    COUNT(DISTINCT oi.order_id) AS total_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(oi.price), 2) AS product_revenue,

    ROUND(AVG(oi.price), 2) AS average_item_price

FROM order_items oi

JOIN sellers s
    ON oi.seller_id = s.seller_id

JOIN orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY s.seller_state

ORDER BY product_revenue DESC;
"""

result = run_query(query)

print("\n========== 4. SELLER PERFORMANCE BY STATE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 5. SELLER DELIVERY PERFORMANCE
# --------------------------------------------------

# First aggregate delivery data at the order level.
# Then attribute each order's delivery outcome to
# the sellers who supplied items in that order.

query = """
WITH order_delivery AS (
    SELECT
        order_id,

        julianday(order_delivered_customer_date)
        - julianday(order_purchase_timestamp)
        AS delivery_days,

        julianday(order_delivered_customer_date)
        - julianday(order_estimated_delivery_date)
        AS delay_days

    FROM orders

    WHERE
        order_status = 'delivered'
        AND order_purchase_timestamp IS NOT NULL
        AND order_delivered_customer_date IS NOT NULL
        AND order_estimated_delivery_date IS NOT NULL
),

seller_orders AS (
    SELECT DISTINCT
        seller_id,
        order_id
    FROM order_items
)

SELECT
    so.seller_id,
    s.seller_state,

    COUNT(*) AS delivered_orders,

    ROUND(AVG(od.delivery_days), 2)
        AS average_delivery_days,

    ROUND(AVG(od.delay_days), 2)
        AS average_delivery_delay_days,

    SUM(CASE WHEN od.delay_days > 0 THEN 1 ELSE 0 END)
        AS late_orders,

    ROUND(
        100.0 * SUM(
            CASE WHEN od.delay_days > 0 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS late_delivery_percentage

FROM seller_orders so

JOIN order_delivery od
    ON so.order_id = od.order_id

JOIN sellers s
    ON so.seller_id = s.seller_id

GROUP BY so.seller_id, s.seller_state

HAVING COUNT(*) >= 10

ORDER BY late_delivery_percentage DESC

LIMIT 15;
"""

result = run_query(query)

print("\n========== 5. SELLERS WITH HIGHEST LATE DELIVERY RATES ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 6. SELLER CUSTOMER REVIEW PERFORMANCE
# --------------------------------------------------

# Average review scores are calculated at the
# seller-order level to avoid multiplying reviews
# when an order contains multiple items from a seller.

query = """
WITH order_reviews AS (
    SELECT
        r.order_id,
        AVG(r.review_score) AS average_order_review_score
    FROM reviews r
    JOIN orders o
        ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY r.order_id
),

seller_orders AS (
    SELECT DISTINCT
        seller_id,
        order_id
    FROM order_items
)

SELECT
    so.seller_id,
    s.seller_state,

    COUNT(*) AS reviewed_orders,

    ROUND(AVG(ore.average_order_review_score), 2)
        AS average_review_score,

    SUM(
        CASE WHEN ore.average_order_review_score <= 2
        THEN 1 ELSE 0 END
    ) AS negative_review_orders

FROM seller_orders so

JOIN order_reviews ore
    ON so.order_id = ore.order_id

JOIN sellers s
    ON so.seller_id = s.seller_id

GROUP BY so.seller_id, s.seller_state

HAVING COUNT(*) >= 10

ORDER BY average_review_score ASC

LIMIT 15;
"""

result = run_query(query)

print("\n========== 6. SELLERS WITH LOWEST REVIEW SCORES ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 7. TOP SELLERS BY REVENUE WITH REVIEW SCORES
# --------------------------------------------------

query = """
WITH seller_revenue AS (
    SELECT
        oi.seller_id,

        COUNT(DISTINCT oi.order_id) AS delivered_orders,

        ROUND(SUM(oi.price), 2) AS product_revenue

    FROM order_items oi

    JOIN orders o
        ON oi.order_id = o.order_id

    WHERE o.order_status = 'delivered'

    GROUP BY oi.seller_id
),

order_reviews AS (
    SELECT
        r.order_id,
        AVG(r.review_score) AS average_order_review_score

    FROM reviews r

    JOIN orders o
        ON r.order_id = o.order_id

    WHERE o.order_status = 'delivered'

    GROUP BY r.order_id
),

seller_reviews AS (
    SELECT
        so.seller_id,

        ROUND(AVG(ore.average_order_review_score), 2)
            AS average_review_score

    FROM (
        SELECT DISTINCT seller_id, order_id
        FROM order_items
    ) so

    JOIN order_reviews ore
        ON so.order_id = ore.order_id

    GROUP BY so.seller_id
)

SELECT
    sr.seller_id,
    s.seller_state,
    sr.delivered_orders,
    sr.product_revenue,
    svr.average_review_score

FROM seller_revenue sr

JOIN sellers s
    ON sr.seller_id = s.seller_id

LEFT JOIN seller_reviews svr
    ON sr.seller_id = svr.seller_id

ORDER BY sr.product_revenue DESC

LIMIT 15;
"""

result = run_query(query)

print("\n========== 7. TOP SELLERS WITH CUSTOMER RATINGS ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# COMPLETION
# --------------------------------------------------

print("\n========== SELLER ANALYSIS COMPLETED ==========")