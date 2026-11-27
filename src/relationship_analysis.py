import pandas as pd
from pathlib import Path

# Dataset location
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw"

# Load datasets
orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
customers = pd.read_csv(DATA_PATH / "olist_customers_dataset.csv")
order_items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")
products = pd.read_csv(DATA_PATH / "olist_products_dataset.csv")
sellers = pd.read_csv(DATA_PATH / "olist_sellers_dataset.csv")
payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(DATA_PATH / "olist_order_reviews_dataset.csv")


# 1. Orders without order items
print("\n========== ORDERS WITHOUT ITEMS ==========")

orders_with_items = orders[
    orders["order_id"].isin(order_items["order_id"])
]

orders_without_items = orders[
    ~orders["order_id"].isin(order_items["order_id"])
]

print("Orders without items:", len(orders_without_items))

print("\nOrder status of these records:")

print(orders_without_items["order_status"].value_counts())


# 2. Customer relationship validation
print("\n========== CUSTOMER RELATIONSHIPS ==========")

customer_check = orders.merge(
    customers,
    on="customer_id",
    how="left",
    indicator=True
)

print(customer_check["_merge"].value_counts())


# 3. Product relationship validation
print("\n========== PRODUCT RELATIONSHIPS ==========")

product_check = order_items.merge(
    products,
    on="product_id",
    how="left",
    indicator=True
)

print(product_check["_merge"].value_counts())


# 4. Seller relationship validation
print("\n========== SELLER RELATIONSHIPS ==========")

seller_check = order_items.merge(
    sellers,
    on="seller_id",
    how="left",
    indicator=True
)

print(seller_check["_merge"].value_counts())


# 5. Payment relationship validation
print("\n========== PAYMENT RELATIONSHIPS ==========")

payment_check = payments.merge(
    orders[["order_id"]],
    on="order_id",
    how="left",
    indicator=True
)

print(payment_check["_merge"].value_counts())


# 6. Review relationship validation
print("\n========== REVIEW RELATIONSHIPS ==========")

review_check = reviews.merge(
    orders[["order_id"]],
    on="order_id",
    how="left",
    indicator=True
)

print(review_check["_merge"].value_counts())