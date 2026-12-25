"""Train the message sorter, choose when it should hand over to a person, and test it once.

The hand-over threshold is chosen on training data only (5-fold cross-validation).
The test file is used a single time, at the end.
"""
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
TARGET = 0.95  # automatic answers should be right at least 95% of the time


def build_model():
    # Pieces of words (2-5 letters) cope with typos better than whole words
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2),
        LogisticRegression(C=20, max_iter=500))


def pick_threshold(confidence, correct, target=TARGET):
    """Lowest confidence at which everything at or above it is right at least `target` of the time."""
    order = np.argsort(-confidence)
    accuracy = np.cumsum(correct[order]) / np.arange(1, len(order) + 1)
    good = np.where(accuracy >= target)[0]
    return float(confidence[order][good[-1]]) if len(good) else 1.0


def drop_leaks(train, test):
    """Remove training messages that also appear in the test file."""
    def norm(s):
        return s.str.lower().str.strip()
    return train[~norm(train["text"]).isin(norm(test["text"]))].drop_duplicates("text")


def main():
    train, test = pd.read_csv(ROOT / "data/train.csv"), pd.read_csv(ROOT / "data/test.csv")
    train = drop_leaks(train, test)
    folds = StratifiedKFold(5, shuffle=True, random_state=0)
    cv = cross_val_predict(build_model(), train["text"], train["category"], cv=folds, method="predict_proba", n_jobs=-1)
    labels = np.sort(train["category"].unique())
    threshold = pick_threshold(cv.max(axis=1), labels[cv.argmax(axis=1)] == train["category"].to_numpy())

    model = build_model().fit(train["text"], train["category"])
    prob = model.predict_proba(test["text"])
    conf, pred = prob.max(axis=1), model.classes_[prob.argmax(axis=1)]
    right, auto = pred == test["category"].to_numpy(), conf >= threshold

    metrics = {"train_messages": len(train), "test_messages": len(test), "topics": len(labels),
               "accuracy_if_everything_automated": round(right.mean(), 4),
               "threshold": round(threshold, 3),
               "share_handled_automatically": round(auto.mean(), 4),
               "accuracy_on_automatic": round(right[auto].mean(), 4),
               "accuracy_on_handed_over": round(right[~auto].mean(), 4)}
    (ROOT / "results/metrics.json").write_text(json.dumps(metrics, indent=2))

    out = test.assign(predicted=pred, confidence=conf.round(3), automatic=auto)
    wrong = out[~right]
    wrong[wrong["automatic"]].sort_values("confidence", ascending=False).to_csv(ROOT / "results/confident_mistakes.csv", index=False)
    (wrong.groupby(["category", "predicted"]).size().rename("times").reset_index()
     .sort_values("times", ascending=False).head(15).to_csv(ROOT / "results/most_confused_topics.csv", index=False))

    order = np.argsort(-conf)
    share = np.arange(1, len(order) + 1) / len(order)
    acc = np.cumsum(right[order]) / np.arange(1, len(order) + 1)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(share[60:] * 100, acc[60:] * 100, color="#257de0", lw=2)
    x, y = 100 * auto.mean(), 100 * right[auto].mean()
    ax.plot(x, y, "o", ms=9, color="#257de0", mec="white", mew=2)
    ax.annotate(f"Chosen setting:\n{x:.0f}% automatic, {y:.1f}% right", (x, y), (x - 45, y - 2.2), color="#191919",
                arrowprops={"arrowstyle": "-", "color": "#999999"})
    ax.set(xlabel="% of messages sorted automatically (most confident first)", ylabel="% sorted correctly", xlim=(0, 101))
    ax.set_title("The more you automate, the more mistakes you accept", loc="left", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#eeeeee")
    fig.savefig(ROOT / "images/automation_tradeoff.png", dpi=150, bbox_inches="tight")

    joblib.dump({"model": model, "threshold": threshold}, ROOT / "model.joblib")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
