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
# 1. CUSTOMER DISTRIBUTION BY STATE
# --------------------------------------------------

query = """
SELECT
    c.customer_state,

    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,

    COUNT(DISTINCT o.order_id) AS delivered_orders

FROM customers c

JOIN orders o
    ON c.customer_id = o.customer_id

WHERE o.order_status = 'delivered'

GROUP BY c.customer_state

ORDER BY unique_customers DESC;
"""

result = run_query(query)

print("\n========== 1. CUSTOMER DISTRIBUTION BY STATE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 2. PRODUCT REVENUE BY CUSTOMER STATE
# --------------------------------------------------

query = """
SELECT
    c.customer_state,

    COUNT(DISTINCT o.order_id) AS delivered_orders,

    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,

    ROUND(SUM(oi.price), 2) AS product_revenue,

    ROUND(
        SUM(oi.price) * 1.0 / COUNT(DISTINCT o.order_id),
        2
    ) AS average_order_value

FROM orders o

JOIN customers c
    ON o.customer_id = c.customer_id

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'delivered'

GROUP BY c.customer_state

ORDER BY product_revenue DESC;
"""

result = run_query(query)

print("\n========== 2. PRODUCT REVENUE BY CUSTOMER STATE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 3. TOP 10 CUSTOMER STATES BY PRODUCT REVENUE
# --------------------------------------------------

print("\n========== 3. TOP 10 CUSTOMER STATES ==========")
print(result.head(10).to_string(index=False))


# --------------------------------------------------
# 4. SELLER DISTRIBUTION BY STATE
# --------------------------------------------------

query = """
SELECT
    seller_state,

    COUNT(*) AS total_sellers

FROM sellers

GROUP BY seller_state

ORDER BY total_sellers DESC;
"""

result = run_query(query)

print("\n========== 4. SELLER DISTRIBUTION BY STATE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 5. PRODUCT REVENUE BY SELLER STATE
# --------------------------------------------------

query = """
SELECT
    s.seller_state,

    COUNT(DISTINCT s.seller_id) AS active_sellers,

    COUNT(DISTINCT oi.order_id) AS delivered_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(oi.price), 2) AS product_revenue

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

print("\n========== 5. PRODUCT REVENUE BY SELLER STATE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 6. CUSTOMER STATE VS SELLER STATE
# --------------------------------------------------

query = """
SELECT
    c.customer_state,
    s.seller_state,

    COUNT(DISTINCT oi.order_id) AS delivered_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(oi.price), 2) AS product_revenue

FROM order_items oi

JOIN orders o
    ON oi.order_id = o.order_id

JOIN customers c
    ON o.customer_id = c.customer_id

JOIN sellers s
    ON oi.seller_id = s.seller_id

WHERE o.order_status = 'delivered'

GROUP BY
    c.customer_state,
    s.seller_state

ORDER BY product_revenue DESC

LIMIT 20;
"""

result = run_query(query)

print("\n========== 6. TOP 20 CUSTOMER-SELLER STATE PAIRS ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 7. LOCAL VS CROSS-STATE PRODUCT REVENUE
# --------------------------------------------------

query = """
SELECT
    CASE
        WHEN c.customer_state = s.seller_state
        THEN 'Same state'
        ELSE 'Different states'
    END AS transaction_type,

    COUNT(DISTINCT oi.order_id) AS delivered_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(oi.price), 2) AS product_revenue,

    ROUND(
        100.0 * SUM(oi.price) /
        (SELECT SUM(oi2.price)
         FROM order_items oi2
         JOIN orders o2 ON oi2.order_id = o2.order_id
         WHERE o2.order_status = 'delivered'),
        2
    ) AS revenue_percentage

FROM order_items oi

JOIN orders o
    ON oi.order_id = o.order_id

JOIN customers c
    ON o.customer_id = c.customer_id

JOIN sellers s
    ON oi.seller_id = s.seller_id

WHERE o.order_status = 'delivered'

GROUP BY transaction_type

ORDER BY product_revenue DESC;
"""

result = run_query(query)

print("\n========== 7. SAME-STATE VS CROSS-STATE SALES ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 8. TOP 10 CUSTOMER STATES BY AVERAGE ORDER VALUE
# --------------------------------------------------

query = """
SELECT
    c.customer_state,

    COUNT(DISTINCT o.order_id) AS delivered_orders,

    ROUND(SUM(oi.price), 2) AS product_revenue,

    ROUND(
        SUM(oi.price) * 1.0 / COUNT(DISTINCT o.order_id),
        2
    ) AS average_order_value

FROM orders o

JOIN customers c
    ON o.customer_id = c.customer_id

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'delivered'

GROUP BY c.customer_state

HAVING COUNT(DISTINCT o.order_id) >= 100

ORDER BY average_order_value DESC

LIMIT 10;
"""

result = run_query(query)

print("\n========== 8. TOP 10 STATES BY AVERAGE ORDER VALUE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# COMPLETION
# --------------------------------------------------

print("\n========== GEOGRAPHIC ANALYSIS COMPLETED ==========")