import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clean import clean
from model import bought_after, snapshot


def raw(*rows):
    df = pd.DataFrame(rows, columns=["invoice", "stock_code", "quantity", "unit_price", "customer_id"])
    df["description"], df["country"], df["invoice_ts"] = "x", "UK", pd.Timestamp("2011-01-01")
    return df


def test_clean_keeps_sales_and_cancellations_only():
    out, log = clean(raw(("1", "85123A", 2, 5.0, 1), ("1", "85123A", 2, 5.0, 1),  # duplicate
                         ("C2", "85123A", -1, 5.0, 1), ("3", "POST", 1, 9.0, 1),
                         ("4", "22423", -7, 0.0, 1), ("5", "22423", -7, 1.0, 1)))
    assert list(out["invoice"]) == ["1", "C2"]
    assert out["amount"].sum() == 5.0
    assert log["rows_removed"].sum() == 4


def test_manual_cancellation_reduces_sales_but_is_not_an_order():
    out, _ = clean(raw(("1", "22502", 60, 649.5, 1), ("C2", "M", -1, 38970.0, 1), ("3", "M", 1, 20.0, 1), ("4", "BANK CHARGES", 1, 9.0, 1)))
    assert out["amount"].sum() == 20.0
    assert out.loc[out["is_return"] == 0, "invoice"].tolist() == ["1"]


def orders():
    return pd.DataFrame({"invoice": ["1", "2", "C3", "4"], "customer_id": [7, 7, 7, 8],
                         "order_date": pd.to_datetime(["2011-01-01", "2011-02-01", "2011-02-02", "2011-05-01"]),
                         "country": "UK", "is_return": [0, 0, 1, 0], "amount": [100.0, 50.0, -20.0, 10.0]})


def test_snapshot_never_sees_the_future():
    snap = snapshot(orders(), pd.Timestamp("2011-02-01"))
    assert list(snap.index) == [7]
    assert snap.loc[7, "orders"] == 1 and snap.loc[7, "net_sales"] == 100
    assert snap.loc[7, "recency_days"] == 31


def test_label_ignores_returns_and_respects_window():
    cust = pd.Index([7, 8])
    assert list(bought_after(orders(), cust, pd.Timestamp("2011-02-02"))) == [0, 1]
    assert list(bought_after(orders(), cust, pd.Timestamp("2011-01-15"))) == [1, 0]
