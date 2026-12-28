# Power BI setup

The three CSV files in `data/` form a small star schema. The dashboard file itself is not in this repo yet.

1. Power BI Desktop > **Get data > Text/CSV** > load `fact_orders.csv`, `dim_customer.csv` and `dim_date.csv`.
2. Set `fact_orders[order_date]` and `dim_date[date]` to type **Date**.
3. In Model view, create two one-to-many relationships:
   - `dim_date[date]` to `fact_orders[order_date]`
   - `dim_customer[customer_id]` to `fact_orders[customer_id]`
4. Mark `dim_date` as the date table.
5. Add these measures:

```DAX
Net Sales = SUM ( fact_orders[amount] )

Orders = CALCULATE ( DISTINCTCOUNT ( fact_orders[invoice] ), fact_orders[is_return] = 0 )

Customers =
CALCULATE ( DISTINCTCOUNT ( fact_orders[customer_id] ), fact_orders[is_return] = 0, fact_orders[customer_id] <> 0 )

Avg Order Value = DIVIDE ( CALCULATE ( SUM ( fact_orders[amount] ), fact_orders[is_return] = 0 ), [Orders] )

Cancelled % =
DIVIDE ( - CALCULATE ( SUM ( fact_orders[amount] ), fact_orders[is_return] = 1 ),
         CALCULATE ( SUM ( fact_orders[amount] ), fact_orders[is_return] = 0 ) )
```

**Check:** with no filters, Net Sales should show **9,696,590** (£).

`is_return = 1` marks cancellations, discounts and manual corrections. They change net sales but don't count as orders.

`customer_id = 0` means the order had no customer ID recorded.
