# 📊 E-Commerce Sales & Business Analytics Dashboard

An interactive Business Intelligence dashboard built using Python, SQL, Pandas, Plotly, and Streamlit to analyze Brazilian e-commerce sales data and generate actionable business insights.

## 📌 Project Overview

This project analyzes the Brazilian E-Commerce Public Dataset by Olist to understand sales performance, customer purchasing behavior, product performance, payment preferences, delivery efficiency, seller performance, and customer satisfaction.

The objective is to transform raw transactional data into meaningful business insights through data cleaning, SQL analysis, and interactive visualization.

## 🎯 Business Objectives

- Analyze overall e-commerce sales performance.
- Identify top-performing product categories.
- Understand customer purchasing and repeat-purchase behavior.
- Evaluate payment methods and installment preferences.
- Measure delivery performance and late-delivery rates.
- Analyze customer satisfaction and review patterns.
- Understand seller performance and geographic distribution.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data analysis and processing |
| Pandas | Data manipulation and cleaning |
| NumPy | Numerical operations |
| SQL | Business queries and database analysis |
| SQLite | Relational data storage |
| SQLAlchemy | Database connectivity |
| Plotly | Interactive visualizations |
| Streamlit | Interactive dashboard |
| Git & GitHub | Version control |

## 📂 Project Structure

```text
Ecommerce-Sales-Analytics/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── database/
│   └── ecommerce.db
│
├── src/
│   ├── cardinality_analysis.py
│   ├── category_analysis.py
│   ├── customer_analysis.py
│   ├── data_cleaning.py
│   ├── data_cleaning_validation.py
│   ├── data_inspection.py
│   ├── data_quality_checks.py
│   ├── database_loader.py
│   ├── database_validation.py
│   ├── delivered_mismatch_analysis.py
│   ├── delivery_analysis.py
│   ├── geographic_analysis.py
│   ├── payment_analysis.py
│   ├── payment_analysis_business.py
│   ├── payment_discrepancy_verification.py
│   ├── relationship_analysis.py
│   ├── revenue_reconciliation.py
│   ├── review_analysis.py
│   ├── seller_analysis.py
│   └── sql_business_analysis.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## 📈 Key Business Insights

The following findings were obtained from the dataset analysis:

### Sales Performance
- Total orders: 99,441
- Delivered orders: 96,478
- Delivery rate: 97.02%
- Delivered product revenue: R$13.22 million
- Average order value: R$137.04

### Customer Analytics
- Unique customers with delivered orders: 93,358
- Repeat customers: 2,801
- Repeat customer rate: 3.00%

### Product Analytics
- Health & Beauty generated approximately R$1.23 million in product revenue.
- Watches & Gifts generated approximately R$1.17 million.
- The top five product categories contributed approximately 39.83% of delivered product revenue.

### Payment Analytics
- Credit cards accounted for approximately 78.46% of delivered-order payment value.
- Boleto accounted for approximately 17.96%.
- 2,875 delivered orders had multiple payment records.

### Delivery Analytics
- Average delivery time: 12.56 days.
- Average estimated delivery time: 23.74 days.
- Late deliveries: 8.11%.
- On-time or early deliveries: 91.89%.

### Customer Satisfaction
- Average review score: 4.16/5.
- Positive reviews: 78.92%.
- Negative reviews: 12.81%.

*Note: Metrics use their respective analytical populations and definitions. For example, review statistics are based on review records, while delivery statistics exclude orders missing the relevant delivery dates.*

## 📊 Dashboard Features

- Interactive KPI cards.
- Purchase date range filtering.
- Customer state filtering.
- Monthly sales performance analysis.
- Product and category performance.
- Customer analytics.
- Payment behavior analysis.
- Delivery performance analysis.
- Customer review analysis.
- Geographic and seller analytics.

## 📁 Dataset

**Brazilian E-Commerce Public Dataset by Olist**

The dataset contains approximately 100,000 orders from 2016 to 2018 and includes information about:

- Customers
- Orders
- Order items
- Payments
- Reviews
- Products
- Sellers
- Geolocation
- Product category translations

Download the dataset from Kaggle:

Search for: `Brazilian E-Commerce Public Dataset by Olist`

After downloading, place the original CSV files inside `data/raw/`.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/mmehraj009/ecommerce-sales-business-analytics.git
```

### 2. Navigate to the project directory

```bash
cd ecommerce-sales-business-analytics
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Prepare the dataset

Download the Olist dataset and place its CSV files in:

```text
data/raw/
```

### 7. Run the data preparation scripts

Run the scripts in the following order:

```bash
python src/data_cleaning.py
python src/data_cleaning_validation.py
python src/database_loader.py
python src/database_validation.py
```

This creates the processed datasets and SQLite database required for analysis.

### 8. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## ⚠️ Important Notes and Limitations

- Revenue represents product item prices and excludes freight unless explicitly stated otherwise.
- Average Order Value is calculated using delivered product revenue divided by delivered orders.
- The dataset does not contain product cost information; therefore, profit analysis is not included.
- Payment values may differ from item prices plus freight. Reconciliation discrepancies are documented rather than artificially corrected.
- Delivery performance excludes orders with missing delivery dates.
- Correlation between delivery delays and customer reviews does not establish causation.

## 📸 Dashboard Screenshots

Explore the interactive dashboard and its analytical modules.

### 1. Dashboard Overview
![Dashboard Overview](screenshots/dashboard_overview.png)

### 2. Sales Performance
![Sales Performance](screenshots/sales_performance.png)

### 3. Monthly Orders and Freight
![Monthly Orders and Freight](screenshots/monthly_orders_and_freight.png)

### 4. Product Category Performance
![Product Category Performance](screenshots/product_category_performance.png)

### 5. Category Performance Details
![Category Performance Details](screenshots/category_performance_details.png)

### 6. Customer Analytics
![Customer Analytics](screenshots/customer_analytics.png)

### 7. Customer Satisfaction Analysis
![Customer Satisfaction Analysis](screenshots/customer_satisfation_analysis.png)

### 8. Payment Analytics
![Payment Analytics](screenshots/payment_analytics.png)

### 9. Delivery Performance
![Delivery Performance](screenshots/delivery_performance.png)

### 10. Seller Performance
![Seller Performance](screenshots/seller_performance.png)

### 11. Geographic Analysis
![Geographic Analysis](screenshots/geographic_analysis.png)

### 12. Business Insights
![Business Insights](screenshots/business_insights.png)

### 13. Filtered Data Export
![Filtered Data Export](screenshots/filtered_data_export.png)

## 👨‍💻 Author

**Meftahul Mehraj Mahin**

B.Tech — Electronics & Communication Engineering  
Minor — Data Science

GitHub: https://github.com/mmehraj009

---

⭐ If you find this project useful, consider giving the repository a star!
