"""Retail Sales Analysis - reproducible cleaning, EDA, exports and dashboard."""
from pathlib import Path
import argparse
import logging
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "sales_raw.csv"
OUTPUT_DIR = BASE_DIR / "output"
VISUALS_DIR = OUTPUT_DIR / "visuals"
REQUIRED = {"order_id", "date", "region", "category", "quantity", "unit_price", "discount", "profit"}

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {path}. Run `python generate_data.py` first "
            "or place your CSV at this path."
        )
    df = pd.read_csv(path)
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")
    return df


def clean_data(raw: pd.DataFrame):
    """Return cleaned data and a transparent data-quality audit."""
    df = raw.copy()
    audit = {"rows_received": len(df)}

    before = len(df)
    df = df.drop_duplicates()
    audit["exact_duplicates_removed"] = before - len(df)

    # Convert types explicitly; malformed values become missing and are audited.
    for col in ["quantity", "unit_price", "discount", "profit"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    audit["invalid_or_missing_dates"] = int(df["date"].isna().sum())
    audit["invalid_or_missing_quantity"] = int(df["quantity"].isna().sum())
    audit["invalid_or_missing_unit_price"] = int(df["unit_price"].isna().sum())
    audit["invalid_or_missing_discount"] = int(df["discount"].isna().sum())
    audit["invalid_or_missing_profit"] = int(df["profit"].isna().sum())

    # A transaction without valid date, quantity or price cannot support sales analysis.
    valid = (
        df["date"].notna()
        & df["quantity"].notna() & (df["quantity"] > 0)
        & df["unit_price"].notna() & (df["unit_price"] >= 0)
        & df["discount"].notna() & df["discount"].between(0, 1)
        & df["profit"].notna()
    )
    audit["invalid_rows_removed"] = int((~valid).sum())
    rejected = df.loc[~valid].copy()
    df = df.loc[valid].copy()

    audit["missing_regions_filled"] = int(df["region"].isna().sum())
    df["region"] = df["region"].fillna("Unknown").astype(str).str.strip().replace("", "Unknown")
    df["category"] = df["category"].astype(str).str.strip().str.title()

    # The supplied profit column is retained; net revenue is independently calculated.
    df["gross_revenue"] = df["quantity"] * df["unit_price"]
    df["revenue"] = df["gross_revenue"] * (1 - df["discount"])
    df["profit_margin_pct"] = (df["profit"] / df["revenue"].where(df["revenue"] != 0)) * 100
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    df["year_month"] = df["date"].dt.to_period("M").astype(str)
    audit["rows_after_cleaning"] = len(df)
    audit["rows_rejected"] = len(rejected)
    return df, rejected, audit


def safe_margin(profit, revenue):
    return (profit / revenue * 100) if revenue else 0.0


def build_summaries(df):
    category = df.groupby("category", dropna=False).agg(
        orders=("order_id", "nunique"), units=("quantity", "sum"),
        revenue=("revenue", "sum"), profit=("profit", "sum")
    )
    region = df.groupby("region", dropna=False).agg(
        orders=("order_id", "nunique"), revenue=("revenue", "sum"), profit=("profit", "sum")
    )
    discount = df.groupby("discount", dropna=False).agg(
        orders=("order_id", "nunique"), units=("quantity", "sum"),
        revenue=("revenue", "sum"), profit=("profit", "sum")
    )
    for table in (category, region, discount):
        table["margin_pct"] = table.apply(lambda r: safe_margin(r["profit"], r["revenue"]), axis=1)
    monthly = df.groupby("year_month").agg(
        orders=("order_id", "nunique"), revenue=("revenue", "sum"), profit=("profit", "sum")
    ).sort_index()
    monthly["margin_pct"] = monthly.apply(lambda r: safe_margin(r["profit"], r["revenue"]), axis=1)
    return category, region, discount, monthly


def make_charts(df, category, region, discount, monthly):
    VISUALS_DIR.mkdir(parents=True, exist_ok=True)
    # Monthly revenue and profit
    fig, ax = plt.subplots(figsize=(11, 5))
    monthly[["revenue", "profit"]].plot(ax=ax, marker="o")
    ax.set_title("Monthly Revenue and Profit")
    ax.set_ylabel("Amount (₹)")
    ax.set_xlabel("Month")
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(VISUALS_DIR / "01_monthly_revenue_profit.png", dpi=160)
    plt.close(fig)

    # Category revenue and profit
    fig, ax = plt.subplots(figsize=(9, 5))
    category[["revenue", "profit"]].sort_values("revenue").plot.bar(ax=ax)
    ax.set_title("Revenue and Profit by Category")
    ax.set_ylabel("Amount (₹)")
    ax.set_xlabel("")
    ax.grid(axis="y", alpha=.25)
    fig.tight_layout()
    fig.savefig(VISUALS_DIR / "02_category_performance.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    category["margin_pct"].sort_values().plot.barh(ax=ax)
    ax.set_title("Profit Margin by Category")
    ax.set_xlabel("Profit margin (%)")
    fig.tight_layout()
    fig.savefig(VISUALS_DIR / "03_category_margin.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    region["revenue"].sort_values().plot.barh(ax=ax)
    ax.set_title("Revenue by Region")
    ax.set_xlabel("Revenue (₹)")
    fig.tight_layout()
    fig.savefig(VISUALS_DIR / "04_region_revenue.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    (discount["margin_pct"].sort_index() if hasattr(discount["margin_pct"], "sort_index") else discount["margin_pct"]).plot(
        ax=ax, marker="o"
    )
    ax.set_title("Profit Margin by Discount Rate")
    ax.set_xlabel("Discount rate")
    ax.set_ylabel("Profit margin (%)")
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(VISUALS_DIR / "05_discount_margin.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    category["orders"].sort_values().plot.barh(ax=ax)
    ax.set_title("Orders by Category")
    ax.set_xlabel("Distinct orders")
    fig.tight_layout()
    fig.savefig(VISUALS_DIR / "06_category_orders.png", dpi=160)
    plt.close(fig)


def create_report(df, audit, category, region, discount, monthly):
    total_revenue = df["revenue"].sum()
    total_profit = df["profit"].sum()
    total_orders = df["order_id"].nunique()
    aov = total_revenue / total_orders if total_orders else 0
    overall_margin = safe_margin(total_profit, total_revenue)
    best_month = monthly["revenue"].idxmax() if len(monthly) else "N/A"
    low_month = monthly["revenue"].idxmin() if len(monthly) else "N/A"
    best_category = category["revenue"].idxmax() if len(category) else "N/A"
    best_region = region["revenue"].idxmax() if len(region) else "N/A"

    report = f"""# Retail Sales Analysis

> **Dataset limitation:** This repository's dataset is synthetically generated. The findings demonstrate an analytical workflow and must not be represented as results from a real retailer.

## Executive summary

| KPI | Result |
|---|---:|
| Net revenue | ₹{total_revenue:,.2f} |
| Profit | ₹{total_profit:,.2f} |
| Distinct orders | {total_orders:,} |
| Average order value | ₹{aov:,.2f} |
| Overall profit margin | {overall_margin:.2f}% |

## Key observations

- Highest-revenue category: **{best_category}**.
- Highest-revenue region: **{best_region}**.
- Highest-revenue month: **{best_month}**.
- Lowest-revenue month: **{low_month}**.

These are descriptive findings, not causal conclusions. In particular, discount-level differences do not prove that discounts caused changes in profitability.

## Data quality audit

| Check | Rows |
|---|---:|
| Rows received | {audit['rows_received']:,} |
| Exact duplicates removed | {audit['exact_duplicates_removed']:,} |
| Invalid/missing dates | {audit['invalid_or_missing_dates']:,} |
| Invalid/missing quantities | {audit['invalid_or_missing_quantity']:,} |
| Invalid/missing unit prices | {audit['invalid_or_missing_unit_price']:,} |
| Invalid/missing discounts | {audit['invalid_or_missing_discount']:,} |
| Invalid/missing profit values | {audit['invalid_or_missing_profit']:,} |
| Invalid rows removed | {audit['invalid_rows_removed']:,} |
| Missing regions filled | {audit['missing_regions_filled']:,} |
| Rows retained | {audit['rows_after_cleaning']:,} |

## Category performance

{category.round(2).to_markdown()}

## Regional performance

{region.round(2).to_markdown()}

## Discount performance

{discount.round(2).to_markdown()}

## Monthly performance

{monthly.round(2).to_markdown()}

## Recommendations for a real retailer

1. Compare category-level margin and revenue together before allocating inventory or marketing budgets.
2. Evaluate discounts using incremental units, revenue and contribution profit—not margin percentage alone.
3. Investigate low-performing months with campaign, stock availability and traffic data before changing strategy.
4. Validate these patterns against real point-of-sale data before making operational decisions.

## Methodology and metric definitions

- **Gross revenue** = quantity × unit price.
- **Net revenue** = gross revenue × (1 − discount).
- **Profit margin** = profit ÷ net revenue × 100.
- Orders are counted as distinct `order_id` values.
- The supplied `profit` field is retained as the source profit measure; this script does not independently validate its accounting definition.
"""
    (OUTPUT_DIR / "REPORT.md").write_text(report, encoding="utf-8")
    return report


def run(data_path=DATA_FILE):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = load_data(Path(data_path))
    df, rejected, audit = clean_data(raw)
    if df.empty:
        raise ValueError("No valid records remain after cleaning.")
    category, region, discount, monthly = build_summaries(df)
    df.to_csv(OUTPUT_DIR / "sales_cleaned.csv", index=False)
    rejected.to_csv(OUTPUT_DIR / "rejected_rows.csv", index=False)
    category.to_csv(OUTPUT_DIR / "category_summary.csv")
    region.to_csv(OUTPUT_DIR / "region_summary.csv")
    discount.to_csv(OUTPUT_DIR / "discount_summary.csv")
    monthly.to_csv(OUTPUT_DIR / "monthly_summary.csv")
    pd.Series(audit, name="count").to_csv(OUTPUT_DIR / "data_quality_audit.csv")
    make_charts(df, category, region, discount, monthly)
    report = create_report(df, audit, category, region, discount, monthly)
    logging.info("Analysis complete. Outputs saved in %s", OUTPUT_DIR)
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run retail sales analysis.")
    parser.add_argument("--data", type=Path, default=DATA_FILE, help="Path to source CSV")
    args = parser.parse_args()
    run(args.data)
