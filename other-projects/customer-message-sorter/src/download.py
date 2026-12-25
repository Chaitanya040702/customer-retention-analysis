"""Download the Banking77 dataset (13,083 customer messages, 77 topics) into data/."""
from pathlib import Path
from urllib.request import urlretrieve

BASE = "https://raw.githubusercontent.com/PolyAI-LDN/task-specific-datasets/master/banking_data/"
DATA = Path(__file__).resolve().parents[1] / "data"

if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for name in ["train.csv", "test.csv"]:
        if not (DATA / name).exists():
            urlretrieve(BASE + name, DATA / name)
        print("Ready:", name)
