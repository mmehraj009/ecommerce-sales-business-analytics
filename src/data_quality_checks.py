import pandas as pd
from pathlib import Path

# Dataset directory
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw"

# Load datasets
orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
customers = pd.read_csv(DATA_PATH / "olist_customers_dataset.csv")
products = pd.read_csv(DATA_PATH / "olist_products_dataset.csv")
geolocation = pd.read_csv(DATA_PATH / "olist_geolocation_dataset.csv")
order_items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")

# 1. Order status analysis
print("\n========== ORDER STATUS ANALYSIS ==========")

print(orders["order_status"].value_counts())

# 2. Missing delivery dates by order status
print("\n========== MISSING DELIVERY DATES ==========")

print(
    orders.groupby("order_status")[
        ["order_approved_at",
         "order_delivered_carrier_date",
         "order_delivered_customer_date"]
    ].apply(lambda x: x.isnull().sum())
)

# 3. Customer ID uniqueness
print("\n========== CUSTOMER ANALYSIS ==========")

print("Total customer records:", len(customers))

print("Unique customer IDs:", customers["customer_id"].nunique())

print("Unique customer identities:",
      customers["customer_unique_id"].nunique())

# 4. Product category analysis
print("\n========== PRODUCT ANALYSIS ==========")

print("Total products:", len(products))

print("Missing product categories:",
      products["product_category_name"].isnull().sum())

print("Unique product categories:",
      products["product_category_name"].nunique())

# 5. Geolocation analysis
print("\n========== GEOLOCATION ANALYSIS ==========")

print("Total geolocation records:", len(geolocation))

print("Unique postal code prefixes:",
      geolocation["geolocation_zip_code_prefix"].nunique())

print("Exact duplicate rows:",
      geolocation.duplicated().sum())

# 6. Order item analysis
print("\n========== ORDER ITEM ANALYSIS ==========")

print("Total order items:", len(order_items))

print("Unique orders in order items:",
      order_items["order_id"].nunique())

print("Unique products sold:",
      order_items["product_id"].nunique())