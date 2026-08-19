# Business Questions Answered

Each question below is answered with a verified query (`sql/ecommerce_analysis.sql`) and/or chart (`dashboard/screenshots/` or `dashboard/index.html`). Figures are delivered orders only, Sep 2016–Aug 2018.

## Sales
| Question | Answer | Source |
|---|---|---|
| Total revenue? | $15,419,773.75 (price + freight) | SQL Q1 |
| Total order volume? | 96,478 delivered orders | SQL Q1 |
| Average order value? | $159.83 | SQL Q1 |
| Revenue trend over time? | Grew steadily through Nov 2017 peak ($1.15M), plateaued at ~$1.0-1.13M/mo through mid-2018 | SQL Q2, `monthly_revenue_trend.png` |
| Best-performing months? | November 2017 (holiday peak) | SQL Q2 |
| Top revenue categories? | health_beauty, watches_gifts, bed_bath_table | SQL Q3, `top_categories_revenue.png` |

## Customers
| Question | Answer | Source |
|---|---|---|
| Unique customers? | 93,358 (`customer_unique_id`) | SQL Q1 |
| Repeat customer %? | 3.0% (2,801 of 93,358) | SQL Q9 |
| Top customer locations? | SP, RJ, MG (by revenue) | SQL Q5 |
| High-value customers? | Ranked by total spend | SQL Q10 |

## Products
| Question | Answer | Source |
|---|---|---|
| Top-selling categories? | health_beauty (8,647 orders), bed_bath_table (9,272 orders) | SQL Q3 |
| High volume, lower AOV categories? | food, and other small-ticket categories | SQL Q4 |
| Worst-reviewed categories? | See ranked list, min. 100 reviews | SQL Q12 |
| Top individual products? | Ranked by product-level revenue | SQL Q14 |

## Geography
| Question | Answer | Source |
|---|---|---|
| Top states by orders/revenue? | SP (37% of revenue), then RJ, MG | SQL Q5, `top_states_revenue.png` |
| Geographic concentration? | Top 3 states = ~62% of revenue | SQL Q5 |
| Freight cost by region? | Higher freight % of order value outside SP/RJ | SQL Q15 |

## Delivery
| Question | Answer | Source |
|---|---|---|
| Average delivery time? | 12.0 days | SQL Q6 |
| Delivery vs. estimate? | Delivered 10.9 days early on average | SQL Q6 |
| Delivery vs. review score relationship? | 4.41★ (0-7 days) down to 3.01★ (22+ days) | SQL Q7, `delivery_vs_review_boxplot.png` |

## Reviews
| Question | Answer | Source |
|---|---|---|
| Average review score? | 4.16 / 5 | Dashboard KPI |
| Categories with worse reviews? | See ranked list | SQL Q12 |
| Delivery/review relationship? | Strong negative correlation (see Delivery section) | SQL Q7 |

## Payments
| Question | Answer | Source |
|---|---|---|
| Most popular payment method? | Credit card (73.9% of payments) | SQL Q8 |
| Average installments? | 3.51 for credit card | SQL Q8 |
| Average payment value? | See Q1 (AOV: $159.83) | SQL Q1 |

## Customer Retention
| Question | Answer | Source |
|---|---|---|
| Repeat customers? | 2,801 (3.0%) | SQL Q9 |
| Purchase frequency? | Overwhelmingly single-purchase | SQL Q9 |
| High-value customers? | Top 20 by total spend | SQL Q10 |
