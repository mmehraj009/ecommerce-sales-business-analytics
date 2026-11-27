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
# 1. OVERALL REVIEW PERFORMANCE
# --------------------------------------------------

query = """
SELECT
    COUNT(*) AS total_reviews,
    ROUND(AVG(r.review_score), 2) AS average_review_score,

    SUM(CASE WHEN r.review_score >= 4 THEN 1 ELSE 0 END)
        AS positive_reviews,

    SUM(CASE WHEN r.review_score = 3 THEN 1 ELSE 0 END)
        AS neutral_reviews,

    SUM(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END)
        AS negative_reviews

FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
WHERE o.order_status = 'delivered';
"""

result = run_query(query)

print("\n========== 1. OVERALL REVIEW PERFORMANCE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 2. REVIEW SCORE DISTRIBUTION
# --------------------------------------------------

query = """
SELECT
    r.review_score,
    COUNT(*) AS review_count,

    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*)
         FROM reviews r2
         JOIN orders o2 ON r2.order_id = o2.order_id
         WHERE o2.order_status = 'delivered'),
        2
    ) AS percentage

FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY r.review_score
ORDER BY r.review_score;
"""

result = run_query(query)

print("\n========== 2. REVIEW SCORE DISTRIBUTION ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 3. POSITIVE, NEUTRAL AND NEGATIVE REVIEWS
# --------------------------------------------------

query = """
SELECT
    CASE
        WHEN r.review_score >= 4 THEN 'Positive'
        WHEN r.review_score = 3 THEN 'Neutral'
        ELSE 'Negative'
    END AS review_category,

    COUNT(*) AS review_count,

    ROUND(AVG(r.review_score), 2) AS average_score

FROM reviews r
JOIN orders o
    ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY review_category
ORDER BY
    CASE review_category
        WHEN 'Positive' THEN 1
        WHEN 'Neutral' THEN 2
        ELSE 3
    END;
"""

result = run_query(query)

print("\n========== 3. REVIEW SENTIMENT DISTRIBUTION ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 4. REVIEW PERFORMANCE BY CUSTOMER STATE
# --------------------------------------------------

query = """
SELECT
    c.customer_state,

    COUNT(*) AS total_reviews,

    ROUND(AVG(r.review_score), 2) AS average_review_score,

    SUM(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END)
        AS negative_reviews,

    ROUND(
        100.0 * SUM(
            CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS negative_review_percentage

FROM reviews r

JOIN orders o
    ON r.order_id = o.order_id

JOIN customers c
    ON o.customer_id = c.customer_id

WHERE o.order_status = 'delivered'

GROUP BY c.customer_state
HAVING COUNT(*) >= 50
ORDER BY average_review_score ASC;
"""

result = run_query(query)

print("\n========== 4. REVIEW PERFORMANCE BY STATE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 5. REVIEW SCORE BY PRODUCT CATEGORY
# --------------------------------------------------

# Each review is attributed once to each distinct
# product category present in its order.

query = """
WITH order_categories AS (
    SELECT DISTINCT
        oi.order_id,
        COALESCE(
            ct.product_category_name_english,
            p.product_category_name,
            'unknown'
        ) AS product_category

    FROM order_items oi

    JOIN products p
        ON oi.product_id = p.product_id

    LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name
),

delivered_reviews AS (
    SELECT
        r.order_id,
        r.review_score

    FROM reviews r

    JOIN orders o
        ON r.order_id = o.order_id

    WHERE o.order_status = 'delivered'
)

SELECT
    oc.product_category,

    COUNT(*) AS review_category_records,

    ROUND(AVG(dr.review_score), 2) AS average_review_score,

    SUM(
        CASE WHEN dr.review_score <= 2 THEN 1 ELSE 0 END
    ) AS negative_review_records

FROM delivered_reviews dr

JOIN order_categories oc
    ON dr.order_id = oc.order_id

GROUP BY oc.product_category

HAVING COUNT(*) >= 50

ORDER BY average_review_score ASC;
"""

result = run_query(query)

print("\n========== 5. REVIEW SCORE BY PRODUCT CATEGORY ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 6. DELIVERY DELAY AND CUSTOMER REVIEW SCORE
# --------------------------------------------------

query = """
WITH delivery_reviews AS (
    SELECT
        r.review_score,

        julianday(o.order_delivered_customer_date)
        - julianday(o.order_estimated_delivery_date)
        AS delivery_delay_days

    FROM reviews r

    JOIN orders o
        ON r.order_id = o.order_id

    WHERE
        o.order_status = 'delivered'
        AND o.order_delivered_customer_date IS NOT NULL
        AND o.order_estimated_delivery_date IS NOT NULL
)

SELECT
    CASE
        WHEN delivery_delay_days <= 0 THEN 'On time or early'
        WHEN delivery_delay_days <= 3 THEN '1-3 days late'
        WHEN delivery_delay_days <= 7 THEN '4-7 days late'
        ELSE 'More than 7 days late'
    END AS delivery_category,

    COUNT(*) AS review_count,

    ROUND(AVG(review_score), 2) AS average_review_score,

    SUM(
        CASE WHEN review_score <= 2 THEN 1 ELSE 0 END
    ) AS negative_reviews

FROM delivery_reviews

GROUP BY delivery_category

ORDER BY
    CASE delivery_category
        WHEN 'On time or early' THEN 1
        WHEN '1-3 days late' THEN 2
        WHEN '4-7 days late' THEN 3
        ELSE 4
    END;
"""

result = run_query(query)

print("\n========== 6. DELIVERY DELAY VS REVIEW SCORE ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# 7. REVIEW SCORE BY MONTH
# --------------------------------------------------

query = """
SELECT
    strftime('%Y-%m', o.order_purchase_timestamp) AS purchase_month,

    COUNT(*) AS total_reviews,

    ROUND(AVG(r.review_score), 2) AS average_review_score

FROM reviews r

JOIN orders o
    ON r.order_id = o.order_id

WHERE
    o.order_status = 'delivered'
    AND o.order_purchase_timestamp IS NOT NULL

GROUP BY purchase_month
ORDER BY purchase_month;
"""

result = run_query(query)

print("\n========== 7. MONTHLY CUSTOMER SATISFACTION ==========")
print(result.to_string(index=False))


# --------------------------------------------------
# COMPLETION
# --------------------------------------------------

print("\n========== REVIEW ANALYSIS COMPLETED ==========")