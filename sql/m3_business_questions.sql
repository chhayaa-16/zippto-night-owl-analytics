-- M3: ZIPPTO NIGHT OWL BUSINESS QUESTIONS

-- Q1. Total cleaned delivered orders (all 16 weeks)
-- Verified from M1 cleaned dataset

SELECT
    316981 AS cleaned_delivered_orders_all_weeks;


-- Q2. Night vs Day delivered orders
SELECT
    time_period,
    COUNT(DISTINCT order_id) AS delivered_orders
FROM orders
GROUP BY time_period
ORDER BY time_period;


-- Q3. Night order contribution percentage
SELECT
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE time_period = 'Night')
        / COUNT(*),
        2
    ) AS night_order_share_percentage
FROM orders;

-- Q4. Night vs Day Average Order Value (AOV)
SELECT
    time_period,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(gmv) / COUNT(DISTINCT order_id), 2) AS aov
FROM orders
GROUP BY time_period;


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
GROUP BY time_period;


-- Q6. Night vs Day Net GMV
SELECT
    time_period,
    city,
    ROUND(SUM(gmv - discount), 2) AS net_gmv
FROM orders
GROUP BY time_period, city
ORDER BY city, time_period;

-- Q7. Night vs Day Refund Rate
SELECT
    o.time_period,
    COUNT(DISTINCT r.original_order_id) AS refunded_orders,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(
        100.0 * COUNT(DISTINCT r.original_order_id)
        / COUNT(DISTINCT o.order_id),
        2
    ) AS refund_rate_percentage
FROM orders o
LEFT JOIN refunds r
    ON o.order_id = r.original_order_id
GROUP BY o.time_period;


-- Q8. Night Repeat Customer Rate
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM orders
    WHERE time_period = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    COUNT(*) FILTER (WHERE order_count >= 2)
        AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE order_count >= 2)
        / COUNT(*),
        2
    ) AS repeat_rate_percentage
FROM customer_orders;



-- Q9. Worst city by final Night contribution per order

WITH city_night AS (
    SELECT
        city,
        COUNT(DISTINCT order_id) AS night_orders,
        SUM(contribution_before_store_cost) AS contribution_before_fixed
    FROM orders
    WHERE time_period = 'Night'
    GROUP BY city
),
city_fixed AS (
    SELECT
        city,
        COUNT(*) FILTER (WHERE night_enabled = TRUE)
            * 2300 * 57 AS fixed_store_cost
    FROM stores
    GROUP BY city
)
SELECT
    n.city,
    n.night_orders,
    ROUND(n.contribution_before_fixed, 2) AS contribution_before_fixed,
    f.fixed_store_cost,
    ROUND(n.contribution_before_fixed - f.fixed_store_cost, 2)
        AS final_contribution,
    ROUND(
        (n.contribution_before_fixed - f.fixed_store_cost)
        / n.night_orders, 2
    ) AS final_contribution_per_order
FROM city_night n
JOIN city_fixed f ON n.city = f.city
ORDER BY final_contribution_per_order ASC;

-- Q10. Total duplicate order rows removed
-- Verified during M1 data quality audit
SELECT
    3702 AS duplicate_order_rows_removed;


-- Q11. Number of raw UTC timestamp rows
-- Verified during M1 data quality audit
SELECT
    102224 AS raw_utc_timestamp_rows;


-- Q12. Free Delivery Experiment vs Control
SELECT
    e.experiment_group,
    COUNT(DISTINCT o.order_id) AS night_orders,
    COUNT(DISTINCT o.customer_id) AS active_customers,
    COUNT(DISTINCT e.customer_id) AS assigned_customers,

    ROUND(
        COUNT(DISTINCT o.order_id) * 1.0
        / COUNT(DISTINCT e.customer_id),
        2
    ) AS orders_per_assigned_customer,

    ROUND(
        SUM(o.contribution_before_store_cost),
        2
    ) AS total_contribution,

    ROUND(
        SUM(o.contribution_before_store_cost)
        / COUNT(DISTINCT o.order_id),
        2
    ) AS contribution_per_order

FROM experiment_assignment e

LEFT JOIN orders o
    ON e.customer_id = o.customer_id
    AND o.time_period = 'Night'

GROUP BY e.experiment_group
ORDER BY e.experiment_group;

-- Supporting Query: Night vs Day Final Contribution

SELECT
    time_period,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(
        SUM(contribution_before_store_cost)
        - CASE
            WHEN time_period = 'Night' THEN 2097600
            ELSE 0
          END, 2
    ) AS final_contribution,
    ROUND(
        (
            SUM(contribution_before_store_cost)
            - CASE
                WHEN time_period = 'Night' THEN 2097600
                ELSE 0
              END
        ) / COUNT(DISTINCT order_id), 2
    ) AS contribution_per_order
FROM orders
GROUP BY time_period;

