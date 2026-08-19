"""
Olist E-Commerce — Exploratory Data Analysis
==============================================
Loads cleaned data, engineers KPIs, and produces the core business-question
charts as PNGs in ../dashboard/screenshots/. Every chart answers a specific
question from documentation/business_questions.md — none are decorative.

Run: python eda.py
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set_style("whitegrid")
CLEAN_DIR = "../data/cleaned"
OUT_DIR = "../dashboard/screenshots"
os.makedirs(OUT_DIR, exist_ok=True)

orders = pd.read_csv(f"{CLEAN_DIR}/orders_clean.csv", parse_dates=[
    "order_purchase_timestamp", "order_delivered_customer_date"])
order_items = pd.read_csv(f"{CLEAN_DIR}/order_items_clean.csv")
products = pd.read_csv(f"{CLEAN_DIR}/products_clean.csv")
customers = pd.read_csv(f"{CLEAN_DIR}/customers_clean.csv")
reviews = pd.read_csv(f"{CLEAN_DIR}/reviews_clean.csv")

delivered = orders[orders["order_status"] == "delivered"]

# ---------------------------------------------------------------------
# Q: How does revenue trend month over month? (line chart)
# ---------------------------------------------------------------------
items_orders = order_items.merge(delivered[["order_id", "order_year_month"]], on="order_id")
monthly_rev = (items_orders.assign(total=items_orders["price"] + items_orders["freight_value"])
               .groupby("order_year_month")["total"].sum().sort_index())
monthly_rev = monthly_rev[(monthly_rev.index != "2016-09") & (monthly_rev.index != "2016-12")]  # single-order months

plt.figure(figsize=(11, 4.5))
monthly_rev.plot(kind="line", marker="o", color="#F5B942")
plt.title("Monthly Revenue — Delivered Orders (Oct 2016 – Aug 2018)")
plt.ylabel("Revenue (R$)")
plt.xlabel("")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/monthly_revenue_trend.png", dpi=140)
plt.close()

# ---------------------------------------------------------------------
# Q: Which categories generate the most revenue? (horizontal bar)
# ---------------------------------------------------------------------
cat_items = order_items.merge(products[["product_id", "product_category_name_english"]], on="product_id")
cat_items = cat_items.merge(delivered[["order_id"]], on="order_id")
cat_items["total"] = cat_items["price"] + cat_items["freight_value"]
top_cats = cat_items.groupby("product_category_name_english")["total"].sum().nlargest(10).sort_values()

plt.figure(figsize=(9, 5.5))
top_cats.plot(kind="barh", color="#3DDBC4")
plt.title("Top 10 Product Categories by Revenue")
plt.xlabel("Revenue (R$)")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/top_categories_revenue.png", dpi=140)
plt.close()

# ---------------------------------------------------------------------
# Q: What is the distribution of order values? (histogram, for outlier context)
# ---------------------------------------------------------------------
order_totals = items_orders.assign(total=items_orders["price"] + items_orders["freight_value"]) \
    .groupby("order_id")["total"].sum()

plt.figure(figsize=(9, 4.5))
sns.histplot(order_totals[order_totals < order_totals.quantile(0.99)], bins=50, color="#9B8CF2")
plt.title("Distribution of Order Value (99th percentile trimmed for readability)")
plt.xlabel("Order value (R$)")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/order_value_distribution.png", dpi=140)
plt.close()

# ---------------------------------------------------------------------
# Q: Is delivery time related to review score? (box plot)
# ---------------------------------------------------------------------
rv = delivered.merge(reviews[["order_id", "review_score"]], on="order_id")
rv = rv[rv["delivery_days"].notna() & rv["delivery_days"].between(0, 60)]

plt.figure(figsize=(8, 5))
sns.boxplot(data=rv, x="review_score", y="delivery_days", palette="YlOrRd_r")
plt.title("Delivery Time by Review Score")
plt.xlabel("Review score")
plt.ylabel("Delivery time (days)")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/delivery_vs_review_boxplot.png", dpi=140)
plt.close()

# ---------------------------------------------------------------------
# Q: Which states drive the most revenue, and how concentrated is it? (bar)
# ---------------------------------------------------------------------
state_items = order_items.merge(delivered[["order_id", "customer_id"]], on="order_id")
state_items = state_items.merge(customers[["customer_id", "customer_state"]], on="customer_id")
state_items["total"] = state_items["price"] + state_items["freight_value"]
top_states = state_items.groupby("customer_state")["total"].sum().nlargest(10).sort_values()

plt.figure(figsize=(9, 5.5))
top_states.plot(kind="barh", color="#F2665E")
plt.title("Top 10 States by Revenue")
plt.xlabel("Revenue (R$)")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/top_states_revenue.png", dpi=140)
plt.close()

print("EDA complete. 5 charts written to dashboard/screenshots/")
print(f"Total delivered revenue: R$ {order_totals.sum():,.2f}")
print(f"Total delivered orders: {order_totals.shape[0]:,}")
