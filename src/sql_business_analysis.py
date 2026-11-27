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
# 1. OVERALL BUSINESS PERFORMANCE
# ==================================================

summary_query = """
SELECT
    COUNT(*) AS total_orders,

    SUM(
        CASE WHEN order_status = 'delivered'
        THEN 1 ELSE 0 END
    ) AS delivered_orders,

    SUM(
        CASE WHEN order_status = 'canceled'
        THEN 1 ELSE 0 END
    ) AS canceled_orders

FROM orders;
"""


# ==================================================
# 2. REVENUE ANALYSIS
# ==================================================

revenue_query = """
SELECT

    ROUND(SUM(oi.price), 2)
        AS product_revenue,

    ROUND(SUM(oi.freight_value), 2)
        AS freight_revenue,

    ROUND(SUM(oi.price + oi.freight_value), 2)
        AS total_order_value,

    COUNT(DISTINCT o.order_id)
        AS delivered_orders,

    ROUND(
        SUM(oi.price) /
        COUNT(DISTINCT o.order_id),
        2
    ) AS average_order_value

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'delivered';
"""


# ==================================================
# 3. MONTHLY SALES ANALYSIS
# ==================================================

monthly_query = """
SELECT

    strftime('%Y-%m', o.order_purchase_timestamp)
        AS sales_month,

    COUNT(DISTINCT o.order_id)
        AS total_orders,

    ROUND(SUM(oi.price), 2)
        AS product_revenue,

    ROUND(SUM(oi.freight_value), 2)
        AS freight_revenue

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'delivered'

GROUP BY sales_month

ORDER BY sales_month;
"""


# ==================================================
# 4. PRODUCT CATEGORY PERFORMANCE
# ==================================================

category_query = """
SELECT

    COALESCE(
        ct.product_category_name_english,

        CASE
            WHEN p.product_category_name = 'unknown'
            THEN 'Unknown'

            WHEN p.product_category_name IS NULL
            THEN 'Unknown'

            ELSE p.product_category_name
        END
    ) AS product_category,

    COUNT(oi.order_item_id)
        AS items_sold,

    COUNT(DISTINCT o.order_id)
        AS total_orders,

    ROUND(SUM(oi.price), 2)
        AS product_revenue,

    ROUND(AVG(oi.price), 2)
        AS average_selling_price,

    ROUND(
        SUM(oi.price) * 100.0 /
        (
            SELECT SUM(oi2.price)

            FROM orders o2

            JOIN order_items oi2
                ON o2.order_id = oi2.order_id

            WHERE o2.order_status = 'delivered'
        ),
        2
    ) AS revenue_percentage

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

JOIN products p
    ON oi.product_id = p.product_id

LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name

WHERE o.order_status = 'delivered'

GROUP BY product_category

ORDER BY product_revenue DESC

LIMIT 15;
"""


# ==================================================
# EXECUTE ALL BUSINESS ANALYSIS QUERIES
# ==================================================

with engine.connect() as connection:

    # 1. Overall Business Performance

    print("\n========== OVERALL BUSINESS PERFORMANCE ==========")

    summary = pd.read_sql(
        text(summary_query),
        connection
    )

    print(summary.to_string(index=False))


    # 2. Revenue Analysis

    print("\n========== REVENUE ANALYSIS ==========")

    revenue = pd.read_sql(
        text(revenue_query),
        connection
    )

    print(revenue.to_string(index=False))


    # 3. Monthly Sales Analysis

    print("\n========== MONTHLY SALES ANALYSIS ==========")

    monthly = pd.read_sql(
        text(monthly_query),
        connection
    )

    print(monthly.to_string(index=False))


    # 4. Product Category Performance

    print("\n========== PRODUCT CATEGORY PERFORMANCE ==========")

    category = pd.read_sql(
        text(category_query),
        connection
    )

    print(category.to_string(index=False))


# ==================================================
# COMPLETION
# ==================================================

print("\n========== SQL BUSINESS ANALYSIS COMPLETED ==========")