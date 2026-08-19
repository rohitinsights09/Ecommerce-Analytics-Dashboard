"""
Olist E-Commerce Dataset — Data Cleaning Pipeline
===================================================
Reads raw CSVs from data/raw/, applies documented cleaning rules,
and writes cleaned CSVs to data/cleaned/. Raw data is never modified.

Run: python data_cleaning.py
"""

import pandas as pd
import numpy as np
import os

RAW_DIR = "../data/raw"
CLEAN_DIR = "../data/cleaned"
os.makedirs(CLEAN_DIR, exist_ok=True)

log = []


def report(name, msg):
    log.append(f"[{name}] {msg}")
    print(f"[{name}] {msg}")


# ---------------------------------------------------------------------
# 1. LOAD RAW TABLES
# ---------------------------------------------------------------------
customers = pd.read_csv(f"{RAW_DIR}/olist_customers_dataset.csv")
orders = pd.read_csv(f"{RAW_DIR}/olist_orders_dataset.csv")
order_items = pd.read_csv(f"{RAW_DIR}/olist_order_items_dataset.csv")
payments = pd.read_csv(f"{RAW_DIR}/olist_order_payments_dataset.csv")
reviews = pd.read_csv(f"{RAW_DIR}/olist_order_reviews_dataset.csv")
products = pd.read_csv(f"{RAW_DIR}/olist_products_dataset.csv")
sellers = pd.read_csv(f"{RAW_DIR}/olist_sellers_dataset.csv")
category_translation = pd.read_csv(f"{RAW_DIR}/product_category_name_translation.csv")
geolocation = pd.read_csv(f"{RAW_DIR}/olist_geolocation_dataset.csv")

# ---------------------------------------------------------------------
# 2. ORDERS — date parsing, status validation, derived delivery metrics
# ---------------------------------------------------------------------
date_cols = [
    "order_purchase_timestamp", "order_approved_at",
    "order_delivered_carrier_date", "order_delivered_customer_date",
    "order_estimated_delivery_date",
]
for c in date_cols:
    orders[c] = pd.to_datetime(orders[c], errors="coerce")

before = len(orders)
dupes = orders.duplicated(subset="order_id").sum()
report("orders", f"{before} rows, {dupes} duplicate order_id rows found")
orders = orders.drop_duplicates(subset="order_id")

report("orders", f"order_status values: {orders['order_status'].value_counts().to_dict()}")

missing_delivered = orders["order_delivered_customer_date"].isna().sum()
report("orders", f"{missing_delivered} orders have no delivered date "
                  f"(expected — these are canceled/unavailable/still in transit)")

# Derived: delivery time in days (only valid where both dates exist and order was delivered)
orders["delivery_days"] = (
    orders["order_delivered_customer_date"] - orders["order_purchase_timestamp"]
).dt.days

orders["delivery_vs_estimate_days"] = (
    orders["order_estimated_delivery_date"] - orders["order_delivered_customer_date"]
).dt.days  # positive = delivered early

# Flag: only "delivered" status orders should have complete delivery data
inconsistent = orders[(orders["order_status"] == "delivered") &
                       (orders["order_delivered_customer_date"].isna())]
report("orders", f"{len(inconsistent)} rows marked 'delivered' but missing delivered date "
                  f"(kept, flagged as data quality issue — see documentation)")

orders["order_year"] = orders["order_purchase_timestamp"].dt.year
orders["order_month"] = orders["order_purchase_timestamp"].dt.month
orders["order_year_month"] = orders["order_purchase_timestamp"].dt.to_period("M").astype(str)

orders.to_csv(f"{CLEAN_DIR}/orders_clean.csv", index=False)

# ---------------------------------------------------------------------
# 3. CUSTOMERS — standardize text, dedupe
# ---------------------------------------------------------------------
before = len(customers)
customers = customers.drop_duplicates(subset="customer_id")
customers["customer_city"] = customers["customer_city"].str.strip().str.title()
customers["customer_state"] = customers["customer_state"].str.strip().str.upper()
report("customers", f"{before} rows -> {len(customers)} after dedup on customer_id")
report("customers", f"unique customer_unique_id: {customers['customer_unique_id'].nunique()} "
                     f"(this is the true unique-person count; customer_id is per-order)")
customers.to_csv(f"{CLEAN_DIR}/customers_clean.csv", index=False)

