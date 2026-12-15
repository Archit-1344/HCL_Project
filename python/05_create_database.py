
import sqlite3
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "dataset" / "processed" / "helpdesk_tickets_cleaned.csv"
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "helpdesk.db"

DB_DIR.mkdir(parents=True, exist_ok=True)

print("Reading cleaned dataset...")
df = pd.read_csv(CSV_PATH)

# Handle missing dimension values
dimension_columns = {
    "priority": "DIM_PRIORITY",
    "category": "DIM_CATEGORY",
    "status": "DIM_STATUS",
    "assigned_team": "DIM_TEAM",
    "assigned_agent": "DIM_AGENT"
}

for col in dimension_columns:
    df[col] = df[col].fillna("Unknown").astype(str)

df["created_date"] = df["created_date"].fillna("Unknown").astype(str)

# Connect to SQLite
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON;")
cur = conn.cursor()

# Remove old tables so the script can be rerun
cur.executescript("""
DROP TABLE IF EXISTS FACT_TICKETS;
DROP TABLE IF EXISTS DIM_DATE;
DROP TABLE IF EXISTS DIM_PRIORITY;
DROP TABLE IF EXISTS DIM_CATEGORY;
DROP TABLE IF EXISTS DIM_STATUS;
DROP TABLE IF EXISTS DIM_TEAM;
DROP TABLE IF EXISTS DIM_AGENT;

CREATE TABLE DIM_DATE (
    date_key INTEGER PRIMARY KEY,
    full_date TEXT UNIQUE,
    weekday TEXT,
    is_weekend INTEGER
);

CREATE TABLE DIM_PRIORITY (
    priority_key INTEGER PRIMARY KEY AUTOINCREMENT,
    priority_name TEXT UNIQUE
);

CREATE TABLE DIM_CATEGORY (
    category_key INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT UNIQUE
);

CREATE TABLE DIM_STATUS (
    status_key INTEGER PRIMARY KEY AUTOINCREMENT,
    status_name TEXT UNIQUE
);

CREATE TABLE DIM_TEAM (
    team_key INTEGER PRIMARY KEY AUTOINCREMENT,
    team_name TEXT UNIQUE
);

CREATE TABLE DIM_AGENT (
    agent_key INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_name TEXT UNIQUE
);

CREATE TABLE FACT_TICKETS (
    ticket_id TEXT PRIMARY KEY,
    date_key INTEGER,
    priority_key INTEGER,
    category_key INTEGER,
    status_key INTEGER,
    team_key INTEGER,
    agent_key INTEGER,

    created_at TEXT,
    first_response_at TEXT,
    resolved_at TEXT,
    final_resolved_at TEXT,
    closed_at TEXT,

    reopened_count INTEGER,
    is_reopened INTEGER,
    invalid_first_response INTEGER,
    invalid_resolution INTEGER,
    invalid_closure INTEGER,
    data_quality_flag INTEGER,

    calendar_resolution_hours REAL,
    business_resolution_hours REAL,
    sla_target_hours REAL,
    sla_breached INTEGER,

    description TEXT,
    created_on_weekend INTEGER,

    FOREIGN KEY(date_key) REFERENCES DIM_DATE(date_key),
    FOREIGN KEY(priority_key) REFERENCES DIM_PRIORITY(priority_key),
    FOREIGN KEY(category_key) REFERENCES DIM_CATEGORY(category_key),
    FOREIGN KEY(status_key) REFERENCES DIM_STATUS(status_key),
    FOREIGN KEY(team_key) REFERENCES DIM_TEAM(team_key),
    FOREIGN KEY(agent_key) REFERENCES DIM_AGENT(agent_key)
);
""")

# Populate dimension tables
dimension_ids = {}

for column, table in dimension_columns.items():
    name_column = {
        "priority": "priority_name",
        "category": "category_name",
        "status": "status_name",
        "assigned_team": "team_name",
        "assigned_agent": "agent_name"
    }[column]

    values = sorted(df[column].unique().tolist())

    cur.executemany(
        f"INSERT INTO {table} ({name_column}) VALUES (?)",
        [(value,) for value in values]
    )

    key_column = {
        "DIM_PRIORITY": "priority_key",
        "DIM_CATEGORY": "category_key",
        "DIM_STATUS": "status_key",
        "DIM_TEAM": "team_key",
        "DIM_AGENT": "agent_key"
    }[table]

    rows = cur.execute(
        f"SELECT {name_column}, {key_column} FROM {table}"
    ).fetchall()

    dimension_ids[column] = dict(rows)

# Populate date dimension
dates = sorted(df["created_date"].unique().tolist())
date_ids = {}

for date in dates:
    try:
        parsed = pd.to_datetime(date)
        date_key = int(parsed.strftime("%Y%m%d"))
        weekday = parsed.day_name()
        is_weekend = int(parsed.dayofweek >= 5)
    except (ValueError, TypeError):
        date_key = 0
        weekday = "Unknown"
        is_weekend = 0

    if date_key not in date_ids.values():
        cur.execute("""
            INSERT OR IGNORE INTO DIM_DATE
            (date_key, full_date, weekday, is_weekend)
            VALUES (?, ?, ?, ?)
        """, (date_key, date, weekday, is_weekend))

    date_ids[date] = date_key

# Helpers
def safe_bool(value):
    if pd.isna(value):
        return None
    return int(bool(value))

def safe_float(value):
    if pd.isna(value):
        return None
    return float(value)

def safe_int(value):
    if pd.isna(value):
        return None
    return int(value)

# Populate fact table
records = []

for _, row in df.iterrows():
    records.append((
        row["ticket_id"],
        date_ids[row["created_date"]],
        dimension_ids["priority"][row["priority"]],
        dimension_ids["category"][row["category"]],
        dimension_ids["status"][row["status"]],
        dimension_ids["assigned_team"][row["assigned_team"]],
        dimension_ids["assigned_agent"][row["assigned_agent"]],

        *[
            None if pd.isna(row[col]) else str(row[col])
            for col in [
                "created_at", "first_response_at", "resolved_at",
                "final_resolved_at", "closed_at"
            ]
        ],

        safe_int(row["reopened_count"]),
        safe_bool(row["is_reopened"]),
        safe_bool(row["invalid_first_response"]),
        safe_bool(row["invalid_resolution"]),
        safe_bool(row["invalid_closure"]),
        safe_bool(row["data_quality_flag"]),

        safe_float(row["calendar_resolution_hours"]),
        safe_float(row["business_resolution_hours"]),
        safe_float(row["sla_target_hours"]),
        safe_bool(row["sla_breached"]),

        None if pd.isna(row["description"]) else str(row["description"]),
        safe_bool(row["created_on_weekend"])
    ))

cur.executemany("""
    INSERT INTO FACT_TICKETS VALUES (
        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
        ?, ?, ?, ?, ?, ?
    )
""", records)

conn.commit()

# Verification
print("\nDATABASE CREATED SUCCESSFULLY")
print("--------------------------------")
print("Database:", DB_PATH)
print("Tickets loaded:", cur.execute(
    "SELECT COUNT(*) FROM FACT_TICKETS"
).fetchone()[0])

for table in [
    "DIM_DATE", "DIM_PRIORITY", "DIM_CATEGORY",
    "DIM_STATUS", "DIM_TEAM", "DIM_AGENT"
]:
    count = cur.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]
    print(f"{table}: {count} records")

print("Foreign key errors:", cur.execute(
    "PRAGMA foreign_key_check"
).fetchall())

conn.close()
print("\nDatabase setup complete!")
