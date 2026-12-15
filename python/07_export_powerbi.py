
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "helpdesk.db"
OUTPUT_PATH = BASE_DIR / "dataset" / "processed" / "ticket_overview_powerbi.csv"

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql_query(
    "SELECT * FROM VW_TICKET_OVERVIEW",
    conn
)

conn.close()

# Convert Boolean-like columns into consistent 0/1 values
# Preserve NULL values for tickets not eligible for SLA evaluation
df["sla_breached"] = pd.to_numeric(
    df["sla_breached"], errors="coerce"
)

# Reopened flag can safely use 0 for missing values
df["is_reopened"] = (
    pd.to_numeric(df["is_reopened"], errors="coerce")
    .fillna(0)
    .astype(int)
)

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False)

print("POWER BI DATA EXPORT SUCCESSFUL")
print("--------------------------------")
print("Rows exported:", len(df))
print("Columns:", len(df.columns))
print("File:", OUTPUT_PATH)
print("\nAvailable columns:")
print(df.columns.tolist())
