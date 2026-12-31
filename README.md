# Retail Business Intelligence & Sales Performance Analytics

A reproducible retail analytics project using Python, Pandas, NumPy, Matplotlib and SQL. It demonstrates a practical workflow: data validation → cleaning → feature engineering → EDA → business summaries → visual reporting.

> **Important:** The included dataset is synthetic. It is useful for demonstrating analytical methods, but its findings are not evidence about a real retailer.

## Dashboard Preview

![Retail Sales Dashboard](images/dashboard.png)

*Built with Python and Matplotlib on synthetic data.*

## Project workflow

Raw dataset → Data cleaning (Python) → Exploratory data analysis → Business analysis → SQL analysis → Power BI dashboard (planned) → [Business recommendations](RECOMMENDATIONS.md)

![Monthly revenue and profit](images/01_monthly_revenue_profit.png)
![Profit margin by category](images/03_category_margin.png)
![Profit margin by discount](images/05_discount_margin.png)

## Project objectives

- Measure revenue, profit, order volume, average order value and profit margin.
- Compare product categories and regions.
- Analyze monthly sales performance.
- Explore the association between discount levels and profitability.
- Produce an auditable cleaning log, reusable CSV summaries and visualizations.
- Demonstrate SQL skills through business-focused queries.

## Tech stack

Python, Pandas, NumPy, Matplotlib, SQLite-compatible SQL, pytest.

## Repository structure

```text
retail-sales-analysis/
├── sales_raw.csv                 # generated raw synthetic data
├── generate_data.py              # reproducible dataset generator
├── analysis.py                   # cleaning, analysis, charts and report
├── requirements.txt
├── RECOMMENDATIONS.md
├── images/
├── sql/
│   └── analysis_queries.sql
├── tests/
│   └── test_analysis.py
├── output/                       # generated when analysis runs
│   ├── sales_cleaned.csv
│   ├── rejected_rows.csv
│   ├── *_summary.csv
│   ├── data_quality_audit.csv
│   ├── REPORT.md
│   └── visuals/
└── README.md
```

## Run locally

```bash
git clone https://github.com/mohdsaadqureshi/retail-sales-analysis.git
cd retail-sales-analysis
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
python generate_data.py
python analysis.py
pytest -q
```

To analyze a different CSV with the same required columns:

```bash
python analysis.py --data path/to/your_sales.csv
```

## Data dictionary

| Column | Meaning |
|---|---|
| order_id | Unique transaction/order identifier |
| date | Transaction date |
| region | Sales region |
| category | Product category |
| quantity | Units purchased |
| unit_price | Price per unit in ₹ |
| discount | Discount fraction, from 0 to 1 |
| profit | Profit value supplied by the source dataset |

## Data quality decisions

- Remove exact duplicate rows.
- Convert numeric and date columns explicitly; malformed values are audited.
- Reject records with invalid dates, non-positive quantities, negative prices, discounts outside 0–1, or missing profit.
- Preserve valid transactions with missing region by labelling the region `Unknown`.
- Retain the supplied profit field and calculate net revenue independently.

Rejected records are exported to `output/rejected_rows.csv`; the audit is saved to `output/data_quality_audit.csv`.

## Metric definitions

- Gross revenue = quantity × unit price
- Net revenue = gross revenue × (1 − discount)
- Profit margin = profit ÷ net revenue × 100
- Average order value = net revenue ÷ distinct order count

The project assumes `profit` is already expressed as a monetary value. Confirm its business definition before using a different dataset.

## Business questions

1. Which categories generate the most revenue and profit?
2. Which categories have the strongest profit margins?
3. Which regions contribute the most revenue?
4. How does revenue change month by month?
5. How does reported margin vary across discount groups?

Discount analysis is descriptive. It does not establish that discounts caused changes in profit. A causal assessment would need controls such as product mix, baseline demand, campaign timing and stock availability.

## SQL practice

Import `output/sales_cleaned.csv` into a table named `sales`, then run the queries in `sql/analysis_queries.sql`. The queries cover KPI reporting, category performance, regional performance, monthly trends and discount analysis.

## Power BI dashboard plan

Import `output/sales_cleaned.csv` into Power BI and create:

**Executive overview**
- Cards: Net Revenue, Profit, Orders, Average Order Value, Profit Margin.
- Slicers: Date, Region, Category.

**Sales performance**
- Line chart: monthly revenue and profit.
- Bar chart: revenue by category.
- Bar chart: revenue by region.

**Profitability**
- Bar chart: profit margin by category.
- Column chart: profit by discount level.
- Matrix: category × region with revenue, profit and margin.

Suggested DAX measures:

```DAX
Total Revenue = SUM(sales[revenue])
Total Profit = SUM(sales[profit])
Total Orders = DISTINCTCOUNT(sales[order_id])
Average Order Value = DIVIDE([Total Revenue], [Total Orders])
Profit Margin % = DIVIDE([Total Profit], [Total Revenue]) * 100
```

## Limitations and next steps

- Synthetic data encodes assumptions and is not representative of an actual retailer.
- There is no product identifier, customer identifier, cost breakdown or inventory data, so product-level ranking, customer segmentation and stock optimization are out of scope.
- Next improvement: repeat the workflow with a documented real-world dataset, preserve its source/license, and compare whether the same patterns hold.

## Author

Mohd Saad Qureshi
