"""Predict which customers will order again in the next 90 days.

The test is out-of-time: learn from customers as they looked on 10 June 2011, then
predict from how they looked on 9 September 2011 and compare with what really happened.
The model is only useful if it beats a rule anyone could use, so it is compared with two.
"""
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
WINDOW = 90
TRAIN_CUTOFF, TEST_CUTOFF = pd.Timestamp("2011-06-10"), pd.Timestamp("2011-09-09")
FEATURES = ["recency_days", "orders", "net_sales", "tenure_days", "avg_order_value"]


def load():
    con = sqlite3.connect(ROOT / "data/shop.db")
    df = pd.read_sql("SELECT invoice, customer_id, order_date, country, is_return, amount "
                     "FROM sales WHERE customer_id IS NOT NULL", con, parse_dates=["order_date"])
    con.close()
    df["customer_id"] = df["customer_id"].astype(int)
    return df


def snapshot(df, cutoff):
    """One row per customer using ONLY what was known before the cutoff date."""
    past = df[df["order_date"] < cutoff]
    sales = past[past["is_return"] == 0]
    g = sales.groupby("customer_id")
    out = pd.DataFrame({
        "last_order": g["order_date"].max(),
        "recency_days": (cutoff - g["order_date"].max()).dt.days,
        "tenure_days": (cutoff - g["order_date"].min()).dt.days,
        "orders": g["invoice"].nunique(),
        "avg_order_value": g["amount"].sum() / g["invoice"].nunique(),
        "country": g["country"].first(),
    })
    out["net_sales"] = past.groupby("customer_id")["amount"].sum()
    return out


def bought_after(df, customers, cutoff):
    end = cutoff + pd.Timedelta(days=WINDOW)
    future = df[(df["is_return"] == 0) & (df["order_date"] >= cutoff) & (df["order_date"] < end)]
    return customers.isin(future["customer_id"]).astype(int)


def prepare(snap):
    x = snap[FEATURES].copy()
    for col in ["orders", "net_sales", "avg_order_value"]:  # a few huge customers, so use logs
        x[col] = np.log1p(x[col].clip(lower=0))
    return x


def main():
    df = load()
    train, test = snapshot(df, TRAIN_CUTOFF), snapshot(df, TEST_CUTOFF)
    y_train = bought_after(df, train.index, TRAIN_CUTOFF)
    y_test = bought_after(df, test.index, TEST_CUTOFF)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(prepare(train), y_train)

    scores = {"Logistic regression": model.predict_proba(prepare(test))[:, 1],
              "Rule: most recent first": -test["recency_days"].to_numpy(),
              "Rule: most orders first": test["orders"].to_numpy()}
    top = len(test) // 5
    rows = []
    for name, s in scores.items():
        order = np.argsort(-s, kind="stable")[:top]
        rows.append({"method": name, "auc": round(roc_auc_score(y_test, s), 3),
                     "pct_of_top_20pct_who_bought": round(100 * y_test[order].mean(), 1)})
    results = pd.DataFrame(rows)
    results.to_csv(ROOT / "results/model_comparison.csv", index=False)
    prob = scores["Logistic regression"]
    info = {"train_customers": len(train), "train_bought_pct": round(100 * y_train.mean(), 1),
            "test_customers": len(test), "test_bought_pct": round(100 * y_test.mean(), 1),
            "mean_predicted_pct": round(100 * prob.mean(), 1),
            "coefficients": dict(zip(FEATURES, model[-1].coef_[0].round(3).tolist()))}
    (ROOT / "results/model_info.json").write_text(json.dumps(info, indent=2))

    # Segment today's customers. The model is not used here: it barely beats the simple rule,
    # and chances learned in the Christmas season would be too high for January.
    today = df["order_date"].max() + pd.Timedelta(days=1)
    now = snapshot(df, today)
    now["segment"] = np.select(
        [(now["orders"] >= 2) & (now["recency_days"] <= 90),
         (now["orders"] >= 2) & (now["recency_days"] > 90),
         now["recency_days"] <= 90],
        ["Active repeat", "Lapsed repeat", "Recent one-time"], "Lapsed one-time")
    now["last_order"] = now["last_order"].dt.strftime("%Y-%m-%d")
    now = now.round({"net_sales": 2, "avg_order_value": 2}).sort_values("net_sales", ascending=False)
    now.reset_index().to_csv(ROOT / "results/customers.csv", index=False)
    print(results.to_string(index=False), json.dumps(info), now.groupby("segment")["net_sales"].agg(["size", "sum"]), sep="\n")


if __name__ == "__main__":
    main()
