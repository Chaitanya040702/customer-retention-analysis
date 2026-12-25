-- Of each month's known-customer sales, how much comes from people who bought in an earlier month?
WITH first_buy AS (
    SELECT customer_id, MIN(month) AS first_month
    FROM sales
    WHERE is_return = 0 AND customer_id IS NOT NULL
    GROUP BY customer_id
)
SELECT s.month,
       ROUND(SUM(CASE WHEN s.month = f.first_month THEN amount ELSE 0 END), 0) AS new_customer_sales,
       ROUND(SUM(CASE WHEN s.month > f.first_month THEN amount ELSE 0 END), 0) AS returning_customer_sales,
       ROUND(100.0 * SUM(CASE WHEN s.month > f.first_month THEN amount ELSE 0 END) / SUM(amount), 1)
                                                                               AS returning_pct
FROM sales s
JOIN first_buy f USING (customer_id)
WHERE s.is_return = 0
GROUP BY s.month
ORDER BY s.month;
