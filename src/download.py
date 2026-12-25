"""Download the raw data (45 MB) into data/. It is not stored in this repo."""
from pathlib import Path
from urllib.request import urlretrieve

URL = ("https://raw.githubusercontent.com/databricks/Spark-The-Definitive-Guide/"
       "master/data/retail-data/all/online-retail-dataset.csv")
RAW = Path(__file__).resolve().parents[1] / "data" / "online_retail.csv"

if __name__ == "__main__":
    RAW.parent.mkdir(exist_ok=True)
    if RAW.exists():
        print("Already downloaded")
    else:
        urlretrieve(URL, RAW)
        print("Saved", RAW)
