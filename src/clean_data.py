"""Clean the raw orders and load them into CSV and SQLite."""
import sqlite3
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"

df = pd.read_csv(DATA / "orders_raw.csv", parse_dates=["order_date"])
raw_rows = len(df)
df = df.drop_duplicates()
duplicates = raw_rows - len(df)
df["category"] = df["category"].str.strip().str.title()
missing = int(df["region"].isna().sum())
df["region"] = df["region"].fillna("Unknown")  # keep the revenue, flag the gap

assert df["order_id"].is_unique
assert (df["sales"] > 0).all()

df = df.sort_values(["order_date", "order_id"])
df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")
df.to_csv(DATA / "orders_clean.csv", index=False)
with sqlite3.connect(DATA / "retail.db") as con:
    df.to_sql("orders", con, index=False, if_exists="replace")
print(f"Removed {duplicates} duplicates, flagged {missing} missing regions, {len(df):,} rows kept")
