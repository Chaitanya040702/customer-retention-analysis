-- How many customers only ever order once, and what are they worth?
WITH customer AS (
    SELECT customer_id,
           COUNT(DISTINCT CASE WHEN is_return = 0 THEN invoice END) AS orders,
           SUM(amount) AS net_sales
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
)
SELECT CASE WHEN orders = 1 THEN '1 order'
            WHEN orders = 2 THEN '2 orders'
            WHEN orders <= 5 THEN '3-5 orders'
            WHEN orders <= 10 THEN '6-10 orders'
            ELSE '11+ orders' END                                        AS order_band,
       COUNT(*)                                                          AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)                AS customer_pct,
       ROUND(100.0 * SUM(net_sales) / SUM(SUM(net_sales)) OVER (), 1)    AS sales_pct,
       ROUND(AVG(net_sales), 0)                                          AS avg_net_sales
FROM customer
WHERE orders > 0
GROUP BY order_band
ORDER BY MIN(orders);
