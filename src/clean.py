"""Clean the raw transactions and load them into SQLite.

Every rule that removes or keeps rows is counted in results/cleaning_log.csv.
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, DB = ROOT / "data/online_retail.csv", ROOT / "data/shop.db"


def load_raw(path=RAW):
    df = pd.read_csv(path, dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": "Int64"})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], format="%m/%d/%Y %H:%M")
    df.columns = ["invoice", "stock_code", "description", "quantity",
                  "invoice_ts", "unit_price", "customer_id", "country"]
    return df


def clean(df):
    """Return (clean rows, log of what each step removed)."""
    log = [("Raw rows", len(df), 0)]

    def keep(frame, mask, reason):
        out = frame[mask]
        log.append((reason, len(out), len(frame) - len(out)))
        return out

    df = keep(df, ~df.duplicated(), "Remove exact duplicate rows")
    # Real products start with 5 digits, or DCGS. The rest is postage, fees, bad debt, vouchers.
    is_product = df["stock_code"].str.match(r"^(\d{5}|DCGS)")
    # M (manual) and D (discount) lines correct the value of real orders. One of them cancels an order of
    # 38,970, so dropping them would leave money in the totals that was never earned.
    is_adjustment = df["stock_code"].str.upper().isin(["M", "D"])
    df = keep(df, is_product | is_adjustment, "Remove non-product lines (postage, fees, bad debt, vouchers)")
    df = keep(df, df["unit_price"] > 0, "Remove zero-price lines (stock write-offs, samples)")
    df = df.copy()
    # 1 = cancellation or adjustment: it changes net sales but never counts as an order
    df["is_return"] = (df["invoice"].str.startswith("C") | df["stock_code"].str.upper().isin(["M", "D"])).astype(int)
    df = keep(df, (df["quantity"] > 0) | (df["is_return"] == 1),
              "Remove negative quantities that are not cancellations")
    df = df.copy()
    df["description"] = df["description"].str.strip()
    df["amount"] = (df["quantity"] * df["unit_price"]).round(2)
    return df, pd.DataFrame(log, columns=["step", "rows_left", "rows_removed"])


def main():
    df, log = clean(load_raw())
    log.to_csv(ROOT / "results/cleaning_log.csv", index=False)
    out = df.assign(order_date=df["invoice_ts"].dt.strftime("%Y-%m-%d"),
                    month=df["invoice_ts"].dt.strftime("%Y-%m"),
                    customer_id=df["customer_id"].astype("float")).drop(columns="invoice_ts")
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    out.to_sql("sales", con, index=False)
    con.execute("CREATE INDEX ix_customer ON sales(customer_id)")
    con.commit()
    con.close()
    print(log.to_string(index=False))


if __name__ == "__main__":
    main()
