import pandas as pd
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_PATH / "database" / "ecommerce.db"

import sqlite3

connection = sqlite3.connect(DATABASE_PATH)

query = """
SELECT
    p.product_category_name,
    COUNT(*) AS product_count
FROM products p
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE p.product_category_name IS NOT NULL
AND ct.product_category_name IS NULL
GROUP BY p.product_category_name
ORDER BY product_count DESC;
"""

unmatched = pd.read_sql_query(query, connection)

print("\n========== UNMATCHED PRODUCT CATEGORIES ==========")

print(unmatched.to_string(index=False))

print("\nTotal unmatched categories:", len(unmatched))
print("Total products in unmatched categories:",
      unmatched["product_count"].sum())

connection.close()