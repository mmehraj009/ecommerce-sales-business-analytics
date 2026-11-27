import pandas as pd
from pathlib import Path

# Project paths
BASE_PATH = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_PATH / "data" / "raw"
PROCESSED_PATH = BASE_PATH / "data" / "processed"

PROCESSED_PATH.mkdir(parents=True, exist_ok=True)


def clean_dataset(filename):
    file_path = RAW_PATH / filename
    df = pd.read_csv(file_path)

    print(f"\nProcessing: {filename}")
    print("Original shape:", df.shape)

    # Remove exact duplicate rows
    original_rows = len(df)
    df = df.drop_duplicates()
    removed = original_rows - len(df)

    if removed > 0:
        print("Duplicate rows removed:", removed)

    # Convert date columns
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "shipping_limit_date",
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], errors="coerce")

    # Handle missing product categories
    if "product_category_name" in df.columns:
        df["product_category_name"] = (
            df["product_category_name"].fillna("unknown")
        )

    # Save processed dataset
    output_file = PROCESSED_PATH / filename
    df.to_csv(output_file, index=False)

    print("Cleaned shape:", df.shape)
    print("Saved to:", output_file)


# Datasets to clean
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


if __name__ == "__main__":

    print("========== DATA CLEANING PIPELINE ==========")

    for dataset in datasets:
        clean_dataset(dataset)

    print("\n========== CLEANING COMPLETED ==========")