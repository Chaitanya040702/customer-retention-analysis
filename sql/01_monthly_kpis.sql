-- How is the shop doing each month? Net sales = sales minus cancellations.
SELECT month,
       ROUND(SUM(amount), 0)                                                   AS net_sales,
       COUNT(DISTINCT CASE WHEN is_return = 0 THEN invoice END)                AS orders,
       COUNT(DISTINCT CASE WHEN is_return = 0 THEN customer_id END)            AS known_customers,
       ROUND(SUM(CASE WHEN is_return = 0 THEN amount END)
             / COUNT(DISTINCT CASE WHEN is_return = 0 THEN invoice END), 0)    AS avg_order_value
FROM sales
GROUP BY month
ORDER BY month;
