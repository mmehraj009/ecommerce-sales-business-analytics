import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, inspect

# Project paths
BASE_PATH = Path(__file__).resolve().parent.parent

PROCESSED_PATH = BASE_PATH / "data" / "processed"
DATABASE_PATH = BASE_PATH / "database" / "ecommerce.db"

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

# SQLite connection
engine = create_engine(f"sqlite:///{DATABASE_PATH}")

# CSV filename and SQL table name
datasets = {
    "olist_customers_dataset.csv": "customers",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "payments",
    "olist_order_reviews_dataset.csv": "reviews",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "olist_geolocation_dataset.csv": "geolocation",
    "product_category_name_translation.csv": "category_translation"
}

print("========== DATABASE LOADING ==========")

for filename, table_name in datasets.items():

    file_path = PROCESSED_PATH / filename

    df = pd.read_csv(file_path)

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=10000
    )

    print(f"\nLoaded table: {table_name}")
    print("Rows:", len(df))


# Verify database tables
inspector = inspect(engine)

print("\n========== DATABASE VERIFICATION ==========")

for table_name in inspector.get_table_names():

    with engine.connect() as connection:

        result = connection.exec_driver_sql(
            f'SELECT COUNT(*) FROM "{table_name}"'
        )

        row_count = result.scalar()

    print(f"{table_name}: {row_count} rows")


print("\nDatabase location:", DATABASE_PATH)
print("\nDATABASE LOADING COMPLETED")