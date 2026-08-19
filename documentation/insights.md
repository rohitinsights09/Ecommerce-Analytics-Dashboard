# Business Insights & Recommendations
All figures below are computed directly from the cleaned dataset (`sql/ecommerce_analysis.sql`), delivered orders only, Sep 2016–Aug 2018.

---

### 1. Retention is the biggest growth gap, not acquisition
**Finding:** Only **3.0%** of unique customers (2,801 of 93,358) placed a second order in the full two-year window.

**Business impact:** The business is almost entirely dependent on new-customer acquisition. At this repeat rate, customer lifetime value is close to a single order's value, which puts constant pressure on acquisition spend and caps profitability per customer.

**Recommendation:** Launch a post-purchase retention program (targeted email/SMS re-engagement, second-order discount, loyalty program). Even moving repeat rate from 3% to 6% would meaningfully change unit economics without spending more on acquisition.

---

### 2. Delivery speed is the strongest lever on customer satisfaction
**Finding:** Average review score falls steadily as delivery time increases — **4.41★** for orders delivered in 0–7 days down to **3.01★** for orders taking 22+ days (10,799 orders, ~11% of all delivered orders).

**Business impact:** Slow delivery isn't just an operations issue — it directly damages the review scores that drive marketplace trust and future conversion.

**Recommendation:** Prioritize logistics investment in the "long tail" of slow deliveries rather than shaving a day off the already-fast majority. Even flagging orders at risk of 15+ day delivery for proactive customer communication could blunt the review-score damage.

---

### 3. Revenue is heavily concentrated in the Southeast
**Finding:** São Paulo (SP) alone generates **37%** of total revenue; the top 3 states (SP, RJ, MG) account for roughly **62%** of revenue.

**Business impact:** This is both a strength (efficient, dense logistics network) and a risk (geographic concentration). It also explains why freight costs, as a percentage of order value, are structurally higher in northern/remote states — the seller and fulfillment network is centered in the Southeast.

**Recommendation:** Any expansion strategy should treat SP/RJ/MG as the mature core and evaluate underpenetrated states (e.g., northern/northeastern Brazil) as a distinct growth investment with its own freight-subsidy or seller-recruitment plan.

---

### 4. A small set of categories drives disproportionate revenue
**Finding:** The top 3 categories by revenue are Health & Beauty ($1.41M), Watches & Gifts ($1.26M), and Bed/Bath/Table ($1.23M) — together roughly a quarter of total revenue from just 3 of ~70+ categories.

**Business impact:** These categories are the platform's core demand drivers and deserve outsized merchandising, seller-recruitment, and promotional attention.

**Recommendation:** Double down on seller supply and inventory breadth in the top categories, while using lower-performing, high-volume categories (e.g., low-AOV categories like food) as traffic/frequency drivers rather than revenue drivers.

---

### 5. Revenue growth plateaued after the 2017 holiday peak
**Finding:** Monthly revenue grew steadily from late 2016 through a clear seasonal peak in **November 2017 ($1.15M)**, then leveled off in the **$1.0–1.13M** range through mid-2018 rather than continuing to grow.

**Business impact:** The initial growth curve was acquisition-driven; the plateau suggests the business hit a ceiling that repeat purchases (see Insight #1) were not able to push past.

**Recommendation:** Treat the plateau as confirmation that the next growth phase needs to come from retention and average order value, not just new customer volume — reinforcing the priority on Insight #1.

---

### 6. Credit card is the dominant payment method, with heavy use of installments
**Finding:** **73.9%** of payments are by credit card, averaging **3.51 installments** per payment — a pattern specific to the Brazilian market ("parcelamento").

**Business impact:** Installment-based buying likely supports higher average order values than a single lump-sum payment culture would. This is worth factoring into any AOV-focused merchandising strategy (e.g., promoting higher-ticket items with visible "X installments of $Y" messaging).

**Recommendation:** Ensure installment options remain prominent in checkout UX for higher-value categories, since this appears to be a core purchase-enabling mechanism in this market.

---

## What could not be analyzed (and why)
- **Profit / margin** — no cost-of-goods data exists in the source files, so profit is never reported anywhere in this project; all monetary KPIs are revenue, order value, or freight.
- **Marketing attribution** — no channel or campaign data exists, so acquisition-cost-based recommendations (e.g., CAC vs. LTV) are directional, not calculated.
