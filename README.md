# ☕ Cafe Sales — Data Cleaning & Visualization Project

A complete data preprocessing and visualization pipeline demonstrating real-world data wrangling skills on a messy synthetic dataset.

## 🎯 Objectives

- **Handle missing values** using imputation strategies (median, mode)
- **Remove duplicates** and detect outliers using the IQR method
- **Standardize inconsistent data** (mixed casing, whitespace, date formats)
- **Create 10+ publication-quality visualizations** with Matplotlib & Seaborn
- **Build an interactive HTML dashboard** summarizing key business insights

## 📁 Project Structure

```
├── data/
│   ├── raw/                           # Original dirty dataset
│   │   └── cafe_sales_dirty.csv
│   └── cleaned/                       # Cleaned output
│       └── cafe_sales_cleaned.csv
├── notebooks/
│   ├── 01_data_loading.py             # Load & inspect data quality
│   ├── 02_data_cleaning.py            # Clean & preprocess
│   ├── 03_eda_visualization.py        # 10 visualizations
│   └── 04_dashboard.py               # Combined dashboard + HTML
├── reports/                           # Generated charts & dashboard
│   ├── dashboard.html                 # ← Open this in your browser!
│   ├── dashboard.png
│   └── *.png
├── generate_dataset.py                # Synthetic data generator
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the dirty dataset
python generate_dataset.py

# 3. Run the pipeline (in order)
python notebooks/01_data_loading.py
python notebooks/02_data_cleaning.py
python notebooks/03_eda_visualization.py
python notebooks/04_dashboard.py

# 4. Open the dashboard
start reports/dashboard.html
```

## 🛠️ Tech Stack

| Library    | Purpose                          |
|------------|----------------------------------|
| Pandas     | Data manipulation & analysis     |
| NumPy      | Numerical operations             |
| Matplotlib | Base plotting & dashboard layout |
| Seaborn    | Statistical visualization        |

## 📊 Dataset Details

**Dirty Cafe Sales** — A synthetic dataset with ~10,000 rows containing intentional data quality issues:

| Issue                  | Description                              |
|------------------------|------------------------------------------|
| Missing values (~12%)  | NaN across multiple columns              |
| Duplicates (~3%)       | Exact duplicate rows                     |
| Inconsistent strings   | Mixed casing, extra whitespace           |
| Bad date formats       | 6 different date format variations       |
| Invalid prices         | `$` prefixes, "ERROR" strings, negatives |
| Non-positive quantities| Zeros and negative values                |

## 📈 Visualizations

1. **Monthly Revenue Trend** — Line chart with order volume overlay
2. **Top-Selling Items** — Horizontal bar chart ranked by revenue
3. **Revenue by Store Location** — Grouped bar chart
4. **Payment Method Distribution** — Donut chart
5. **Sales by Day of Week** — Bar chart highlighting weekends
6. **Price Distributions** — Histograms for unit price & totals
7. **Correlation Heatmap** — Numeric feature correlations
8. **Outlier Analysis** — Box plots with summary statistics
9. **Monthly Revenue Heatmap** — Day-of-week × month grid
10. **Category Performance** — Beverages vs Food comparison

## 🧹 Cleaning Pipeline

```
Raw Data → Remove Duplicates → Drop Empty Rows → Standardize Strings
→ Clean Prices → Clean Quantities → Parse Dates → Impute Missing Values
→ Recalculate Totals → Detect/Cap Outliers → Add Derived Features → Done!
```

## 📝 Key Learnings

- Data preprocessing is the most time-consuming step in any data project
- String standardization (`.str.strip().str.title()`) catches many formatting issues
- IQR-based outlier detection provides a robust, non-parametric approach
- Per-group imputation (e.g., median price per item) preserves data distributions
- Dark-themed visualizations with consistent styling create professional reports
