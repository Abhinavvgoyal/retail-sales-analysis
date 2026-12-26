"""Run the SQL queries and draw the charts."""
import sqlite3
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
queries = [q.strip() for q in (ROOT / "sql" / "queries.sql").read_text().split(";") if q.strip()]

with sqlite3.connect(ROOT / "data" / "retail.db") as con:
    results = [pd.read_sql(q, con) for q in queries]

for q, r in zip(queries, results):
    print(q.splitlines()[0])
    print(r.to_string(index=False), "\n")

_, category, discount, monthly, _ = results
(ROOT / "images").mkdir(exist_ok=True)

def save(name, title, ylabel):
    plt.title(title)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(ROOT / "images" / name, dpi=150)
    plt.close()

plt.figure(figsize=(10, 4))
plt.plot(monthly["month"], monthly["revenue"], marker="o")
plt.xticks(rotation=60)
plt.ylim(bottom=0)
save("monthly_revenue.png", "Monthly revenue", "Revenue ($)")

plt.figure(figsize=(8, 4))
plt.bar(category["category"], category["profit"])
save("category_profit.png", "Profit by category", "Profit ($)")

plt.figure(figsize=(8, 4))
plt.bar(discount["discount_pct"].astype(str) + "%", discount["margin_pct"],
        color=["#2a7f62" if m >= 0 else "#c0392b" for m in discount["margin_pct"]])
plt.axhline(0, color="black", linewidth=0.8)
save("discount_margin.png", "Profit margin by discount level", "Margin (%)")
