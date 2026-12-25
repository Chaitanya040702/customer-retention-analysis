"""Export a small star schema for Power BI: one fact table and two dimensions."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi/data"


def main():
    con = sqlite3.connect(ROOT / "data/shop.db")
    fact = pd.read_sql("""SELECT invoice, order_date, CAST(customer_id AS INT) AS customer_id, country, is_return,
                                 SUM(quantity) AS units, ROUND(SUM(amount), 2) AS amount
                          FROM sales GROUP BY invoice, order_date, customer_id, country, is_return""", con)
    con.close()
    fact["customer_id"] = fact["customer_id"].astype("Int64").fillna(0)  # 0 = no customer ID recorded
    fact.to_csv(OUT / "fact_orders.csv", index=False)

    cust = pd.read_csv(ROOT / "results/customers.csv")[["customer_id", "country", "segment", "orders", "last_order"]]
    missing = sorted(set(fact["customer_id"]) - set(cust["customer_id"]))  # no-ID row and return-only customers
    extra = pd.DataFrame({"customer_id": missing, "segment": ["No customer ID" if i == 0 else "Returns only" for i in missing]})
    pd.concat([cust, extra]).to_csv(OUT / "dim_customer.csv", index=False)

    days = pd.DataFrame({"date": pd.date_range("2010-12-01", "2011-12-31")})
    days["year"], days["month_no"] = days["date"].dt.year, days["date"].dt.month
    days["month"], days["weekday"] = days["date"].dt.strftime("%Y-%m"), days["date"].dt.day_name()
    days.to_csv(OUT / "dim_date.csv", index=False)
    print(len(fact), "invoices,", len(cust) + len(extra), "customers")


if __name__ == "__main__":
    main()
