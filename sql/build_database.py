"""
Rebuilds sql/olist.db from the cleaned CSVs in data/cleaned/.
The .db file itself isn't checked into the repo (large binary) — run this
once after cloning to regenerate it locally.

Run: python build_database.py   (from inside sql/)
"""
import pandas as pd
import sqlite3

CLEAN_DIR = "../data/cleaned"

tables = {
    "orders": f"{CLEAN_DIR}/orders_clean.csv",
    "customers": f"{CLEAN_DIR}/customers_clean.csv",
    "order_items": f"{CLEAN_DIR}/order_items_clean.csv",
    "payments": f"{CLEAN_DIR}/payments_clean.csv",
    "reviews": f"{CLEAN_DIR}/reviews_clean.csv",
    "products": f"{CLEAN_DIR}/products_clean.csv",
    "sellers": f"{CLEAN_DIR}/sellers_clean.csv",
}

conn = sqlite3.connect("olist.db")
for name, path in tables.items():
    df = pd.read_csv(path)
    df.to_sql(name, conn, if_exists="replace", index=False)
    print(f"{name}: {df.shape[0]:,} rows loaded")
conn.close()
print("\nolist.db built. Run queries from ecommerce_analysis.sql against it.")
