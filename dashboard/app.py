# ============================================================
# E-COMMERCE SALES & BUSINESS ANALYTICS DASHBOARD
# Brazilian E-Commerce Public Dataset (Olist)
# ============================================================

from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="E-Commerce Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 E-Commerce Sales & Business Analytics")
st.caption(
    "Executive Business Intelligence Dashboard | "
    "Brazilian E-Commerce Dataset"
)


# ============================================================
# 2. DATABASE CONNECTION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_DIR / "database" / "ecommerce.db"

if not DATABASE_PATH.exists():
    st.error(f"Database not found: {DATABASE_PATH}")
    st.stop()


@st.cache_data
def load_database():
    connection = sqlite3.connect(DATABASE_PATH)

    tables = [
        "customers",
        "orders",
        "order_items",
        "payments",
        "reviews",
        "products",
        "sellers",
        "category_translation"
    ]

    data = {}

    for table in tables:
        data[table] = pd.read_sql_query(
            f'SELECT * FROM "{table}"',
            connection
        )

    connection.close()

    return data


try:
    data = load_database()

    customers = data["customers"]
    orders = data["orders"]
    order_items = data["order_items"]
    payments = data["payments"]
    reviews = data["reviews"]
    products = data["products"]
    sellers = data["sellers"]
    category_translation = data["category_translation"]

except Exception as error:
    st.error(f"Error loading database: {error}")
    st.stop()


# ============================================================
# 3. DATA PREPARATION
# ============================================================

date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:
    if column in orders.columns:
        orders[column] = pd.to_datetime(
            orders[column],
            errors="coerce"
        )


# Attach customer information to orders.
orders = orders.merge(
    customers[
        ["customer_id", "customer_unique_id", "customer_state"]
    ],
    on="customer_id",
    how="left"
)


# Prepare product categories.
products = products.merge(
    category_translation,
    on="product_category_name",
    how="left"
)

products["category_name"] = (
    products["product_category_name_english"]
    .fillna(products["product_category_name"])
    .fillna("unknown")
)


# Attach category names to order items.
order_items = order_items.merge(
    products[
        ["product_id", "category_name"]
    ],
    on="product_id",
    how="left"
)

order_items["category_name"] = (
    order_items["category_name"].fillna("unknown")
)


# ============================================================
# 4. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("📊 Analytics")
st.sidebar.caption("E-Commerce Business Intelligence")
st.sidebar.divider()

st.sidebar.header("Dashboard Filters")

minimum_date = orders["order_purchase_timestamp"].min().date()
maximum_date = orders["order_purchase_timestamp"].max().date()