# ---------------------------------------------------------------------
# 4. ORDER ITEMS — validate price/freight, remove impossible values
# ---------------------------------------------------------------------
before = len(order_items)
order_items["shipping_limit_date"] = pd.to_datetime(order_items["shipping_limit_date"], errors="coerce")
invalid_price = (order_items["price"] <= 0).sum()
invalid_freight = (order_items["freight_value"] < 0).sum()
report("order_items", f"{invalid_price} rows with price <= 0, {invalid_freight} with negative freight")
order_items = order_items[order_items["price"] > 0]
report("order_items", f"{before} rows -> {len(order_items)} after removing non-positive prices")
order_items["item_total_value"] = order_items["price"] + order_items["freight_value"]
order_items.to_csv(f"{CLEAN_DIR}/order_items_clean.csv", index=False)

# ---------------------------------------------------------------------
# 5. PAYMENTS
# ---------------------------------------------------------------------
before = len(payments)
invalid_pay = (payments["payment_value"] < 0).sum()
report("payments", f"{invalid_pay} rows with negative payment_value")
payments = payments[payments["payment_value"] >= 0]
report("payments", f"payment_type values: {payments['payment_type'].value_counts().to_dict()}")
payments.to_csv(f"{CLEAN_DIR}/payments_clean.csv", index=False)

# ---------------------------------------------------------------------
# 6. REVIEWS — score validation, date parsing
# ---------------------------------------------------------------------
reviews["review_creation_date"] = pd.to_datetime(reviews["review_creation_date"], errors="coerce")
reviews["review_answer_timestamp"] = pd.to_datetime(reviews["review_answer_timestamp"], errors="coerce")
before = len(reviews)
reviews = reviews.drop_duplicates(subset="review_id")
out_of_range = (~reviews["review_score"].between(1, 5)).sum()
report("reviews", f"{before - len(reviews)} duplicate review_ids removed; "
                   f"{out_of_range} review_score values out of 1-5 range")
missing_text = reviews["review_comment_message"].isna().sum()
report("reviews", f"{missing_text}/{len(reviews)} reviews have no written comment (kept — score still valid)")
reviews.to_csv(f"{CLEAN_DIR}/reviews_clean.csv", index=False)

# ---------------------------------------------------------------------
# 7. PRODUCTS — join English category names, handle missing categories
# ---------------------------------------------------------------------
products = products.merge(category_translation, on="product_category_name", how="left")
missing_cat = products["product_category_name"].isna().sum()
missing_cat_en = products["product_category_name_english"].isna().sum()
report("products", f"{missing_cat} products missing category_name; "
                    f"{missing_cat_en} missing English translation after join "
                    f"(untranslated categories kept as 'unknown')")
products["product_category_name_english"] = products["product_category_name_english"].fillna("unknown")
products["product_category_name"] = products["product_category_name"].fillna("unknown")
products.to_csv(f"{CLEAN_DIR}/products_clean.csv", index=False)

# ---------------------------------------------------------------------
# 8. SELLERS
# ---------------------------------------------------------------------
sellers["seller_city"] = sellers["seller_city"].str.strip().str.title()
sellers["seller_state"] = sellers["seller_state"].str.strip().str.upper()
sellers = sellers.drop_duplicates(subset="seller_id")
sellers.to_csv(f"{CLEAN_DIR}/sellers_clean.csv", index=False)

# ---------------------------------------------------------------------
# 9. GEOLOCATION — dedupe to one row per zip (avg lat/lng)
# ---------------------------------------------------------------------
before = len(geolocation)
geo_clean = geolocation.groupby("geolocation_zip_code_prefix").agg(
    geolocation_lat=("geolocation_lat", "mean"),
    geolocation_lng=("geolocation_lng", "mean"),
    geolocation_city=("geolocation_city", "first"),
    geolocation_state=("geolocation_state", "first"),
).reset_index()
report("geolocation", f"{before} raw rows (many per zip due to individual pings) -> "
                       f"{len(geo_clean)} rows after collapsing to one row per zip prefix (averaged lat/lng)")
geo_clean.to_csv(f"{CLEAN_DIR}/geolocation_clean.csv", index=False)

# ---------------------------------------------------------------------
# 10. WRITE CLEANING LOG
# ---------------------------------------------------------------------
with open(f"{CLEAN_DIR}/../cleaning_log.txt", "w") as f:
    f.write("\n".join(log))

print("\nCleaning complete. Cleaned files written to data/cleaned/")
