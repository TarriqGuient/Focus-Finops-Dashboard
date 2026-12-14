"""Load the normalized FOCUS Parquet/CSV into DuckDB for SQL analysis.

Usage:
    python src/load_to_duckdb.py
Creates data/focus.duckdb with table `focus`.
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
FOCUS_CSV = ROOT / "data" / "focus" / "focus-sample.csv"
FOCUS_PARQUET = ROOT / "data" / "focus" / "focus-sample.parquet"
DB_PATH = ROOT / "data" / "focus.duckdb"


def main() -> None:
    source = FOCUS_PARQUET if FOCUS_PARQUET.exists() else FOCUS_CSV
    if not source.exists():
        raise SystemExit(f"Run src/focus_normalizer.py first — {FOCUS_CSV} not found.")
    con = duckdb.connect(str(DB_PATH))
    con.execute("DROP TABLE IF EXISTS focus")
    con.execute(f"CREATE TABLE focus AS SELECT * FROM read_csv_auto('{FOCUS_CSV}') " if source == FOCUS_CSV else f"CREATE TABLE focus AS SELECT * FROM read_parquet('{FOCUS_PARQUET}')")
    rows = con.execute("SELECT COUNT(*), ROUND(SUM(BilledCost), 2) FROM focus").fetchone()
    print(f"Loaded focus: {rows[0]} rows, total BilledCost ${rows[1]:,.2f} -> {DB_PATH}")
    con.close()


if __name__ == "__main__":
    main()
