# Data Dictionary — Olist E-Commerce Dataset

Source: Olist Brazilian E-Commerce Public Dataset. 9 CSV files, relational structure keyed on `order_id`, `customer_id`, `product_id`, and `seller_id`. Time range: **Sep 2016 – Aug 2018**.

## Table Overview

| Table | Rows (raw) | Grain | Primary Key |
|---|---|---|---|
| orders | 99,441 | one row per order | order_id |
| customers | 99,441 | one row per order-customer link | customer_id |
| order_items | 112,650 | one row per item within an order | order_id + order_item_id |
| payments | 103,886 | one row per payment installment/method used | order_id + payment_sequential |
| reviews | 104,719 (98,410 after dedup) | one row per review | review_id |
| products | 32,951 | one row per product | product_id |
| sellers | 3,095 | one row per seller | seller_id |
| geolocation | 1,000,163 (19,015 after cleaning) | multiple GPS pings per zip prefix | geolocation_zip_code_prefix (post-cleaning) |
| product_category_name_translation | 71 | category name lookup | product_category_name |

## Key Design Note: `customer_id` vs `customer_unique_id`
Olist assigns a **new `customer_id` for every order**, even for a returning shopper. The true unique-person identifier is `customer_unique_id`. All customer-count and repeat-purchase metrics in this project use `customer_unique_id` — using `customer_id` instead would make every customer look like a one-time buyer.

## orders
| Column | Type | Notes |
|---|---|---|
| order_id | text (PK) | |
| customer_id | text (FK → customers) | |
| order_status | categorical | delivered, shipped, canceled, unavailable, invoiced, processing, created, approved |
| order_purchase_timestamp | datetime | |
| order_approved_at | datetime | payment approval time |
| order_delivered_carrier_date | datetime | handed to logistics partner |
| order_delivered_customer_date | datetime | null for non-delivered orders |
| order_estimated_delivery_date | datetime | promised delivery date shown to customer |
| *delivery_days* (derived) | int | delivered_customer_date − purchase_timestamp |
| *delivery_vs_estimate_days* (derived) | int | positive = delivered early |

## order_items
| Column | Type | Notes |
|---|---|---|
| order_id | text (FK) | |
| order_item_id | int | sequence within the order |
| product_id | text (FK → products) | |
| seller_id | text (FK → sellers) | |
| shipping_limit_date | datetime | seller's shipping deadline |
| price | float | item price — **product revenue**, not profit |
| freight_value | float | shipping cost charged to customer |
| *item_total_value* (derived) | float | price + freight_value |

## payments
| Column | Type | Notes |
|---|---|---|
| order_id | text (FK) | one order can have multiple payment rows (split payments) |
| payment_sequential | int | |
| payment_type | categorical | credit_card, boleto, voucher, debit_card, not_defined |
| payment_installments | int | number of installments (common in Brazilian credit) |
| payment_value | float | |

## reviews
| Column | Type | Notes |
|---|---|---|
| review_id | text (PK) | |
| order_id | text (FK) | |
| review_score | int (1–5) | |
| review_comment_title / message | text | ~59% of reviews have no written comment; score is still valid |
| review_creation_date | datetime | |
| review_answer_timestamp | datetime | |

## products
| Column | Type | Notes |
|---|---|---|
| product_id | text (PK) | |
| product_category_name | text (Portuguese) | joined to English via translation table |
| product_name_lenght / description_lenght | int | character counts (source spelling retained) |
| product_photos_qty | int | |
| product_weight_g, length_cm, height_cm, width_cm | float | logistics attributes |

## sellers
| Column | Type | Notes |
|---|---|---|
| seller_id | text (PK) | |
| seller_zip_code_prefix | int | |
| seller_city / seller_state | text | |

## geolocation (post-cleaning)
| Column | Type | Notes |
|---|---|---|
| geolocation_zip_code_prefix | int (PK after cleaning) | raw file has many GPS pings per prefix; collapsed to one row (mean lat/lng) |
| geolocation_lat / lng | float | |
| geolocation_city / state | text | |

## What this dataset does **not** contain
- **Cost of goods / margin / profit** — not available. `price` is product revenue, not profit. This project reports revenue, order value, and freight — never "profit."
- **Marketing spend or channel/attribution data**
- **Customer demographics** (age, gender, income)
- **Product-level inventory or stock data**
- **Return/refund reason codes** (only order_status flags cancellations)
