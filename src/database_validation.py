from sqlalchemy import create_engine, text
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_PATH / "database" / "ecommerce.db"

engine = create_engine(f"sqlite:///{DATABASE_PATH}")

checks = {
    "Orders without customers": """
        SELECT COUNT(*)
        FROM orders o
        LEFT JOIN customers c
        ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """,

    "Order items without orders": """
        SELECT COUNT(*)
        FROM order_items oi
        LEFT JOIN orders o
        ON oi.order_id = o.order_id
        WHERE o.order_id IS NULL
    """,

    "Order items without products": """
        SELECT COUNT(*)
        FROM order_items oi
        LEFT JOIN products p
        ON oi.product_id = p.product_id
        WHERE p.product_id IS NULL
    """,

    "Order items without sellers": """
        SELECT COUNT(*)
        FROM order_items oi
        LEFT JOIN sellers s
        ON oi.seller_id = s.seller_id
        WHERE s.seller_id IS NULL
    """,

    "Payments without orders": """
        SELECT COUNT(*)
        FROM payments p
        LEFT JOIN orders o
        ON p.order_id = o.order_id
        WHERE o.order_id IS NULL
    """,

    "Reviews without orders": """
        SELECT COUNT(*)
        FROM reviews r
        LEFT JOIN orders o
        ON r.order_id = o.order_id
        WHERE o.order_id IS NULL
    """,

    "Products without category translation": """
        SELECT COUNT(*)
        FROM products p
        LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name
        WHERE p.product_category_name IS NOT NULL
        AND ct.product_category_name IS NULL
    """
}

print("========== DATABASE RELATIONSHIP VALIDATION ==========")

with engine.connect() as connection:

    for description, query in checks.items():

        result = connection.execute(text(query)).scalar()

        print(f"{description}: {result}")


print("\n========== VALIDATION COMPLETED ==========")