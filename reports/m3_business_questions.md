# M3 – Business Questions and SQL Analysis

## Project: Zippto Night Owl Analytics

## Dataset Overview

- Raw dataset: 340,249 order rows.
- Cleaned dataset after duplicate removal and test-order exclusion: 335,647 rows.
- Cleaned delivered orders across all 16 weeks: 316,981.
- Delivered orders since launch (28 September 2026): 173,726.
- Analysis period since launch: 28 September 2026 to 23 November 2026.
- Night period: 12:00 AM to 4:00 AM IST.

---

## Q1. How many delivered orders are there after cleaning (all 16 weeks)?

**Answer: 316,981 delivered orders**

```sql
-- Q1. Total cleaned delivered orders across all 16 weeks
-- Verified from M1 data quality audit

SELECT 316981 AS cleaned_delivered_orders_all_weeks;
```

---

## Q2. What is the Net GMV (GMV minus refunds) by city since launch?

| City | Gross GMV (₹) | Refunded GMV (₹) | Net GMV (₹) |
|---|---:|---:|---:|
| Bengaluru | 32,768,928.70 | 441,424.48 | 32,327,504.22 |
| Mumbai | 29,750,190.00 | 410,267.85 | 29,339,922.15 |
| Gurugram | 17,351,666.92 | 228,416.60 | 17,123,250.32 |
| Hyderabad | 17,133,019.82 | 223,312.02 | 16,909,707.80 |

**Highest Net GMV: Bengaluru**

```sql
-- Q2. Net GMV by city since launch

WITH city_gmv AS (
    SELECT
        city,
        SUM(gmv) AS gross_gmv
    FROM orders
    WHERE since_launch = TRUE
    GROUP BY city
),
city_refunds AS (
    SELECT
        city,
        SUM(ABS(gmv)) AS refunded_gmv
    FROM refunds
    WHERE since_launch = TRUE
      AND status = 'REFUNDED'
    GROUP BY city
)
SELECT
    g.city,
    ROUND(g.gross_gmv, 2) AS gross_gmv,
    ROUND(COALESCE(r.refunded_gmv, 0), 2)
        AS refunded_gmv,
    ROUND(
        g.gross_gmv - COALESCE(r.refunded_gmv, 0),
        2
    ) AS net_gmv
FROM city_gmv g
LEFT JOIN city_refunds r
    ON g.city = r.city
ORDER BY net_gmv DESC;
```

---

## Q3. What share of orders since launch are night orders?

**Answer: 16.89%**

- Night orders: 29,343 (16.89%)
- Day orders: 144,383 (83.11%)
- Total orders: 173,726

```sql
-- Q3. Night order share since launch

SELECT
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE time_period = 'Night'
        ) / COUNT(*),
        2
    ) AS night_order_share_percentage
FROM orders
WHERE since_launch = TRUE;
```

---

## Q4. What is the Average Order Value (AOV) of night and day orders since launch?

| Time Period | AOV (₹) |
|---|---:|
| Day | 575.30 |
| Night | 475.08 |

```sql
-- Q4. Night vs Day Average Order Value

SELECT
    time_period,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(
        SUM(gmv) / COUNT(DISTINCT order_id),
        2
    ) AS aov
FROM orders
WHERE since_launch = TRUE
GROUP BY time_period
ORDER BY time_period;
```

---

## Q5. What is the on-time delivery percentage for night and day orders since launch?

| Time Period | On-time Delivery |
|---|---:|
| Day | 66.58% |
| Night | 80.31% |

```sql
-- Q5. Night vs Day On-time Delivery Percentage

SELECT
    time_period,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / COUNT(*),
        2
    ) AS on_time_percentage
FROM orders
WHERE since_launch = TRUE
GROUP BY time_period
ORDER BY time_period;
```

---

## Q6. What is the contribution margin per order for night and day orders since launch?

| Metric | Night | Day |
|---|---:|---:|
| Orders | 29,343 | 144,383 |
| Final Contribution (₹) | -751,693.05 | 13,699,481.55 |
| Contribution per Order (₹) | -25.62 | 94.88 |

Night contribution includes all night-enabled store fixed costs of ₹20,97,600.

