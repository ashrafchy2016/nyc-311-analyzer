import sqlite3
import pandas as pd

CSV_PATH = "data/311_data.csv"
DB_PATH = "nyc311.db"
TABLE = "complaints"

KEEP_COLS = [
    "Unique Key",
    "Created Date",
    "Closed Date",
    "Agency",
    "Problem (formerly Complaint Type)",
    "Borough",
]

RENAME = {
    "Unique Key": "unique_key",
    "Created Date": "created_date",
    "Closed Date": "closed_date",
    "Agency": "agency",
    "Problem (formerly Complaint Type)": "complaint_type",
    "Borough": "borough",
}

# Stream the CSV in 100k-row chunks so we never hold the whole file in memory.
conn = sqlite3.connect(DB_PATH)
reader = pd.read_csv(CSV_PATH, usecols=KEEP_COLS, chunksize=100_000, low_memory=False)

for i, chunk in enumerate(reader):
    chunk = chunk.rename(columns=RENAME)
    # errors='coerce' turns unparseable dates into NaT instead of raising.
    chunk["created_date"] = pd.to_datetime(chunk["created_date"], errors="coerce")
    chunk["closed_date"] = pd.to_datetime(chunk["closed_date"], errors="coerce")

    # First chunk replaces any existing table; later chunks append.
    mode = "replace" if i == 0 else "append"
    chunk.to_sql(TABLE, conn, if_exists=mode, index=False)
    print(f"  loaded chunk {i + 1} ({len(chunk):,} rows)")

# Summary: row count, sample, and column list straight from SQLite.
total = conn.execute(f"SELECT COUNT(*) FROM {TABLE}").fetchone()[0]
print(f"\nTotal rows: {total:,}")

print("\nFirst 5 rows:")
print(pd.read_sql(f"SELECT * FROM {TABLE} LIMIT 5", conn).to_string(index=False))

cols = [row[1] for row in conn.execute(f"PRAGMA table_info({TABLE})").fetchall()]
print(f"\nColumns in '{TABLE}': {cols}")

conn.close()
