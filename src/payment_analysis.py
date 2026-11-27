import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw"

orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")

# Aggregate item values
item_summary = items.groupby("order_id").agg(
    item_revenue=("price", "sum"),
    freight=("freight_value", "sum")
).reset_index()

# Aggregate payment values
payment_summary = payments.groupby("order_id").agg(
    total_payment=("payment_value", "sum"),
    payment_count=("payment_value", "count"),
    payment_methods=("payment_type", "nunique")
).reset_index()

# Merge
df = orders.merge(item_summary, on="order_id", how="left")

df = df.merge(payment_summary, on="order_id", how="left")

# Fill missing financial values
df[["item_revenue", "freight", "total_payment",
    "payment_count", "payment_methods"]] = (
    df[["item_revenue", "freight", "total_payment",
        "payment_count", "payment_methods"]].fillna(0)
)

df["expected_value"] = df["item_revenue"] + df["freight"]

df["difference"] = df["total_payment"] - df["expected_value"]

# Identify mismatches
mismatches = df[df["difference"].abs() > 0.01].copy()

print("\n========== MISMATCH SUMMARY ==========")

print("Total mismatches:", len(mismatches))

print("\nBy order status:")

print(mismatches["order_status"].value_counts())

print("\n========== PAYMENT COUNT ANALYSIS ==========")

print(
    mismatches["payment_count"]
    .value_counts()
    .sort_index()
)

print("\n========== PAYMENT METHOD ANALYSIS ==========")

print(
    payments.groupby("payment_type")["payment_value"]
    .agg(["count", "sum"])
    .round(2)
)

print("\n========== MISMATCHES WITH NO ITEMS ==========")

no_items = mismatches[mismatches["item_revenue"] == 0]

print("Count:", len(no_items))

print("\nBy status:")

print(no_items["order_status"].value_counts())

print("\n========== DELIVERED ORDER RECONCILIATION ==========")

delivered = df[df["order_status"] == "delivered"]

print("Delivered orders with mismatches:",
      (delivered["difference"].abs() > 0.01).sum())

print("Delivered payment difference:",
      round(delivered["difference"].sum(), 2))

print("Delivered payment records:",
      int(delivered["payment_count"].sum()))