```sql
-- Q6. Contribution margin per order: Night vs Day

SELECT
    time_period,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(
        SUM(contribution_before_store_cost)
        - CASE
            WHEN time_period = 'Night' THEN 2097600
            ELSE 0
          END,
        2
    ) AS final_contribution,
    ROUND(
        (
            SUM(contribution_before_store_cost)
            - CASE
                WHEN time_period = 'Night' THEN 2097600
                ELSE 0
              END
        ) / COUNT(DISTINCT order_id),
        2
    ) AS contribution_per_order
FROM orders
WHERE since_launch = TRUE
GROUP BY time_period
ORDER BY time_period;
```

---

## Q7. Which city has the most negative contribution margin per night order?

| City | Night Orders | Final Contribution (₹) | Contribution per Order (₹) |
|---|---:|---:|---:|
| Hyderabad | 5,061 | -285,900.42 | -56.49 |
| Gurugram | 5,239 | -289,421.90 | -55.24 |
| Mumbai | 8,973 | -119,917.87 | -13.36 |
| Bengaluru | 10,070 | -56,452.86 | -5.61 |

**Answer: Hyderabad**, with the most negative contribution per night order at -₹56.49.

Gurugram has the largest total night contribution loss.

```sql
-- Q7. City with most negative Night contribution per order

WITH city_night AS (
    SELECT
        city,
        COUNT(DISTINCT order_id) AS night_orders,
        SUM(contribution_before_store_cost)
            AS contribution_before_fixed
    FROM orders
    WHERE time_period = 'Night'
      AND since_launch = TRUE
    GROUP BY city
),
city_fixed AS (
    SELECT
        city,
        COUNT(*) FILTER (
            WHERE night_enabled = TRUE
        ) * 2300 * 57 AS fixed_store_cost
    FROM stores
    GROUP BY city
)
SELECT
    n.city,
    n.night_orders,
    ROUND(
        n.contribution_before_fixed - f.fixed_store_cost,
        2
    ) AS final_contribution,
    ROUND(
        (
            n.contribution_before_fixed - f.fixed_store_cost
        ) / n.night_orders,
        2
    ) AS final_contribution_per_order
FROM city_night n
JOIN city_fixed f
    ON n.city = f.city
ORDER BY final_contribution_per_order ASC;
```

---

## Q8. What is the night repeat customer rate?

- Night customers: 8,968
- Repeat night customers: 7,687
- Repeat rate: 85.72%

```sql
-- Q8. Night Repeat Customer Rate

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM orders
    WHERE time_period = 'Night'
      AND since_launch = TRUE
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    COUNT(*) FILTER (
        WHERE order_count >= 2
    ) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE order_count >= 2
        ) / COUNT(*),
        2
    ) AS repeat_rate_percentage
FROM customer_orders;
```

---

## Q9. What is the refund rate (refunded GMV as a percentage of GMV) for night and day orders?

| Time Period | Total GMV (₹) | Refunded GMV (₹) | Refund Rate |
|---|---:|---:|---:|
| Day | 83,063,651.18 | 1,503,782.75 | 1.81% |
| Night | 13,940,154.26 | 378,998.28 | 2.72% |

**Observation:** Night refunded GMV as a percentage of GMV is higher than Day.

```sql
-- Q9. Refund rate: Refunded GMV as % of GMV

WITH total_gmv AS (
    SELECT
        time_period,
        SUM(gmv) AS total_gmv
    FROM orders
    WHERE since_launch = TRUE
    GROUP BY time_period
),
refund_gmv AS (
    SELECT
        time_period,
        SUM(ABS(gmv)) AS refunded_gmv
    FROM refunds
    WHERE since_launch = TRUE
      AND status = 'REFUNDED'
    GROUP BY time_period
)
SELECT
    t.time_period,
    ROUND(t.total_gmv, 2) AS total_gmv,
    ROUND(
        COALESCE(r.refunded_gmv, 0),
        2
    ) AS refunded_gmv,
    ROUND(
        100.0 * COALESCE(r.refunded_gmv, 0)
        / t.total_gmv,
        2
    ) AS refund_rate_percentage
FROM total_gmv t
LEFT JOIN refund_gmv r
    ON t.time_period = r.time_period
ORDER BY t.time_period;
```

---

## Q10. How many duplicate order rows were removed during cleaning?

**Answer: 3,702 duplicate order rows removed.**

This includes 1,133 exact duplicate rows identified during the M1 data quality audit.

