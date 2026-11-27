import pandas as pd
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent.parent
PROCESSED_PATH = BASE_PATH / "data" / "processed"

datasets = [
    "olist_customers_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv"
]

print("========== CLEANED DATA VALIDATION ==========")

for filename in datasets:

    df = pd.read_csv(PROCESSED_PATH / filename)

    print(f"\nDataset: {filename}")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Duplicate rows:", df.duplicated().sum())
    print("Total missing values:", df.isnull().sum().sum())

    missing = df.isnull().sum()
    missing = missing[missing > 0]

    if not missing.empty:
        print("Missing values by column:")
        print(missing.to_string())

    print("-" * 50)


print("\n========== DATE COLUMN VALIDATION ==========")

orders = pd.read_csv(
    PROCESSED_PATH / "olist_orders_dataset.csv"
)

date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:

    orders[column] = pd.to_datetime(
        orders[column],
        errors="coerce"
    )

    print(
        column,
        "->",
        orders[column].dtype
    )

print("\n========== VALIDATION COMPLETED ==========")