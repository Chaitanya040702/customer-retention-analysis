import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from train import build_model, drop_leaks, pick_threshold
from triage import sort_messages


def test_threshold_keeps_accuracy_at_target():
    conf, ok = np.array([0.9, 0.8, 0.7, 0.6]), np.array([True, True, False, False])
    assert pick_threshold(conf, ok, 1.0) == 0.8
    assert pick_threshold(conf, ok, 0.5) == 0.6
    assert pick_threshold(conf, np.zeros(4, bool), 0.9) == 1.0


def test_leaked_messages_are_removed():
    train = pd.DataFrame({"text": ["Hello ", "new"], "category": ["a", "b"]})
    assert list(drop_leaks(train, pd.DataFrame({"text": ["hello"]}))["text"]) == ["new"]


def test_unsure_messages_go_to_a_person():
    model = build_model().fit(["card lost", "lost my card", "refund please", "want a refund"], ["card", "card", "refund", "refund"])
    assert sort_messages(["lost card"], model, 0.0)["action"][0] == "route automatically"
    assert sort_messages(["lost card"], model, 1.01)["action"][0] == "send to a person"