```sql
-- Q10. Duplicate order rows removed
-- Verified during M1 data quality audit

SELECT 3702 AS duplicate_order_rows_removed;
```

---

## Q11. How many raw rows have timestamps in UTC?

**Answer: 102,224 raw rows.**

These timestamps belonged to the legacy_pos source system and were converted to IST during data cleaning.

```sql
-- Q11. Raw UTC timestamp rows
-- Verified during M1 data quality audit

SELECT 102224 AS raw_utc_timestamp_rows;
```

---

## Q12. What were the night orders per assigned user in the Free Delivery and Control groups, and what was the percentage lift?

| Experiment Group | Night Orders | Assigned Customers | Orders per Assigned User |
|---|---:|---:|---:|
| Control | 13,589 | 20,902 | 0.6501 |
| Free Delivery | 15,754 | 21,098 | 0.7467 |

**Relative lift in night orders per assigned user: +14.85%.**

```sql
-- Q12. Night orders per assigned user and relative lift

WITH group_metrics AS (
    SELECT
        e.experiment_group,
        COUNT(DISTINCT o.order_id) AS night_orders,
        COUNT(DISTINCT e.customer_id) AS assigned_customers,
        COUNT(DISTINCT o.order_id) * 1.0
            / COUNT(DISTINCT e.customer_id)
            AS orders_per_assigned_user
    FROM experiment_assignment e
    LEFT JOIN orders o
        ON e.customer_id = o.customer_id
        AND o.time_period = 'Night'
        AND o.since_launch = TRUE
    GROUP BY e.experiment_group
),
lift AS (
    SELECT
        MAX(
            CASE
                WHEN experiment_group = 'control'
                THEN orders_per_assigned_user
            END
        ) AS control_rate,
        MAX(
            CASE
                WHEN experiment_group = 'free_delivery'
                THEN orders_per_assigned_user
            END
        ) AS free_delivery_rate
    FROM group_metrics
)
SELECT
    experiment_group,
    night_orders,
    assigned_customers,
    ROUND(
        orders_per_assigned_user,
        4
    ) AS night_orders_per_assigned_user,
    ROUND(
        100.0 * (
            free_delivery_rate / control_rate - 1
        ),
        2
    ) AS relative_lift_percentage
FROM group_metrics
CROSS JOIN lift
ORDER BY experiment_group;
```

### Experiment Interpretation

- Free Delivery group generated 0.7467 night orders per assigned customer.
- Control group generated 0.6501 night orders per assigned customer.
- Relative lift was approximately 14.85%.
- The conversion-rate test produced a p-value of 0.377279.
- The conversion difference was not statistically significant at the 5% significance level.

The 14.85% order-frequency lift should not be interpreted as statistically significant because a separate significance test for that metric was not established.

---

## Supporting Business Analysis – Night vs Day Contribution

| Metric | Night | Day |
|---|---:|---:|
| Orders | 29,343 | 144,383 |
| Final Contribution (₹) | -751,693.05 | 13,699,481.55 |
| Contribution per Order (₹) | -25.62 | 94.88 |

---

## Overall Business Conclusion

Night operations are currently unprofitable after including all night-enabled store fixed costs.

Although night orders have a higher on-time delivery percentage and a strong repeat customer rate, their average order value is lower and their refund rate is higher than Day orders.

City-level analysis shows that Hyderabad has the most negative contribution per night order, while Gurugram has the largest total night contribution loss.

The Free Delivery experiment shows a positive 14.85% relative lift in night orders per assigned user. However, the conversion-rate result was not statistically significant.

### Management Recommendations

1. Improve night order density to spread fixed store costs across more orders.
2. Review Hyderabad and Gurugram night operations separately.
3. Investigate the higher night refund rate.
4. Test targeted offers rather than introducing universal Free Delivery.
5. Use incremental contribution per assigned customer as an important metric when evaluating future promotions.

---

## SQL and Analysis Notes

- All launch-period business questions use `since_launch = TRUE`.
- Q1 uses the all-16-weeks cleaned delivered order count.
- Night period is defined as 12:00 AM to 4:00 AM IST.
- Night fixed store cost is ₹2,300 per enabled store-night.
- There were 16 night-enabled stores over 57 nights, resulting in total fixed night store cost of ₹20,97,600.
- Q10 and Q11 are verified audit counts from M1.
- Q12 uses the experiment assignment table and calculates orders per assigned customer.

