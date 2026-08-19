-- ============================================================================
-- OLIST E-COMMERCE ANALYTICS — SQL BUSINESS ANALYSIS
-- Database: SQLite (olist.db), built from data/cleaned/*.csv
-- Tables: orders, customers, order_items, payments, reviews, products, sellers
-- Convention: "delivered" order_status is used as the revenue-recognition
-- filter throughout, matching standard e-commerce practice (canceled /
-- unavailable orders never generated revenue).
-- ============================================================================


-- ----------------------------------------------------------------------------
-- Q1. What is total revenue, order volume, and average order value?
-- ----------------------------------------------------------------------------
-- Revenue = item price + freight (freight is charged to the customer, so it
-- is real cash collected, but note it is NOT profit — Olist does not
-- publish cost-of-goods, so profit cannot be calculated from this dataset).
SELECT
    COUNT(DISTINCT o.order_id)                          AS total_orders,
    ROUND(SUM(oi.price + oi.freight_value), 2)           AS total_revenue,
    ROUND(SUM(oi.price), 2)                               AS total_product_revenue,
    ROUND(SUM(oi.freight_value), 2)                        AS total_freight_revenue,
    ROUND(SUM(oi.price + oi.freight_value)
          / COUNT(DISTINCT o.order_id), 2)                AS avg_order_value
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered';
-- RESULT: 96,478 delivered orders | $15,419,773.75 total revenue | AOV ~$159.83


-- ----------------------------------------------------------------------------
-- Q2. How does revenue trend month over month? Which months perform best?
-- ----------------------------------------------------------------------------
SELECT
    order_year_month,
    COUNT(DISTINCT o.order_id)                    AS orders,
    ROUND(SUM(oi.price + oi.freight_value), 2)     AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY order_year_month
ORDER BY order_year_month;
-- INSIGHT: Clear growth trend from late 2016 through Nov 2017 (holiday
-- peak: $1.15M), then revenue plateaus around $1.0-1.1M/month through mid-2018.


-- ----------------------------------------------------------------------------
-- Q3. Which product categories generate the most revenue? (CTE + RANK)
-- ----------------------------------------------------------------------------
WITH category_revenue AS (
    SELECT
        p.product_category_name_english AS category,
        SUM(oi.price + oi.freight_value) AS revenue,
        COUNT(DISTINCT oi.order_id)      AS orders
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN orders o   ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY category
)
SELECT
    category,
    ROUND(revenue, 2) AS revenue,
    orders,
    RANK() OVER (ORDER BY revenue DESC) AS revenue_rank
FROM category_revenue
ORDER BY revenue DESC
LIMIT 10;
-- TOP 3: health_beauty ($1.41M), watches_gifts ($1.26M), bed_bath_table ($1.23M)


-- ----------------------------------------------------------------------------
-- Q4. Which categories have high order volume but lower average order value?
-- (identifies "cheap, high-frequency" vs "expensive, low-frequency" segments)
-- ----------------------------------------------------------------------------
SELECT
    p.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id)      AS orders,
    ROUND(AVG(oi.price + oi.freight_value), 2) AS avg_order_value,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o   ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY category
HAVING orders >= 200
ORDER BY avg_order_value ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Q5. Which states generate the most orders and revenue? Geographic concentration?
-- ----------------------------------------------------------------------------
SELECT
    c.customer_state AS state,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue,
    ROUND(100.0 * SUM(oi.price + oi.freight_value)
        / SUM(SUM(oi.price + oi.freight_value)) OVER (), 2) AS pct_of_total_revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN customers c    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY state
ORDER BY revenue DESC
LIMIT 10;
-- INSIGHT: São Paulo (SP) alone = 37% of total revenue -> strong geographic
-- concentration risk; top 3 states (SP, RJ, MG) = ~62% of revenue.


-- ----------------------------------------------------------------------------
-- Q6. What is average delivery time, and how does it vary?
-- ----------------------------------------------------------------------------
SELECT
    ROUND(AVG(delivery_days), 1)                 AS avg_delivery_days,
    ROUND(AVG(delivery_vs_estimate_days), 1)      AS avg_days_early_vs_estimate,
    MIN(delivery_days)                            AS fastest_delivery,
    MAX(delivery_days)                            AS slowest_delivery
FROM orders
WHERE order_status = 'delivered' AND delivery_days IS NOT NULL;


-- ----------------------------------------------------------------------------
-- Q7. Is there a relationship between delivery speed and review score?
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN o.delivery_days <= 7  THEN '0-7 days'
        WHEN o.delivery_days <= 14 THEN '8-14 days'
        WHEN o.delivery_days <= 21 THEN '15-21 days'
        ELSE '22+ days'
    END AS delivery_bucket,
    COUNT(*)                            AS n_orders,
    ROUND(AVG(r.review_score), 2)       AS avg_review_score
FROM orders o
JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered' AND o.delivery_days IS NOT NULL
GROUP BY delivery_bucket
ORDER BY MIN(o.delivery_days);
-- INSIGHT: Strong negative relationship — avg review drops from 4.41 (0-7 days)
-- to 3.01 (22+ days). Delivery speed is a major driver of satisfaction.


-- ----------------------------------------------------------------------------
-- Q8. Which payment methods are most popular, and what's the average
-- installment count per method?
-- ----------------------------------------------------------------------------
SELECT
    payment_type,
    COUNT(*)                            AS n_payments,
    ROUND(SUM(payment_value), 2)        AS total_value,
    ROUND(AVG(payment_installments), 2) AS avg_installments,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_payments
FROM payments
GROUP BY payment_type
ORDER BY n_payments DESC;
-- INSIGHT: Credit card dominates at 73.9% of payments, avg 3.51 installments
-- (buy-now-pay-later behavior is common in the Brazilian market).


-- ----------------------------------------------------------------------------
-- Q9. Repeat customer analysis — what % of customers order more than once?
-- ----------------------------------------------------------------------------
WITH customer_order_counts AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS n_orders
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    COUNT(*)                                                     AS total_unique_customers,
    SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END)                AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END)
        / COUNT(*), 2)                                            AS repeat_customer_pct
FROM customer_order_counts;
-- INSIGHT: Only 3.0% of customers place a second order (2,801 of 93,358).
-- This is the single biggest opportunity area — retention/CRM investment.


-- ----------------------------------------------------------------------------
-- Q10. Rank customers by total spend (window function: ROW_NUMBER)
-- ----------------------------------------------------------------------------
SELECT
    c.customer_unique_id,
    c.customer_state,
    COUNT(DISTINCT o.order_id)                    AS n_orders,
    ROUND(SUM(oi.price + oi.freight_value), 2)    AS total_spend,
    ROW_NUMBER() OVER (ORDER BY SUM(oi.price + oi.freight_value) DESC) AS spend_rank
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN customers c    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id, c.customer_state
ORDER BY total_spend DESC
LIMIT 20;


-- ----------------------------------------------------------------------------
-- Q11. Month-over-month revenue growth (window function: LAG)
-- ----------------------------------------------------------------------------
WITH monthly AS (
    SELECT
        order_year_month,
        SUM(oi.price + oi.freight_value) AS revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY order_year_month
)
SELECT
    order_year_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(revenue - LAG(revenue) OVER (ORDER BY order_year_month), 2) AS mom_change,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY order_year_month))
        / LAG(revenue) OVER (ORDER BY order_year_month), 1) AS mom_growth_pct
FROM monthly
ORDER BY order_year_month;


-- ----------------------------------------------------------------------------
-- Q12. Average review score by product category, worst performers (HAVING)
-- ----------------------------------------------------------------------------
SELECT
    p.product_category_name_english AS category,
    COUNT(*)                        AS n_reviews,
    ROUND(AVG(r.review_score), 2)   AS avg_review_score
FROM reviews r
JOIN orders o        ON r.order_id = o.order_id
JOIN order_items oi  ON o.order_id = oi.order_id
JOIN products p      ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY category
HAVING n_reviews >= 100
ORDER BY avg_review_score ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Q13. Order status funnel — where are orders lost? (CASE WHEN)
-- ----------------------------------------------------------------------------
SELECT
    order_status,
    COUNT(*) AS n_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_all_orders
FROM orders
GROUP BY order_status
ORDER BY n_orders DESC;


-- ----------------------------------------------------------------------------
-- Q14. Top 10 individual products by revenue (product-level ranking)
-- ----------------------------------------------------------------------------
SELECT
    oi.product_id,
    p.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id)     AS times_ordered,
    ROUND(SUM(oi.price), 2)         AS product_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o   ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY oi.product_id, category
ORDER BY product_revenue DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Q15. Average freight cost as % of order value, by state (logistics cost analysis)
-- ----------------------------------------------------------------------------
SELECT
    c.customer_state AS state,
    ROUND(AVG(oi.freight_value), 2)             AS avg_freight,
    ROUND(AVG(oi.price), 2)                     AS avg_price,
    ROUND(100.0 * AVG(oi.freight_value)
        / AVG(oi.price + oi.freight_value), 1)   AS freight_pct_of_order
FROM order_items oi
JOIN orders o     ON oi.order_id = o.order_id
JOIN customers c  ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY state
ORDER BY freight_pct_of_order DESC
LIMIT 10;
-- INSIGHT: Remote/northern states carry disproportionately higher freight
-- costs as a share of order value than SP/RJ — logistics network is
-- centralized in the Southeast.