selected_dates = st.sidebar.date_input(
    "Purchase Date Range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)

all_states = sorted(
    orders["customer_state"].dropna().unique().tolist()
)

selected_states = st.sidebar.multiselect(
    "Customer State",
    options=all_states,
    default=all_states
)

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.warning("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

if start_date > end_date:
    st.error("Start date cannot be later than end date.")
    st.stop()


# ============================================================
# 5. APPLY FILTERS
# ============================================================

filtered_orders = orders[
    (orders["order_purchase_timestamp"].dt.date >= start_date)
    &
    (orders["order_purchase_timestamp"].dt.date <= end_date)
    &
    (orders["customer_state"].isin(selected_states))
].copy()

filtered_order_ids = filtered_orders["order_id"].unique()

filtered_items = order_items[
    order_items["order_id"].isin(filtered_order_ids)
].copy()

filtered_payments = payments[
    payments["order_id"].isin(filtered_order_ids)
].copy()

filtered_reviews = reviews[
    reviews["order_id"].isin(filtered_order_ids)
].copy()


# Delivered orders only.
delivered_orders = filtered_orders[
    filtered_orders["order_status"] == "delivered"
].copy()

delivered_order_ids = delivered_orders["order_id"].unique()

delivered_items = filtered_items[
    filtered_items["order_id"].isin(delivered_order_ids)
].copy()

delivered_payments = filtered_payments[
    filtered_payments["order_id"].isin(delivered_order_ids)
].copy()

delivered_reviews = filtered_reviews[
    filtered_reviews["order_id"].isin(delivered_order_ids)
].copy()


# ============================================================
# 6. REVENUE AND CUSTOMER CALCULATIONS
# ============================================================

total_orders = filtered_orders["order_id"].nunique()

delivered_order_count = delivered_orders["order_id"].nunique()

canceled_orders = filtered_orders[
    filtered_orders["order_status"] == "canceled"
]["order_id"].nunique()

product_revenue = delivered_items["price"].sum()

freight_revenue = delivered_items["freight_value"].sum()

total_sales_value = product_revenue + freight_revenue

average_order_value = (
    product_revenue / delivered_order_count
    if delivered_order_count > 0
    else 0
)

delivery_rate = (
    delivered_order_count / total_orders * 100
    if total_orders > 0
    else 0
)

unique_customers = delivered_orders[
    "customer_unique_id"
].nunique()

customer_spending = delivered_items.merge(
    delivered_orders[
        ["order_id", "customer_id"]
    ],
    on="order_id",
    how="inner"
).merge(
    customers[
        ["customer_id", "customer_unique_id"]
    ],
    on="customer_id",
    how="left"
)

customer_spending_summary = (
    customer_spending
    .groupby("customer_unique_id", as_index=False)
    .agg(product_revenue=("price", "sum"))
)

repeat_customers = (
    customer_spending
    .groupby("customer_unique_id")["order_id"]
    .nunique()
    .gt(1)
    .sum()
)

repeat_customer_rate = (
    repeat_customers / unique_customers * 100
    if unique_customers > 0
    else 0
)


# ============================================================
# 7. DELIVERY ANALYSIS
# ============================================================

delivery_data = delivered_orders[
    [
        "order_id",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "customer_state"
    ]
].dropna(
    subset=[
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
).copy()

delivery_data["actual_delivery_days"] = (
    delivery_data["order_delivered_customer_date"]
    - delivery_data["order_purchase_timestamp"]
).dt.total_seconds() / 86400

delivery_data["delivery_delay_days"] = (
    delivery_data["order_delivered_customer_date"]
    - delivery_data["order_estimated_delivery_date"]
).dt.total_seconds() / 86400

delivery_data["delivery_status"] = delivery_data[
    "delivery_delay_days"
].apply(
    lambda value: "Late" if value > 0 else "On Time / Early"
)

average_delivery_days = (
    delivery_data["actual_delivery_days"].mean()
    if not delivery_data.empty
    else 0
)

late_orders = delivery_data[
    delivery_data["delivery_delay_days"] > 0
]["order_id"].nunique()

delivery_order_count = delivery_data["order_id"].nunique()

late_delivery_rate = (
    late_orders / delivery_order_count * 100
    if delivery_order_count > 0
    else 0
)

delivery_distribution = (
    delivery_data["delivery_status"]
    .value_counts()
    .rename_axis("Delivery Status")
    .reset_index(name="Orders")
)


# ============================================================
# 8. MONTHLY SALES ANALYSIS
# ============================================================

monthly_data = delivered_items.merge(
    delivered_orders[
        ["order_id", "order_purchase_timestamp"]
    ],
    on="order_id",
    how="inner"
)

monthly_data["purchase_month"] = (
    monthly_data["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)

monthly_sales = (
    monthly_data
    .groupby("purchase_month", as_index=False)
    .agg(
        product_revenue=("price", "sum"),
        freight_revenue=("freight_value", "sum"),
        items_sold=("order_id", "count")
    )
)

monthly_orders = (
    delivered_orders
    .assign(
        purchase_month=lambda frame:
        frame["order_purchase_timestamp"].dt.to_period("M").astype(str)
    )
    .groupby("purchase_month")
    .agg(delivered_orders=("order_id", "nunique"))
    .reset_index()
)

monthly_sales = monthly_sales.merge(
    monthly_orders,
    on="purchase_month",
    how="left"
)

monthly_sales = monthly_sales.sort_values("purchase_month")


# ============================================================
# 9. PRODUCT CATEGORY ANALYSIS
# ============================================================

category_sales = (
    delivered_items
    .groupby("category_name", as_index=False)
    .agg(
        product_revenue=("price", "sum"),
        items_sold=("order_id", "count"),
        average_item_price=("price", "mean")
    )
    .sort_values("product_revenue", ascending=False)
)

top_categories = category_sales.head(10)


# ============================================================
# 10. PAYMENT ANALYSIS
# ============================================================

payment_analysis = (
    delivered_payments
    .groupby("payment_type", as_index=False)
    .agg(
        payment_value=("payment_value", "sum"),
        payment_records=("payment_type", "count")
    )
    .sort_values("payment_value", ascending=False)
)

payment_analysis["payment_share"] = (
    payment_analysis["payment_value"]
    / payment_analysis["payment_value"].sum()
    * 100
    if not payment_analysis.empty
    and payment_analysis["payment_value"].sum() > 0
    else 0
)


# ============================================================
# 11. CUSTOMER GEOGRAPHIC ANALYSIS
# ============================================================

customer_geography = (
    delivered_orders
    .groupby("customer_state", as_index=False)
    .agg(
        unique_customers=("customer_unique_id", "nunique"),
        delivered_orders=("order_id", "nunique")
    )
)

state_revenue = delivered_items.merge(
    delivered_orders[
        ["order_id", "customer_state"]
    ],
    on="order_id",
    how="inner"
)

state_revenue = (
    state_revenue
    .groupby("customer_state", as_index=False)
    .agg(product_revenue=("price", "sum"))
)

customer_geography = customer_geography.merge(
    state_revenue,
    on="customer_state",
    how="left"
)

customer_geography = customer_geography.sort_values(
    "product_revenue",
    ascending=False
)


# ============================================================
# 12. CUSTOMER SATISFACTION ANALYSIS
# ============================================================

review_scores = delivered_reviews[
    "review_score"
].dropna()

average_review_score = (
    review_scores.mean()
    if not review_scores.empty
    else 0
)

positive_reviews = (review_scores >= 4).sum()

neutral_reviews = (review_scores == 3).sum()

negative_reviews = (review_scores <= 2).sum()

review_distribution = (
    review_scores
    .value_counts()
    .sort_index()
    .rename_axis("Review Score")
    .reset_index(name="Review Count")
)


# ============================================================
# 13. TOP CUSTOMERS
# ============================================================

top_customers = (
    customer_spending_summary
    .sort_values("product_revenue", ascending=False)
    .head(10)
    .copy()
)

top_customers["customer_display"] = (
    top_customers["customer_unique_id"].str[:12] + "..."
)


# ============================================================
# 14. DASHBOARD OVERVIEW
# ============================================================

st.caption(
    f"Reporting period: {start_date:%d %b %Y} — "
    f"{end_date:%d %b %Y} | "
    f"Selected states: {len(selected_states)}"
)

st.header("📈 Business Performance Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Delivered Orders",
    f"{delivered_order_count:,}"
)

col2.metric(
    "Product Revenue",
    f"R$ {product_revenue:,.2f}"
)

col3.metric(
    "Average Order Value",
    f"R$ {average_order_value:,.2f}"
)

col4.metric(
    "Unique Customers",
    f"{unique_customers:,}"
)

col5.metric(
    "Overall Delivery Rate",
    f"{delivery_rate:.2f}%"
)

st.caption(
    "Revenue represents product prices and excludes freight. "
    "AOV = product revenue divided by delivered orders. "
    "Delivery rate = delivered orders divided by all orders in the selected filters."
)

st.divider()


# ============================================================
# 15. MONTHLY SALES PERFORMANCE
# ============================================================

st.header("📈 Monthly Sales Performance")

if not monthly_sales.empty:

    fig_monthly = px.line(
        monthly_sales,
        x="purchase_month",
        y="product_revenue",
        markers=True,
        title="Monthly Product Revenue",
        labels={
            "purchase_month": "Purchase Month",
            "product_revenue": "Product Revenue (BRL)"
        }
    )

    fig_monthly.update_layout(
        template="plotly_dark",
        height=450
    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    with col1:
        fig_orders = px.bar(
            monthly_sales,
            x="purchase_month",
            y="delivered_orders",
            title="Monthly Delivered Orders",
            labels={
                "purchase_month": "Purchase Month",
                "delivered_orders": "Delivered Orders"
            }
        )

        fig_orders.update_layout(template="plotly_dark")
        st.plotly_chart(fig_orders, use_container_width=True)

    with col2:
        fig_freight = px.line(
            monthly_sales,
            x="purchase_month",
            y="freight_revenue",
            markers=True,
            title="Monthly Freight Revenue",
            labels={
                "purchase_month": "Purchase Month",
                "freight_revenue": "Freight Revenue (BRL)"
            }
        )

        fig_freight.update_layout(template="plotly_dark")
        st.plotly_chart(fig_freight, use_container_width=True)

else:
    st.info("No monthly sales data available for the selected filters.")

st.divider()


# ============================================================
# 16. PRODUCT CATEGORY PERFORMANCE
# ============================================================

st.header("🏆 Product Category Performance")

if not top_categories.empty:

    col1, col2 = st.columns(2)

    with col1:
        fig_category_revenue = px.bar(
            top_categories.sort_values("product_revenue"),
            x="product_revenue",
            y="category_name",
            orientation="h",
            title="Top 10 Categories by Revenue",
            labels={
                "product_revenue": "Product Revenue (BRL)",
                "category_name": "Product Category"
            }
        )

        fig_category_revenue.update_layout(template="plotly_dark")
        st.plotly_chart(
            fig_category_revenue,
            use_container_width=True
        )

    with col2:
        fig_category_items = px.bar(
            top_categories.sort_values("items_sold"),
            x="items_sold",
            y="category_name",
            orientation="h",
            title="Top 10 Categories by Items Sold",
            labels={
                "items_sold": "Items Sold",
                "category_name": "Product Category"
            }
        )

        fig_category_items.update_layout(template="plotly_dark")
        st.plotly_chart(
            fig_category_items,
            use_container_width=True
        )

    st.subheader("Category Performance Details")

    st.dataframe(
        category_sales.head(20).style.format({
            "product_revenue": "R$ {:,.2f}",
            "average_item_price": "R$ {:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No category data available.")

st.divider()


# ============================================================
# 17. PAYMENT METHOD ANALYSIS
# ============================================================

st.header("💳 Payment Method Analysis")

if not payment_analysis.empty:

    col1, col2 = st.columns(2)

    with col1:
        fig_payment = px.pie(
            payment_analysis,
            names="payment_type",
            values="payment_value",
            hole=0.45,
            title="Payment Value by Method"
        )

        fig_payment.update_traces(
            textinfo="percent+label"
        )

        fig_payment.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig_payment,
            use_container_width=True
        )

    with col2:
        st.subheader("Payment Method Details")

        st.dataframe(
            payment_analysis.style.format({
                "payment_value": "R$ {:,.2f}",
                "payment_share": "{:.2f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Payment value is a separate measure from product revenue. "
        "An order may have multiple payment records."
    )

else:
    st.info("No payment data available.")

st.divider()


# ============================================================
# 18. CUSTOMER GEOGRAPHIC DISTRIBUTION
# ============================================================

st.header("🌎 Customer Geographic Distribution")

if not customer_geography.empty:

    top_states_revenue = customer_geography.nlargest(
        10,
        "product_revenue"
    )

    top_states_customers = customer_geography.nlargest(
        10,
        "unique_customers"
    )

    col1, col2 = st.columns(2)

    with col1:
        fig_state_revenue = px.bar(
            top_states_revenue.sort_values("product_revenue"),
            x="product_revenue",
            y="customer_state",
            orientation="h",
            title="Top 10 States by Product Revenue",
            labels={
                "product_revenue": "Product Revenue (BRL)",
                "customer_state": "Customer State"
            }
        )

        fig_state_revenue.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig_state_revenue,
            use_container_width=True
        )

    with col2:
        fig_state_customers = px.bar(
            top_states_customers.sort_values("unique_customers"),
            x="unique_customers",
            y="customer_state",
            orientation="h",
            title="Top 10 States by Customer Count",
            labels={
                "unique_customers": "Unique Customers",
                "customer_state": "Customer State"
            }
        )

        fig_state_customers.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig_state_customers,
            use_container_width=True
        )

    st.subheader("State-Level Performance")

    st.dataframe(
        customer_geography.style.format({
            "product_revenue": "R$ {:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No geographic data available.")

st.divider()


# ============================================================
# 19. DELIVERY PERFORMANCE
# ============================================================

st.header("🚚 Delivery Performance")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Average Delivery Time",
    f"{average_delivery_days:.2f} days"
)

col2.metric(
    "Late Orders",
    f"{late_orders:,}"
)

col3.metric(
    "Late Delivery Rate",
    f"{late_delivery_rate:.2f}%"
)

if not delivery_distribution.empty:

    fig_delivery = px.pie(
        delivery_distribution,
        names="Delivery Status",
        values="Orders",
        hole=0.45,
        title="On-Time vs Late Deliveries"
    )

    fig_delivery.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig_delivery,
        use_container_width=True
    )

    state_delivery = (
        delivery_data
        .groupby("customer_state", as_index=False)
        .agg(
            total_orders=("order_id", "nunique"),
            late_orders=(
                "delivery_delay_days",
                lambda values: (values > 0).sum()
            )
        )
    )

    state_delivery["late_rate"] = (
        state_delivery["late_orders"]
        / state_delivery["total_orders"]
        * 100
    )

    state_delivery = state_delivery.sort_values(
        "late_rate",
        ascending=False
    )

    fig_late_states = px.bar(
        state_delivery.head(10).sort_values("late_rate"),
        x="late_rate",
        y="customer_state",
        orientation="h",
        title="Top 10 States by Late Delivery Rate",
        labels={
            "late_rate": "Late Delivery Rate (%)",
            "customer_state": "Customer State"
        }
    )

    fig_late_states.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig_late_states,
        use_container_width=True
    )

    st.caption(
        "Delivery delay = actual delivery date minus estimated delivery date. "
        "Only delivered orders with all required dates are included. "
        "Positive delay indicates a late delivery."
    )

else:
    st.info("No delivery data available for the selected filters.")

st.divider()


# ============================================================
# 20. CUSTOMER SATISFACTION
# ============================================================

st.header("⭐ Customer Satisfaction")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Average Review Score",
    f"{average_review_score:.2f} / 5"
)

col2.metric(
    "Positive Reviews",
    f"{positive_reviews:,}"
)

col3.metric(
    "Negative Reviews",
    f"{negative_reviews:,}"
)

if not review_distribution.empty:

    fig_reviews = px.bar(
        review_distribution,
        x="Review Score",
        y="Review Count",
        title="Customer Review Distribution",
        text="Review Count",
        labels={
            "Review Score": "Review Score",
            "Review Count": "Review Count"
        }
    )

    fig_reviews.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig_reviews,
        use_container_width=True
    )

    col1, col2, col3 = st.columns(3)

    total_reviews = len(review_scores)

    col1.metric(
        "Positive Review Rate",
        f"{positive_reviews / total_reviews * 100:.2f}%"
        if total_reviews else "0%"
    )

    col2.metric(
        "Neutral Review Rate",
        f"{neutral_reviews / total_reviews * 100:.2f}%"
        if total_reviews else "0%"
    )

    col3.metric(
        "Negative Review Rate",
        f"{negative_reviews / total_reviews * 100:.2f}%"
        if total_reviews else "0%"
    )

else:
    st.info("No review data available.")

st.divider()


# ============================================================
# 21. CUSTOMER ANALYSIS
# ============================================================

st.header("👥 Customer Analytics")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Unique Customers",
    f"{unique_customers:,}"
)

col2.metric(
    "Repeat Customers",
    f"{repeat_customers:,}"
)

col3.metric(
    "Repeat Customer Rate",
    f"{repeat_customer_rate:.2f}%"
)

if not top_customers.empty:

    fig_top_customers = px.bar(
        top_customers.sort_values("product_revenue"),
        x="product_revenue",
        y="customer_display",
        orientation="h",
        title="Top 10 Customers by Product Spending",
        labels={
            "product_revenue": "Product Revenue (BRL)",
            "customer_display": "Customer ID"
        }
    )

    fig_top_customers.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig_top_customers,
        use_container_width=True
    )

    st.caption(
        "Customer spending is calculated using delivered product item prices "
        "and grouped by customer_unique_id."
    )

st.divider()


# ============================================================
# 22. BUSINESS INSIGHTS
# ============================================================

st.header("💡 Key Business Insights")

insight_col1, insight_col2 = st.columns(2)

with insight_col1:

    st.subheader("Sales and Customers")

    st.write(
        f"• The selected period contains **{total_orders:,} orders**."
    )

    st.write(
        f"• **{delivered_order_count:,} orders** were delivered."
    )

    st.write(
        f"• Delivered product revenue reached **R$ {product_revenue:,.2f}**."
    )

    st.write(
        f"• Average order value was **R$ {average_order_value:,.2f}**."
    )

    st.write(
        f"• Repeat customers represent **{repeat_customer_rate:.2f}%** "
        "of unique delivered customers."
    )

with insight_col2:

    st.subheader("Operations and Satisfaction")

    st.write(
        f"• Average delivery time was **{average_delivery_days:.2f} days**."
    )

    st.write(
        f"• Late delivery rate was **{late_delivery_rate:.2f}%**."
    )

    st.write(
        f"• Average review score was **{average_review_score:.2f}/5**."
    )

    st.write(
        f"• Positive reviews: **{positive_reviews:,}**."
    )

    st.write(
        f"• Negative reviews: **{negative_reviews:,}**."
    )


# ============================================================
# 23. DATA EXPORT
# ============================================================

st.header("📥 Download Filtered Data")

col1, col2, col3 = st.columns(3)

with col1:
    orders_csv = filtered_orders.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Orders CSV",
        data=orders_csv,
        file_name="filtered_orders.csv",
        mime="text/csv"
    )

with col2:
    items_csv = delivered_items.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Delivered Items CSV",
        data=items_csv,
        file_name="delivered_items.csv",
        mime="text/csv"
    )

with col3:
    payments_csv = delivered_payments.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Payments CSV",
        data=payments_csv,
        file_name="delivered_payments.csv",
        mime="text/csv"
    )


# ============================================================
# 24. FOOTER
# ============================================================

st.divider()

st.caption(
    "Dataset: Brazilian E-Commerce Public Dataset by Olist | "
    "Built with Python, Pandas, Plotly, SQLite and Streamlit."
)

st.caption(
    "Methodology: Product revenue is calculated from delivered order-item "
    "prices and excludes freight. Payment value is reported separately. "
    "No profit or margin metrics are calculated because product cost data "
    "is not available in this dataset."
)