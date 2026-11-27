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
# 1. OVERALL DELIVERY PERFORMANCE
# --------------------------------------------------

query = """
WITH delivery_data AS (
    SELECT
        order_id,
        julianday(order_delivered_customer_date)
            - julianday(order_purchase_timestamp) AS actual_delivery_days,

        julianday(order_estimated_delivery_date)
            - julianday(order_purchase_timestamp) AS estimated_delivery_days,

        julianday(order_delivered_customer_date)
            - julianday(order_estimated_delivery_date) AS delivery_delay_days

    FROM orders
    WHERE
        order_status = 'delivered'
        AND order_purchase_timestamp IS NOT NULL
        AND order_delivered_customer_date IS NOT NULL
        AND order_estimated_delivery_date IS NOT NULL
)

SELECT
    COUNT(*) AS orders_analysed,

    ROUND(AVG(actual_delivery_days), 2)
        AS average_actual_delivery_days,

    ROUND(AVG(estimated_delivery_days), 2)
        AS average_estimated_delivery_days,

    ROUND(AVG(delivery_delay_days), 2)
        AS average_delivery_delay_days,

    SUM(CASE WHEN delivery_delay_days > 0 THEN 1 ELSE 0 END)
        AS late_orders,

    SUM(CASE WHEN delivery_delay_days <= 0 THEN 1 ELSE 0 END)
        AS on_time_or_early_orders,

    ROUND(
        100.0 * SUM(
            CASE WHEN delivery_delay_days > 0 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS late_delivery_percentage

FROM delivery_data;
"""

result = run_query(query)

print("\n========== 1. OVERALL DELIVERY PERFORMANCE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 2. DELIVERY DELAY DISTRIBUTION
# --------------------------------------------------

query = """
WITH delivery_data AS (
    SELECT
        julianday(order_delivered_customer_date)
        - julianday(order_estimated_delivery_date)
        AS delay_days
    FROM orders
    WHERE
        order_status = 'delivered'
        AND order_delivered_customer_date IS NOT NULL
        AND order_estimated_delivery_date IS NOT NULL
)

SELECT
    CASE
        WHEN delay_days <= 0 THEN 'On time or early'
        WHEN delay_days <= 3 THEN '1-3 days late'
        WHEN delay_days <= 7 THEN '4-7 days late'
        WHEN delay_days <= 14 THEN '8-14 days late'
        ELSE 'More than 14 days late'
    END AS delivery_category,

    COUNT(*) AS order_count,

    ROUND(
        100.0 * COUNT(*) / (SELECT COUNT(*) FROM delivery_data),
        2
    ) AS percentage

FROM delivery_data
GROUP BY delivery_category
ORDER BY
    CASE delivery_category
        WHEN 'On time or early' THEN 1
        WHEN '1-3 days late' THEN 2
        WHEN '4-7 days late' THEN 3
        WHEN '8-14 days late' THEN 4
        ELSE 5
    END;
"""

result = run_query(query)

print("\n========== 2. DELIVERY DELAY DISTRIBUTION ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 3. DELIVERY PERFORMANCE BY CUSTOMER STATE
# --------------------------------------------------

query = """
WITH delivery_data AS (
    SELECT
        c.customer_state,

        julianday(o.order_delivered_customer_date)
        - julianday(o.order_purchase_timestamp)
        AS actual_delivery_days,

        julianday(o.order_delivered_customer_date)
        - julianday(o.order_estimated_delivery_date)
        AS delay_days

    FROM orders o

    JOIN customers c
        ON o.customer_id = c.customer_id

    WHERE
        o.order_status = 'delivered'
        AND o.order_purchase_timestamp IS NOT NULL
        AND o.order_delivered_customer_date IS NOT NULL
        AND o.order_estimated_delivery_date IS NOT NULL
)

SELECT
    customer_state,

    COUNT(*) AS delivered_orders,

    ROUND(AVG(actual_delivery_days), 2)
        AS average_delivery_days,

    ROUND(AVG(delay_days), 2)
        AS average_delivery_delay_days,

    SUM(CASE WHEN delay_days > 0 THEN 1 ELSE 0 END)
        AS late_orders,

    ROUND(
        100.0 * SUM(
            CASE WHEN delay_days > 0 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS late_delivery_percentage

FROM delivery_data
GROUP BY customer_state
ORDER BY late_delivery_percentage DESC;
"""

result = run_query(query)

print("\n========== 3. DELIVERY PERFORMANCE BY STATE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 4. FIVE STATES WITH THE HIGHEST LATE DELIVERY RATE
# --------------------------------------------------

print("\n========== 4. FIVE STATES WITH HIGHEST LATE RATE ==========")
print(result.head(5).to_string(index=False))


# --------------------------------------------------
# 5. FIVE STATES WITH THE LOWEST LATE DELIVERY RATE
# --------------------------------------------------

print("\n========== 5. FIVE STATES WITH LOWEST LATE RATE ==========")
print(result.tail(5).sort_values(
    "late_delivery_percentage"
).to_string(index=False))


# --------------------------------------------------
# 6. MONTHLY DELIVERY PERFORMANCE
# --------------------------------------------------

query = """
WITH delivery_data AS (
    SELECT
        strftime('%Y-%m', order_purchase_timestamp) AS purchase_month,

        julianday(order_delivered_customer_date)
        - julianday(order_purchase_timestamp)
        AS actual_delivery_days,

        julianday(order_delivered_customer_date)
        - julianday(order_estimated_delivery_date)
        AS delay_days

    FROM orders

    WHERE
        order_status = 'delivered'
        AND order_purchase_timestamp IS NOT NULL
        AND order_delivered_customer_date IS NOT NULL
        AND order_estimated_delivery_date IS NOT NULL
)

SELECT
    purchase_month,

    COUNT(*) AS delivered_orders,

    ROUND(AVG(actual_delivery_days), 2)
        AS average_delivery_days,

    ROUND(AVG(delay_days), 2)
        AS average_delivery_delay_days,

    ROUND(
        100.0 * SUM(
            CASE WHEN delay_days > 0 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS late_delivery_percentage

FROM delivery_data
GROUP BY purchase_month
ORDER BY purchase_month;
"""

result = run_query(query)

print("\n========== 6. MONTHLY DELIVERY PERFORMANCE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# COMPLETION
# --------------------------------------------------

print("\n========== DELIVERY ANALYSIS COMPLETED ==========")