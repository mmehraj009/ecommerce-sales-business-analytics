import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw"

orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")

# Aggregate order items
item_summary = items.groupby("order_id").agg(
    item_revenue=("price", "sum"),
    freight=("freight_value", "sum")
).reset_index()

# Aggregate payments
payment_summary = payments.groupby("order_id").agg(
    total_payment=("payment_value", "sum")
).reset_index()

# Merge
df = orders.merge(item_summary, on="order_id", how="left")
df = df.merge(payment_summary, on="order_id", how="left")

df[["item_revenue", "freight", "total_payment"]] = (
    df[["item_revenue", "freight", "total_payment"]].fillna(0)
)

df["expected_value"] = df["item_revenue"] + df["freight"]
df["difference"] = df["total_payment"] - df["expected_value"]

# Delivered orders only
delivered = df[df["order_status"] == "delivered"].copy()

# Mismatches
mismatches = delivered[
    delivered["difference"].abs() > 0.01
].copy()

print("\n========== RECONCILIATION VERIFICATION ==========")

print("Delivered orders:", len(delivered))
print("Delivered mismatches:", len(mismatches))

print("Positive differences:",
      round(mismatches.loc[
          mismatches["difference"] > 0, "difference"
      ].sum(), 2))

print("Negative differences:",
      round(mismatches.loc[
          mismatches["difference"] < 0, "difference"
      ].sum(), 2))

print("Net difference:",
      round(mismatches["difference"].sum(), 2))

print("\n========== MISSING PAYMENT RECORDS ==========")

missing_payments = delivered[
    delivered["total_payment"] == 0
]

print("Delivered orders without payments:", len(missing_payments))

print("\n========== DIFFERENCE DISTRIBUTION ==========")

print(
    pd.cut(
        mismatches["difference"],
        bins=[-float("inf"), -50, -10, -0.01, 0.01, 10, 50, float("inf")],
        labels=[
            "Below -50",
            "-50 to -10",
            "-10 to -0.01",
            "Approximately zero",
            "0.01 to 10",
            "10 to 50",
            "Above 50"
        ]
    ).value_counts().sort_index()
)