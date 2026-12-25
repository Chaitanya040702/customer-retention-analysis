-- Which products lose the most value to cancellations? (min 50 orders, so one-off errors don't dominate)
SELECT stock_code, MAX(description) AS product,
       COUNT(DISTINCT CASE WHEN is_return = 0 THEN invoice END)            AS orders,
       ROUND(SUM(CASE WHEN is_return = 0 THEN amount ELSE 0 END), 0)       AS gross_sales,
       ROUND(-SUM(CASE WHEN is_return = 1 THEN amount ELSE 0 END), 0)      AS cancelled_value,
       ROUND(-100.0 * SUM(CASE WHEN is_return = 1 THEN amount ELSE 0 END)
             / SUM(CASE WHEN is_return = 0 THEN amount ELSE 0 END), 1)     AS cancelled_pct
FROM sales
GROUP BY stock_code
HAVING orders >= 50
ORDER BY cancelled_value DESC
LIMIT 15;
