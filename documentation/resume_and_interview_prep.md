# Resume Bullets & Interview Preparation

## Resume Bullet Points

- Built an end-to-end e-commerce analytics pipeline on a 100K-order, 9-table relational dataset (Python/Pandas), profiling data quality and engineering a documented cleaning process that resolved duplicate records, inconsistent categories, and referential-integrity gaps between raw and cleaned data layers.
- Wrote 15+ SQL queries (CTEs, window functions, joins across 7 tables) against a SQLite database to answer revenue, retention, and delivery-performance questions, including a repeat-customer analysis that identified a 3% retention rate as the primary constraint on growth.
- Designed a star-schema data model and DAX measure library (Power BI spec) and built an interactive analytics dashboard surfacing KPIs, category/geographic performance, and a delivery-speed-vs-review-score relationship as a key business insight.

*(Numbers above are the real figures from this project — update them if you extend the analysis further.)*

## Interview Q&A

**Why did you choose this dataset?**
It's a real, messy, multi-table relational dataset (Olist's Brazilian e-commerce data) rather than a single flat CSV — it forced me to do actual data modeling, joins, and data-quality work, which is closer to what a Data Analyst role actually looks like day to day.

**What was the business problem?**
Simulating a stakeholder ask: "give leadership visibility into sales performance, what's driving/hurting customer satisfaction, and where the growth opportunities are" — using only the data actually available (no invented profit or marketing data).

**How did you clean the data, and how did you handle missing values?**
I profiled every table first (row counts, dtypes, nulls, duplicates) before touching anything. Missing values were handled contextually rather than blanket-deleted: e.g., missing `delivered_customer_date` is expected for canceled/in-transit orders, so I kept those rows but excluded them from delivery-time metrics; missing product categories were labeled "unknown" rather than dropped, since dropping would have silently removed real revenue from category-level totals.

**What relationships exist between tables?**
`orders` is the hub: it connects to `customers` (many orders can share a `customer_unique_id`), `order_items` (one-to-many, the actual line items and revenue), which connects to `products` and `sellers`; `payments` and `reviews` both relate back to `orders` directly rather than to `order_items`, to avoid fan-out double-counting revenue.

**Why did you use SQL vs. Python for the analysis?**
Python/Pandas for profiling, cleaning, and feature engineering (delivery_days, year-month buckets) — that's where iterative data manipulation belongs. SQL for the actual business-question queries, because it's the tool a stakeholder or another analyst could pick up, audit, and rerun directly against the database.

**Why did you use Power BI (or: explain your data model)?**
Power BI's model is a star schema with `order_items` as the fact table and `orders`, `customers`, `products`, `sellers` as dimensions, plus `payments` and `reviews` joined one level up through `orders` (not directly to `order_items`) specifically to avoid multiplying revenue when an order has multiple payments or reviews.

**What were your biggest challenges?**
The customer_id vs. customer_unique_id distinction — Olist issues a new customer_id per order, so a naive "count distinct customer_id" analysis would make every customer look like a one-time buyer. Catching that before running retention numbers was the difference between a wrong headline metric and a right one.

**What were your key findings, and what would you recommend?**
Repeat purchase rate is only 3%, which is the single biggest lever on long-term revenue; and delivery speed has a strong, measurable relationship with review score (4.41★ vs 3.01★ across delivery-time buckets), so operational investment in the slowest-delivery tail would likely pay off in satisfaction, not just logistics cost.

**What would you improve or add in the future?**
Cohort-based retention analysis (rather than a single overall repeat rate), a proper geographic map visual using the geolocation table, and — if the data existed — a true profitability view once cost data was available.
