"""Run every query in sql/ and save each result to results/."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    con = sqlite3.connect(ROOT / "data/shop.db")
    for path in sorted((ROOT / "sql").glob("*.sql")):
        result = pd.read_sql(path.read_text(), con)
        result.to_csv(ROOT / "results" / f"{path.stem}.csv", index=False)
        print(f"{path.stem}: {len(result)} rows")
    con.close()


if __name__ == "__main__":
    main()
