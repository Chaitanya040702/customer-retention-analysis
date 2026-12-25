-- Of the customers who first bought in month X, what % bought again N months later?
WITH active AS (
    SELECT DISTINCT customer_id, month,
           CAST(substr(month, 1, 4) AS INT) * 12 + CAST(substr(month, 6, 2) AS INT) AS month_no
    FROM sales
    WHERE is_return = 0 AND customer_id IS NOT NULL
),
cohort AS (
    SELECT customer_id, month_no,
           MIN(month)    OVER (PARTITION BY customer_id) AS cohort_month,
           MIN(month_no) OVER (PARTITION BY customer_id) AS cohort_no
    FROM active
),
counts AS (
    SELECT cohort_month, month_no - cohort_no AS months_later, COUNT(*) AS customers
    FROM cohort
    GROUP BY cohort_month, months_later
)
SELECT cohort_month, months_later, customers,
       ROUND(100.0 * customers
             / FIRST_VALUE(customers) OVER (PARTITION BY cohort_month ORDER BY months_later), 1) AS retained_pct
FROM counts
ORDER BY cohort_month, months_later;
