# E-Commerce Sales & Customer Analytics — Olist Brazilian Marketplace

An end-to-end Data Analyst portfolio project: raw multi-table e-commerce data taken through profiling, cleaning, SQL analysis, and an interactive analytics dashboard.

**[View the live dashboard →](dashboard/index.html)**

---

## Project Overview

Olist is a Brazilian e-commerce marketplace that connects small sellers to major online storefronts. This project analyzes ~100K real orders (Sep 2016–Aug 2018) across 9 relational tables to answer sales, customer, product, geographic, delivery, and payment questions a real business stakeholder would ask.

## Business Problem

Simulates a request from e-commerce leadership: *"Give us visibility into what's driving revenue, what's hurting customer satisfaction, and where the growth opportunities are — using only the data we actually have."* No cost or profit data exists in the source, so this project is explicit about that limitation rather than fabricating margin figures.

## Objectives
- Profile and clean a real, messy, multi-table relational dataset
- Answer defined business questions with verifiable SQL and Python analysis
- Design a proper relational/star-schema data model
- Build an interactive dashboard suitable for a business stakeholder
- Document findings as actionable business recommendations

## Dataset
[Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) — 9 CSVs: orders, order items, payments, reviews, customers, products, sellers, geolocation, and a category-name translation table. See [`documentation/data_dictionary.md`](documentation/data_dictionary.md) for full schema.

## Tools & Technologies
- **Python** (Pandas, NumPy, Matplotlib, Seaborn) — cleaning & EDA
- **SQL** (SQLite) — business analysis, CTEs, window functions
- **Power BI** — data model & DAX specification (see documentation; `.pbix` build spec provided since Power BI Desktop isn't available in this environment)
- **HTML/JS (Chart.js)** — interactive dashboard, built as a working substitute for the `.pbix`

## Data Architecture
```
orders (hub) ──< order_items >── products ── product_category_name_translation
   │                  │
   │                  └──< sellers
   ├──< payments        (payments/reviews join to orders directly,
   └──< reviews          not order_items, to avoid revenue double-counting)
   │
customers (customer_unique_id = true unique person; customer_id is per-order)
```
Full model + relationship cardinality: [`documentation/powerbi_model_and_dax.md`](documentation/powerbi_model_and_dax.md)

## Data Cleaning
Documented, reusable pipeline in [`python/data_cleaning.py`](python/data_cleaning.py). Highlights:
- Parsed all date fields; derived `delivery_days` and `delivery_vs_estimate_days`
- Removed 814 duplicate reviews, 0 duplicate orders
- Removed non-positive item prices (data validation)
- Collapsed 1,000,163 geolocation pings down to 19,015 rows (one per zip prefix)
- Joined product categories to English names, labeling untranslated ones `unknown` rather than dropping them
- **Never overwrites raw data** — raw stays in `data/raw/`, output goes to `data/cleaned/`

Full cleaning log: [`data/cleaning_log.txt`](data/cleaning_log.txt)

## Exploratory Data Analysis
[`python/eda.py`](python/eda.py) generates 5 charts, each answering a specific business question (not decorative): monthly revenue trend, top categories by revenue, order value distribution, delivery time vs. review score, and top states by revenue. Output in `dashboard/screenshots/`.

## SQL Analysis
[`sql/ecommerce_analysis.sql`](sql/ecommerce_analysis.sql) — 15 queries, each with a stated business question and interpretation, covering joins, CTEs, `RANK()`/`ROW_NUMBER()`/`LAG()` window functions, `HAVING`, and aggregate analysis. All queries are verified to run against `sql/olist.db` (built from the cleaned CSVs).

## Interactive Dashboard
[`dashboard/index.html`](dashboard/index.html) — open directly in any browser, no server needed. Covers:
- KPI strip: Total Revenue, Orders, AOV, Unique Customers, Avg Review Score
- Monthly revenue & order trend
- Order status funnel
- Revenue by category and by state
- Delivery-speed vs. review-score relationship (the project's key insight)
- Payment method mix and review score distribution
- Customer retention rate

## Key Insights
Full writeup with business impact and recommendations: [`documentation/insights.md`](documentation/insights.md). Headlines:
1. Only 3.0% of customers place a second order — retention is the biggest growth lever
2. Review scores drop from 4.41★ to 3.01★ as delivery time increases past 3 weeks
3. São Paulo alone generates 37% of revenue — strong geographic concentration
4. Revenue growth plateaued after the Nov 2017 holiday peak
5. Credit card + installment payments (avg. 3.51 installments) dominate

## Business Recommendations
See [`documentation/insights.md`](documentation/insights.md) — each insight includes a specific, data-grounded recommendation (e.g., retention program design, logistics investment prioritization).

## Project Structure
```
├── README.md
├── data/
│   ├── raw/                  # original CSVs, untouched
│   ├── cleaned/               # cleaned output
│   └── cleaning_log.txt
├── python/
│   ├── data_cleaning.py
│   └── eda.py
├── sql/
│   ├── ecommerce_analysis.sql
│   └── olist.db               # SQLite DB built from cleaned data
├── dashboard/
│   ├── index.html              # interactive dashboard
│   └── screenshots/            # EDA chart output
└── documentation/
    ├── data_dictionary.md
    ├── business_questions.md
    ├── insights.md
    ├── powerbi_model_and_dax.md
    └── resume_and_interview_prep.md
```

## How to Reproduce
```bash
cd python
python data_cleaning.py     # writes data/cleaned/*.csv + data/cleaning_log.txt
python eda.py                # writes dashboard/screenshots/*.png
```
Then open `dashboard/index.html` in a browser. To rebuild the SQL database from cleaned CSVs, load each `data/cleaned/*.csv` into SQLite table names matching `sql/ecommerce_analysis.sql`.

## Skills Demonstrated
Data profiling & quality assessment · Python/Pandas data cleaning pipelines · relational data modeling (star schema) · SQL (joins, CTEs, window functions) · exploratory data analysis & visualization · dashboard design · business insight generation and stakeholder-ready documentation.
