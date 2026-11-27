import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Use the absolute database path
DATABASE_PATH = PROJECT_ROOT / "database" / "ecommerce.db"

# Check whether the database exists
if not DATABASE_PATH.exists():
    raise FileNotFoundError(
        f"Database not found: {DATABASE_PATH}\n"
        "Please check that database/ecommerce.db exists."
    )

engine = create_engine(f"sqlite:///{DATABASE_PATH}")

print(f"Connected to database: {DATABASE_PATH}")

# 1. Overall payment performance
query = """
SELECT
    COUNT(*) AS total_payment_records,
    COUNT(DISTINCT p.order_id) AS unique_orders,
    ROUND(SUM(p.payment_value), 2) AS total_payment_value,
    ROUND(AVG(p.payment_value), 2) AS average_payment_record_value
FROM payments p
JOIN orders o
    ON p.order_id = o.order_id
WHERE o.order_status = 'delivered';
"""

with engine.connect() as connection:
    result = pd.read_sql(text(query), connection)

print("1. OVERALL PAYMENT PERFORMANCE")
print(result.to_string(index=False))


# 2. Payment method distribution
query = """
SELECT
    p.payment_type,
    COUNT(*) AS payment_records,
    COUNT(DISTINCT p.order_id) AS unique_orders,
    ROUND(SUM(p.payment_value), 2) AS total_payment_value,
    ROUND(AVG(p.payment_value), 2) AS average_payment_value
FROM payments p
JOIN orders o
    ON p.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.payment_type
ORDER BY total_payment_value DESC;
"""

with engine.connect() as connection:
    result = pd.read_sql(text(query), connection)

print("\n2. PAYMENT METHOD DISTRIBUTION")
print(result.to_string(index=False))


# 3. Payment method share
query = """
SELECT
    p.payment_type,
    ROUND(SUM(p.payment_value), 2) AS payment_value,
    ROUND(
        100.0 * SUM(p.payment_value) /
        (SELECT SUM(p2.payment_value)
         FROM payments p2
         JOIN orders o2 ON p2.order_id = o2.order_id
         WHERE o2.order_status = 'delivered'),
        2
    ) AS percentage_share
FROM payments p
JOIN orders o
    ON p.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.payment_type
ORDER BY payment_value DESC;
"""

with engine.connect() as connection:
    result = pd.read_sql(text(query), connection)

print("\n3. PAYMENT VALUE SHARE BY METHOD")
print(result.to_string(index=False))


# 4. Credit card installment distribution
query = """
SELECT
    p.payment_installments,
    COUNT(*) AS payment_records,
    COUNT(DISTINCT p.order_id) AS unique_orders,
    ROUND(SUM(p.payment_value), 2) AS total_payment_value,
    ROUND(AVG(p.payment_value), 2) AS average_payment_value
FROM payments p
JOIN orders o
    ON p.order_id = o.order_id
WHERE
    o.order_status = 'delivered'
    AND p.payment_type = 'credit_card'
GROUP BY p.payment_installments
ORDER BY p.payment_installments;
"""

with engine.connect() as connection:
    result = pd.read_sql(text(query), connection)

print("\n4. CREDIT CARD INSTALLMENT DISTRIBUTION")
print(result.to_string(index=False))


# 5. Payment records with multiple payment methods per order
query = """
SELECT
    COUNT(*) AS orders_with_multiple_payment_records
FROM (
    SELECT p.order_id
    FROM payments p
    JOIN orders o
        ON p.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY p.order_id
    HAVING COUNT(*) > 1
);
"""

with engine.connect() as connection:
    result = pd.read_sql(text(query), connection)

print("\n5. ORDERS WITH MULTIPLE PAYMENT RECORDS")
print(result.to_string(index=False))

print("\n========== PAYMENT ANALYSIS COMPLETED ==========\n")