
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "helpdesk.db"
SQL_DIR = BASE_DIR / "sql"

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

for filename in [
    "03_create_views.sql"
]:
    sql_path = SQL_DIR / filename
    print(f"Executing {filename}...")

    sql = sql_path.read_text(encoding="utf-8")
    conn.executescript(sql)

conn.commit()

print("\nSQL views created successfully!")

for view in ["VW_TICKET_OVERVIEW", "VW_SLA_PERFORMANCE"]:
    result = conn.execute(
        f"SELECT COUNT(*) FROM {view}"
    ).fetchone()[0]
    print(f"{view}: {result} rows")

conn.close()
