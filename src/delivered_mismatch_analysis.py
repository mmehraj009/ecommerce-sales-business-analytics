import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw"

orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")

# Aggregate item values by order
item_summary = items.groupby("order_id").agg(
    item_revenue=("price", "sum"),
    freight=("freight_value", "sum")
).reset_index()

# Aggregate payment values by order
payment_summary = payments.groupby("order_id").agg(
    total_payment=("payment_value", "sum"),
    payment_count=("payment_value", "count"),
    payment_methods=("payment_type", "nunique")
).reset_index()

# Merge aggregated data
df = orders.merge(item_summary, on="order_id", how="left")
df = df.merge(payment_summary, on="order_id", how="left")

# Fill missing values
columns = [
    "item_revenue", "freight", "total_payment",
    "payment_count", "payment_methods"
]

df[columns] = df[columns].fillna(0)

# Calculate differences
df["expected_value"] = df["item_revenue"] + df["freight"]
df["difference"] = df["total_payment"] - df["expected_value"]

# Filter delivered orders with mismatches
delivered_mismatches = df[
    (df["order_status"] == "delivered") &
    (df["difference"].abs() > 0.01)
].copy()

print("\n========== DELIVERED MISMATCH DETAILS ==========")

print("\nDifference statistics:")
print(delivered_mismatches["difference"].describe().round(2))

print("\nPayment count distribution:")
print(delivered_mismatches["payment_count"].value_counts().sort_index())

print("\nPayment methods distribution:")
print(delivered_mismatches["payment_methods"].value_counts().sort_index())

print("\n========== LARGEST PAYMENT DIFFERENCES ==========")

largest = delivered_mismatches.reindex(
    delivered_mismatches["difference"].abs()
    .sort_values(ascending=False).index
)

print(
    largest[
        [
            "order_id",
            "item_revenue",
            "freight",
            "expected_value",
            "total_payment",
            "difference",
            "payment_count",
            "payment_methods"
        ]
    ].head(20).round(2).to_string(index=False)
)

print("\n========== TOTAL RECONCILIATION ==========")

print("Positive differences:",
      round(delivered_mismatches.loc[
          delivered_mismatches["difference"] > 0, "difference"
      ].sum(), 2))

print("Negative differences:",
      round(delivered_mismatches.loc[
          delivered_mismatches["difference"] < 0, "difference"
      ].sum(), 2))