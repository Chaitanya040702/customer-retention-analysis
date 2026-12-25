-- How dependent is the shop on its biggest customers? Decile 1 = top 10% by net sales.
WITH customer AS (
    SELECT customer_id, SUM(amount) AS net_sales
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
    HAVING SUM(CASE WHEN is_return = 0 THEN 1 ELSE 0 END) > 0
),
ranked AS (
    SELECT *, NTILE(10) OVER (ORDER BY net_sales DESC) AS decile FROM customer
)
SELECT decile, COUNT(*) AS customers, ROUND(SUM(net_sales), 0) AS net_sales,
       ROUND(100.0 * SUM(net_sales) / SUM(SUM(net_sales)) OVER (), 1)               AS share_pct,
       ROUND(100.0 * SUM(SUM(net_sales)) OVER (ORDER BY decile)
             / SUM(SUM(net_sales)) OVER (), 1)                                      AS running_share_pct
FROM ranked
GROUP BY decile
ORDER BY decile;
