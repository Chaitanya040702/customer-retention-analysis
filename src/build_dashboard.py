"""Build the interactive retention dashboard from the Power BI tables."""
from pathlib import Path

import numpy as np
import pandas as pd

from dashboard import build

ROOT = Path(__file__).resolve().parents[1]


def main():
    fact = pd.read_csv(ROOT / "powerbi/data/fact_orders.csv", parse_dates=["order_date"])
    cust = pd.read_csv(ROOT / "powerbi/data/dim_customer.csv")[["customer_id", "segment", "orders"]]
    df = fact.merge(cust, on="customer_id", how="left", validate="many_to_one")
    months = pd.period_range("2010-12", "2011-12", freq="M").strftime("%b %Y")
    df["Month"] = pd.Categorical(df["order_date"].dt.strftime("%b %Y"), categories=months)
    df["Customer segment"], df["Country"] = df["segment"], df["country"]
    bands = ["1 order", "2 orders", "3-5 orders", "6-10 orders", "11+ orders", "Not known"]
    band = pd.cut(df["orders"], [0, 1, 2, 5, 10, np.inf], labels=bands[:5]).astype(object).fillna("Not known")
    df["Orders per customer"] = pd.Categorical(band, categories=bands)
    df["Net sales"], df["Order"] = df["amount"], 1 - df["is_return"]
    df["Order value"], df["Cancelled"] = df["amount"].where(df["is_return"] == 0, 0), -df["amount"].where(df["is_return"] == 1, 0)
    df["Customer"] = df["customer_id"].where(df["is_return"] == 0, 0)

    build(df, ["Month", "Customer segment", "Country", "Orders per customer"], ["Net sales", "Order", "Order value", "Cancelled", "Customer"], {
        "title": "Customer retention: UK online gift shop", "currency": "£", "distinct": "Customer",
        "sub": "Public dataset (UCI Online Retail), December 2010 to 9 December 2011. Lapsed means no order in the last 90 days. Click any bar to filter.",
        "filters": ["Customer segment", "Orders per customer", "Country"],
        "kpis": [{"label": "Net sales", "f": "money", "m": ["Net sales"]}, {"label": "Orders", "f": "int", "m": ["Order"]},
                 {"label": "Known customers", "f": "int", "m": ["distinct"]}, {"label": "Average order value", "f": "money", "m": ["Order value", "Order"]},
                 {"label": "Value cancelled", "f": "pct", "m": ["Cancelled", "Order value"]}],
        "charts": [{"type": "line", "dim": "Month", "title": "Net sales by month", "f": "money", "m": ["Net sales"], "w": 4, "hint": "December 2011 covers nine days only."},
                   {"type": "bar", "dim": "Customer segment", "title": "Customers by segment", "f": "int", "m": ["distinct"], "w": 2, "hint": "Orders with no customer ID show as 0 customers."},
                   {"type": "bar", "dim": "Orders per customer", "title": "Customers by number of orders", "f": "int", "m": ["distinct"], "w": 3, "order": "name"},
                   {"type": "bar", "dim": "Orders per customer", "title": "Net sales by number of orders", "f": "money", "m": ["Net sales"], "w": 3, "order": "name"},
                   {"type": "bar", "dim": "Country", "title": "Net sales by country", "f": "money", "m": ["Net sales"], "w": 3, "top": 8},
                   {"type": "bar", "dim": "Customer segment", "title": "Average order value by segment", "f": "money", "m": ["Order value", "Order"], "w": 3}],
        "findings": ["332 customers with 11 or more orders are 8% of customers and half of known-customer sales.",
                     "About a third of customers ordered only once. They bring in 6.5% of known-customer sales.",
                     "595 repeat customers have lapsed. They had spent £609K in the period, so they are the first group to contact.",
                     "15% of net sales have no customer ID, so nobody can follow up on those orders."]}, ROOT / "dashboard.html")


if __name__ == "__main__":
    main()
