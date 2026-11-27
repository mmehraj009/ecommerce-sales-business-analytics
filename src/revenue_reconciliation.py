import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw"

# Load datasets
orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")

items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")

payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")


# 1. Aggregate order items by order
item_summary = items.groupby("order_id").agg(
    item_revenue=("price", "sum"),
    freight_revenue=("freight_value", "sum"),
    total_items=("order_item_id", "count")
).reset_index()


# 2. Aggregate payments by order
payment_summary = payments.groupby("order_id").agg(
    total_payment=("payment_value", "sum"),
    payment_count=("payment_value", "count")
).reset_index()


# 3. Merge aggregated data with orders
revenue = orders.merge(
    item_summary,
    on="order_id",
    how="left"
)

revenue = revenue.merge(
    payment_summary,
    on="order_id",
    how="left"
)


# 4. Replace missing financial values
financial_columns = [
    "item_revenue",
    "freight_revenue",
    "total_items",
    "total_payment",
    "payment_count"
]

revenue[financial_columns] = revenue[financial_columns].fillna(0)


# 5. Calculate expected order value
revenue["expected_order_value"] = (
    revenue["item_revenue"] +
    revenue["freight_revenue"]
)


# 6. Calculate payment difference
revenue["payment_difference"] = (
    revenue["total_payment"] -
    revenue["expected_order_value"]
)


# 7. Overall financial summary
print("\n========== FINANCIAL RECONCILIATION ==========")

print("Item Revenue:",
      round(revenue["item_revenue"].sum(), 2))

print("Freight Revenue:",
      round(revenue["freight_revenue"].sum(), 2))

print("Expected Order Value:",
      round(revenue["expected_order_value"].sum(), 2))

print("Total Payments:",
      round(revenue["total_payment"].sum(), 2))

print("Payment Difference:",
      round(revenue["payment_difference"].sum(), 2))


# 8. Revenue by order status
print("\n========== REVENUE BY ORDER STATUS ==========")

status_summary = revenue.groupby("order_status").agg(
    orders=("order_id", "count"),
    item_revenue=("item_revenue", "sum"),
    freight=("freight_revenue", "sum"),
    payments=("total_payment", "sum")
).round(2)

print(status_summary)


# 9. Orders with payment differences
print("\n========== PAYMENT DIFFERENCE ANALYSIS ==========")

mismatches = revenue[
    revenue["payment_difference"].abs() > 0.01
]

print("Orders with payment differences:", len(mismatches))

print("\nLargest payment differences:")

print(
    mismatches[
        [
            "order_id",
            "order_status",
            "expected_order_value",
            "total_payment",
            "payment_difference"
        ]
    ]
    .assign(
        absolute_difference=lambda x:
        x["payment_difference"].abs()
    )
    .sort_values(
        "absolute_difference",
        ascending=False
    )
    .head(10)
    .drop(columns="absolute_difference")
    .to_string(index=False)
)


# 10. Delivered orders revenue
print("\n========== DELIVERED ORDERS ==========")

delivered = revenue[
    revenue["order_status"] == "delivered"
]

print("Delivered Orders:", len(delivered))

print("Delivered Item Revenue:",
      round(delivered["item_revenue"].sum(), 2))

print("Delivered Freight:",
      round(delivered["freight_revenue"].sum(), 2))

print("Delivered Payment Value:",
      round(delivered["total_payment"].sum(), 2))