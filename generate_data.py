"""Create a synthetic, deliberately messy retail sales dataset."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
n = 5000
products = {"Electronics": 8000, "Clothing": 1500, "Home": 2500, "Grocery": 400}
cat = rng.choice(list(products), n, p=[.2, .3, .2, .3])
dates = pd.date_range("2025-01-01", "2025-12-31")
w = np.where(dates.month.isin([10, 11]), 1.8, 1.0)
df = pd.DataFrame({
    "order_id": np.arange(1, n + 1),
    "date": rng.choice(dates, n, p=w / w.sum()),
    "region": rng.choice(["North", "South", "East", "West"], n),
    "category": cat,
    "quantity": rng.integers(1, 6, n),
    "unit_price": [round(products[c] * rng.uniform(.6, 1.4), 2) for c in cat],
    "discount": rng.choice([0, .1, .2, .3], n, p=[.5, .25, .15, .1]),
})
base = df.category.map({"Electronics": .18, "Clothing": .40, "Home": .30, "Grocery": .15})
df["profit"] = (df.quantity * df.unit_price * (1 - df.discount)
                * (base - df.discount * .8 + rng.normal(0, .04, n))).round(2)
df.loc[rng.choice(n, 100, replace=False), "region"] = np.nan
df = pd.concat([df, df.sample(50, random_state=1)])
df.to_csv("sales_raw.csv", index=False)
