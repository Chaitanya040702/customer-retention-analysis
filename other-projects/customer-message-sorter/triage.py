"""Sort customer messages.

  python triage.py "I was charged twice for the same thing"
  python triage.py messages.csv        (needs a column called text; writes messages_sorted.csv)
"""
import sys
from pathlib import Path

import joblib
import pandas as pd

SAVED = Path(__file__).resolve().parent / "model.joblib"


def sort_messages(texts, model, threshold):
    prob = model.predict_proba(texts)
    conf = prob.max(axis=1)
    return pd.DataFrame({"text": list(texts), "topic": model.classes_[prob.argmax(axis=1)], "confidence": conf.round(2),
                         "action": ["route automatically" if c >= threshold else "send to a person" for c in conf]})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    saved, arg = joblib.load(SAVED), sys.argv[1]
    if arg.lower().endswith(".csv"):
        out = Path(arg).with_name(Path(arg).stem + "_sorted.csv")
        sort_messages(pd.read_csv(arg)["text"].fillna(""), **saved).to_csv(out, index=False)
        print("Saved", out)
    else:
        print(sort_messages([arg], **saved).iloc[0].to_string())
