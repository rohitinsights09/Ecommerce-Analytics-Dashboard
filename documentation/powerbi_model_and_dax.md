# Power BI Data Model & DAX Specification

Power BI Desktop isn't available in this environment to output a `.pbix` directly, so this document is the exact build spec: import the cleaned CSVs from `data/cleaned/`, wire up the model below, and paste in the DAX. Everything here is scoped to what the dataset actually supports — no profit/margin measures, since that data doesn't exist.

## 1. Star Schema

**Fact table:** `order_items_clean` (grain: one row per item per order)

**Dimension tables:**
- `orders_clean` (order-level attributes, status, dates)
- `customers_clean`
- `products_clean` (joined to `product_category_name_translation` — do this in Power Query, not in the model, to keep it a clean dimension)
- `sellers_clean`
- `payments_clean` (technically a bridge/fact — see note below)
- `reviews_clean`
- `Date` (new table, see §3)

## 2. Relationships

| From | To | Cardinality | Cross-filter |
|---|---|---|---|
| order_items_clean[order_id] | orders_clean[order_id] | Many → One | Single |
| order_items_clean[product_id] | products_clean[product_id] | Many → One | Single |
| order_items_clean[seller_id] | sellers_clean[seller_id] | Many → One | Single |
| orders_clean[customer_id] | customers_clean[customer_id] | Many → One | Single |
| orders_clean[order_id] | reviews_clean[order_id] | One → Many* | Single |
| orders_clean[order_id] | payments_clean[order_id] | One → Many* | Single |
| Date[Date] | orders_clean[order_purchase_timestamp] | One → Many | Single |

*Note: an order can have multiple payment rows (split payments) and technically multiple reviews (rare, edge case) — treat `payments_clean` and `reviews_clean` as satellite fact tables related through `orders_clean`, not merged into the item-grain fact. This avoids fan-out/double-counting of revenue.

**Avoid:** relating `payments_clean` or `reviews_clean` directly to `order_items_clean` — that would multiply item rows by payment/review rows and inflate revenue. Keep both one level up, joined through `orders_clean`.

## 3. Date Table (DAX)

```dax
Date =
ADDCOLUMNS(
    CALENDAR(DATE(2016,9,1), DATE(2018,8,31)),
    "Year", YEAR([Date]),
    "Month", FORMAT([Date], "MMM"),
    "MonthNum", MONTH([Date]),
    "YearMonth", FORMAT([Date], "YYYY-MM"),
    "Quarter", "Q" & FORMAT([Date], "Q")
)
```
Mark this table as a Date table (Model view → right-click → Mark as Date Table).

## 4. Core DAX Measures

```dax
Total Revenue =
SUMX(order_items_clean, order_items_clean[price] + order_items_clean[freight_value])

Total Product Revenue = SUM(order_items_clean[price])

Total Freight = SUM(order_items_clean[freight_value])

Total Orders = DISTINCTCOUNT(orders_clean[order_id])

Total Customers = DISTINCTCOUNT(customers_clean[customer_unique_id])

Average Order Value = DIVIDE([Total Revenue], [Total Orders])

Average Review Score = AVERAGE(reviews_clean[review_score])

Average Delivery Days = AVERAGE(orders_clean[delivery_days])

-- Revenue is only meaningful for delivered orders (no revenue recognized on canceled/unavailable)
Delivered Revenue =
CALCULATE([Total Revenue], orders_clean[order_status] = "delivered")

Revenue MoM % =
VAR CurrMonth = [Delivered Revenue]
VAR PrevMonth = CALCULATE([Delivered Revenue], DATEADD(Date[Date], -1, MONTH))
RETURN DIVIDE(CurrMonth - PrevMonth, PrevMonth)

Repeat Customers =
VAR CustomerOrderCounts =
    ADDCOLUMNS(
        VALUES(customers_clean[customer_unique_id]),
        "OrderCount", CALCULATE(DISTINCTCOUNT(orders_clean[order_id]))
    )
RETURN
    COUNTROWS(FILTER(CustomerOrderCounts, [OrderCount] > 1))

Repeat Customer % = DIVIDE([Repeat Customers], [Total Customers])

Revenue per Customer = DIVIDE([Delivered Revenue], [Total Customers])

Category Revenue Rank =
RANKX(ALL(products_clean[product_category_name_english]), [Delivered Revenue], , DESC)
```

Every measure above only uses fields that exist in the cleaned tables — nothing here assumes profit, cost, or margin data.

## 5. Report Pages (layout spec)

Since the pbix itself can't be generated here, use the interactive HTML dashboard at `dashboard/index.html` as the visual/content reference — it implements Page 1 (Executive Overview) content exactly. To extend into a multi-page Power BI report, reuse the same measures across pages:

- **Page 1 — Executive Overview:** KPI cards (Total Revenue, Orders, Customers, AOV, Avg Review) · Revenue trend (line/bar combo) · Top categories (bar) · Order status (donut)
- **Page 2 — Sales & Product Analysis:** Category revenue matrix · Top products table · Category revenue rank
- **Page 3 — Customer Analytics:** Repeat Customer % card · Revenue per Customer · Customer count trend · Top states by customer count
- **Page 4 — Delivery & Experience:** Avg Delivery Days · Delivery-bucket vs Avg Review (clustered bar) · Review score distribution
- **Page 5 — Geographic Analysis:** Revenue-by-state map or bar · Freight % of order value by state

Slicers to add on every page: `Date[Year]`, `Date[YearMonth]`, `orders_clean[order_status]`, `products_clean[product_category_name_english]`.
