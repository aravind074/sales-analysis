# Sales Performance Dashboard

An interactive sales analytics dashboard built with Python and Streamlit. Designed to help business teams track KPIs, compare regional performance, and explore category-level trends — similar to what Power BI delivers but fully in Python.

---

## What this project does

I worked with a retail sales dataset covering 2 years of transactions across 5 regions and multiple product categories. The goal was to clean the raw data, compute key business metrics, and present everything in one interactive dashboard with filter controls.

**Key things covered:**
- Cleaned raw sales data (removed duplicates, fixed data types, created new columns)
- Built 10+ KPIs: total revenue, profit margin, avg order value, return rate, etc.
- Created 8 charts: monthly trends, regional heatmaps, category breakdown, top sales reps
- Built a live Streamlit dashboard with drill-through filters by year, region, category, and segment

---

## Screenshots

| Monthly Revenue Trend | Regional Heatmap |
|---|---|
| ![trend](outputs/charts/monthly_trend.png) | ![heatmap](outputs/charts/regional_heatmap.png) |

| Category Performance | Top Sales Reps |
|---|---|
| ![category](outputs/charts/category_performance.png) | ![reps](outputs/charts/top_sales_reps.png) |

---

## How to run it

```bash
pip install -r requirements.txt
python src/clean.py        # clean the raw data
python src/analysis.py     # generate charts
streamlit run dashboard.py # launch the dashboard
```

---

## Files in this repo

```
sales-dashboard/
├── dashboard.py           # Streamlit app — run this
├── requirements.txt
├── src/
│   ├── clean.py           # data cleaning pipeline
│   └── analysis.py        # KPI calculations + charts
├── data/
│   ├── raw_sales.csv      # original data
│   └── sales_data.csv     # cleaned version
└── outputs/
    └── charts/            # saved chart images
```

---

## Tech used

Python · Pandas · Matplotlib · Seaborn · Streamlit · Plotly

---

## Dataset

Retail sales transaction data (synthetic, generated for this project).
Fields: Order ID, Date, Region, Category, Sub-Category, Sales Rep, Quantity, Revenue, Profit, Discount, Returns, Customer Segment.
