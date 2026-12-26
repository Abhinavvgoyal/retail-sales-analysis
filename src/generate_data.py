"""Create a synthetic, deliberately messy retail orders file."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
N = 6000

# category: (typical price, cost as a share of price)
CATS = {"Electronics": (220, 0.74), "Furniture": (180, 0.72),
        "Office Supplies": (25, 0.55), "Clothing": (45, 0.50)}

days = pd.date_range("2024-01-01", "2025-12-31")
weight = np.where(days.month.isin([10, 11, 12]), 1.6, 1.0) * np.where(days.year == 2025, 1.15, 1.0)
cat = rng.choice(list(CATS), N, p=[0.22, 0.15, 0.38, 0.25])
discount = rng.choice([0, 0.1, 0.2, 0.3, 0.4], N, p=[0.45, 0.25, 0.15, 0.10, 0.05])
price = np.array([CATS[c][0] for c in cat]) * rng.lognormal(0, 0.3, N)
qty = rng.integers(1, 6, N)
sales = price * qty * (1 - discount)
cost = price * qty * np.array([CATS[c][1] for c in cat])

df = pd.DataFrame({
    "order_id": [f"ORD-{i:05d}" for i in range(1, N + 1)],
    "order_date": rng.choice(days, N, p=weight / weight.sum()),
    "customer_id": [f"C{i:04d}" for i in rng.integers(1, 1201, N)],
    "region": rng.choice(["North", "South", "East", "West"], N),
    "category": cat, "quantity": qty, "discount": discount,
    "sales": sales.round(2), "profit": (sales - cost).round(2),
})

# Inject quality problems for the cleaning step
df.loc[rng.choice(N, 200, replace=False), "region"] = None
idx = rng.choice(N, 300, replace=False)
df.loc[idx, "category"] = df.loc[idx, "category"].str.upper() + "  "
df = pd.concat([df, df.sample(120, random_state=1)]).sample(frac=1, random_state=2)

(ROOT / "data").mkdir(exist_ok=True)
df.to_csv(ROOT / "data" / "orders_raw.csv", index=False)
print(f"Wrote {len(df):,} rows")
