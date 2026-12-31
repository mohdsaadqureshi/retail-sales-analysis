"""Clean the data, analyse it, save charts and a findings report."""
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.read_csv("sales_raw.csv", parse_dates=["date"])
raw = len(df)
df = df.drop_duplicates()
dupes = raw - len(df)
missing = int(df.region.isna().sum())
df["region"] = df.region.fillna("Unknown")
df["revenue"] = df.quantity * df.unit_price * (1 - df.discount)

def summary(col):
    g = df.groupby(col)[["revenue", "profit"]].sum()
    g["margin_%"] = g.profit / g.revenue * 100
    return g.round(1)

cat, reg, disc = summary("category"), summary("region"), summary("discount")
month = df.groupby(df.date.dt.month).revenue.sum()

fig, ax = plt.subplots(2, 2, figsize=(12, 8))
(month / 1e6).plot(ax=ax[0, 0], marker="o", title="Monthly revenue (₹ million)")
(cat.revenue / 1e6).plot.bar(ax=ax[0, 1], title="Revenue by category (₹ million)")
cat["margin_%"].plot.bar(ax=ax[1, 0], title="Profit margin by category (%)")
disc["margin_%"].plot.bar(ax=ax[1, 1], title="Profit margin by discount level (%)")
plt.tight_layout()
plt.savefig("dashboard.png", dpi=150)

def table(t):
    return "```\n" + t.to_string() + "\n```"

report = f"""# Retail Sales Analysis, 2025 (synthetic data)

## Questions
1. Which categories drive revenue and profit?
2. How do sales vary by month and region?
3. Do discounts hurt profitability?

## Cleaning
Removed {dupes} duplicate rows and labelled {missing} missing regions as "Unknown".

## Results
Total revenue: ₹{df.revenue.sum():,.0f}. Total profit: ₹{df.profit.sum():,.0f}.
Peak month: {month.idxmax()}. Lowest month: {month.idxmin()}.

### Category
{table(cat)}

### Region
{table(reg)}

### Discount
{table(disc)}
"""
open("REPORT.md", "w").write(report)
print(report)
