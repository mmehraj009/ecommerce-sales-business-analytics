import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw"

# Load datasets
orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
order_items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(DATA_PATH / "olist_order_reviews_dataset.csv")
customers = pd.read_csv(DATA_PATH / "olist_customers_dataset.csv")


# 1. Orders per customer
print("\n========== CUSTOMER ORDER FREQUENCY ==========")

customer_orders = orders.groupby("customer_id")["order_id"].count()

print("Average orders per customer record:",
      round(customer_orders.mean(), 2))

print("Maximum orders per customer record:",
      customer_orders.max())


# 2. Products per order
print("\n========== ITEMS PER ORDER ==========")

items_per_order = order_items.groupby("order_id").size()

print("Average items per order:",
      round(items_per_order.mean(), 2))

print("Maximum items in one order:",
      items_per_order.max())


# 3. Payments per order
print("\n========== PAYMENTS PER ORDER ==========")

payments_per_order = payments.groupby("order_id").size()

print("Average payments per order:",
      round(payments_per_order.mean(), 2))

print("Maximum payments in one order:",
      payments_per_order.max())

print("Orders with multiple payments:",
      (payments_per_order > 1).sum())


# 4. Reviews per order
print("\n========== REVIEWS PER ORDER ==========")

reviews_per_order = reviews.groupby("order_id").size()

print("Average reviews per order:",
      round(reviews_per_order.mean(), 2))

print("Maximum reviews for one order:",
      reviews_per_order.max())

print("Orders with multiple reviews:",
      (reviews_per_order > 1).sum())


# 5. Unique customer identities
print("\n========== REPEAT CUSTOMER ANALYSIS ==========")

customer_frequency = customers.groupby(
    "customer_unique_id"
)["customer_id"].count()

print("Total unique customers:",
      len(customer_frequency))

print("Customers with multiple order records:",
      (customer_frequency > 1).sum())


# 6. Revenue calculation comparison
print("\n========== REVENUE COMPARISON ==========")

item_revenue = order_items["price"].sum()

freight_revenue = order_items["freight_value"].sum()

payment_revenue = payments["payment_value"].sum()

print("Total item revenue:", round(item_revenue, 2))

print("Total freight value:", round(freight_revenue, 2))

print("Total payment value:", round(payment_revenue, 2))