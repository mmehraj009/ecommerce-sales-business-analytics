import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text

# ==================================================
# DATABASE CONNECTION
# ==================================================

BASE_PATH = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_PATH / "database" / "ecommerce.db"

engine = create_engine(f"sqlite:///{DATABASE_PATH}")


# ==================================================
# 1. CUSTOMER OVERVIEW
# ==================================================

customer_overview_query = """

SELECT

    COUNT(DISTINCT c.customer_unique_id)
        AS total_unique_customers,

    COUNT(DISTINCT o.order_id)
        AS total_delivered_orders,

    ROUND(
        COUNT(DISTINCT o.order_id) * 1.0 /
        COUNT(DISTINCT c.customer_unique_id),
        2
    ) AS average_orders_per_customer

FROM customers c

JOIN orders o
    ON c.customer_id = o.customer_id

WHERE o.order_status = 'delivered';

"""


# ==================================================
# 2. REPEAT CUSTOMER ANALYSIS
# ==================================================

repeat_customer_query = """

WITH customer_orders AS (

    SELECT

        c.customer_unique_id,

        COUNT(DISTINCT o.order_id) AS order_count

    FROM customers c

    JOIN orders o
        ON c.customer_id = o.customer_id

    WHERE o.order_status = 'delivered'

    GROUP BY c.customer_unique_id

)

SELECT

    COUNT(*) AS total_customers,

    SUM(
        CASE WHEN order_count > 1
        THEN 1 ELSE 0 END
    ) AS repeat_customers,

    SUM(
        CASE WHEN order_count = 1
        THEN 1 ELSE 0 END
    ) AS one_time_customers,

    ROUND(
        SUM(
            CASE WHEN order_count > 1
            THEN 1.0 ELSE 0 END
        ) * 100.0 / COUNT(*),
        2
    ) AS repeat_customer_percentage

FROM customer_orders;

"""


# ==================================================
# 3. TOP 10 CUSTOMERS BY SPENDING
# ==================================================

top_customers_query = """

SELECT

    c.customer_unique_id,

    COUNT(DISTINCT o.order_id) AS total_orders,

    ROUND(SUM(oi.price), 2) AS total_spending

FROM customers c

JOIN orders o
    ON c.customer_id = o.customer_id

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'delivered'

GROUP BY c.customer_unique_id

ORDER BY total_spending DESC

LIMIT 10;

"""


# ==================================================
# 4. CUSTOMER REVENUE CONTRIBUTION
# ==================================================

customer_revenue_query = """

WITH customer_revenue AS (

    SELECT

        c.customer_unique_id,

        SUM(oi.price) AS revenue

    FROM customers c

    JOIN orders o
        ON c.customer_id = o.customer_id

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'delivered'

    GROUP BY c.customer_unique_id

)

SELECT

    COUNT(*) AS total_customers,

    ROUND(SUM(revenue), 2) AS total_revenue,

    ROUND(AVG(revenue), 2) AS average_customer_revenue,

    ROUND(MAX(revenue), 2) AS highest_customer_revenue

FROM customer_revenue;

"""


# ==================================================
# EXECUTE CUSTOMER ANALYSIS
# ==================================================

with engine.connect() as connection:

    print("\n========== CUSTOMER OVERVIEW ==========")

    overview = pd.read_sql(
        text(customer_overview_query),
        connection
    )

    print(overview.to_string(index=False))


    print("\n========== REPEAT CUSTOMER ANALYSIS ==========")

    repeat = pd.read_sql(
        text(repeat_customer_query),
        connection
    )

    print(repeat.to_string(index=False))


    print("\n========== TOP 10 CUSTOMERS ==========")

    top_customers = pd.read_sql(
        text(top_customers_query),
        connection
    )

    print(top_customers.to_string(index=False))


    print("\n========== CUSTOMER REVENUE CONTRIBUTION ==========")

    revenue = pd.read_sql(
        text(customer_revenue_query),
        connection
    )

    print(revenue.to_string(index=False))


print("\n========== CUSTOMER ANALYSIS COMPLETED ==========")