
import sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent

required_files = [
    "README.md",
    "requirements.txt",
    "database/helpdesk.db",
    "dataset/raw/helpdesk_tickets_raw.csv",
    "dataset/processed/helpdesk_tickets_cleaned.csv",
    "dataset/processed/ticket_overview_powerbi.csv",
    "dataset/validation/validation_20_tickets.csv",
    "dataset/validation/validation_results.csv",
    "python/02_data_cleaning.py",
    "python/05_create_database.py",
    "python/07_export_powerbi.py",
    "python/08_generate_documentation.py",
    "sql/01_create_tables.sql",
    "sql/02_analysis_queries.sql",
    "sql/03_create_views.sql",
    "documentation/problem_statement.md",
    "documentation/kpi_definitions.md",
    "documentation/data_quality_report.md",
    "documentation/insights_summary.md",
    "documentation/star_schema.md",
    "powerbi/IT_Helpdesk_Analytics.pbix"
]

print("=" * 55)
print("IT HELP-DESK PROJECT: FINAL VERIFICATION")
print("=" * 55)

missing = []

for item in required_files:
    exists = (BASE / item).is_file()
    print(f"[{'PASS' if exists else 'MISSING'}] {item}")
    if not exists:
        missing.append(item)

print("\nDATABASE CHECKS")
print("-" * 55)

db = sqlite3.connect(BASE / "database/helpdesk.db")
db.row_factory = sqlite3.Row

integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
print("Database integrity:", integrity)

foreign_keys = db.execute("PRAGMA foreign_key_check").fetchall()
print("Foreign key errors:", len(foreign_keys))

ticket_count = db.execute(
    "SELECT COUNT(*) FROM FACT_TICKETS"
).fetchone()[0]

eligible, breached = db.execute("""
    SELECT COUNT(sla_breached),
           SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END)
    FROM FACT_TICKETS
""").fetchone()

views = db.execute("""
    SELECT name FROM sqlite_master
    WHERE type = 'view'
""").fetchall()

print("Ticket records:", ticket_count)
print("SLA eligible:", eligible)
print("SLA breached:", breached)
print("SLA breach rate:", round(breached / eligible * 100, 2), "%")
print("Views:", [v["name"] for v in views])

print("\nSQL ANALYSIS QUERY CHECK")
print("-" * 55)

sql_file = BASE / "sql/02_analysis_queries.sql"
sql_text = sql_file.read_text(encoding="utf-8")

sql_text = "\n".join(
    line for line in sql_text.splitlines()
    if not line.strip().startswith("--")
)

statements = [
    s.strip() for s in sql_text.split(";") if s.strip()
]

passed_queries = 0
failed_queries = 0

for index, statement in enumerate(statements, start=1):
    try:
        db.execute(statement).fetchall()
        passed_queries += 1
        print(f"[PASS] Analysis query {index}")
    except Exception as error:
        failed_queries += 1
        print(f"[FAIL] Query {index}: {error}")

db.close()

print("\nVALIDATION SAMPLE CHECK")
print("-" * 55)

validation_path = BASE / "dataset/validation/validation_20_tickets.csv"

if validation_path.exists():
    sample = pd.read_csv(validation_path)
    print("Validation sample rows:", len(sample))
    print("Expected sample rows: 20")
else:
    print("Validation sample missing")

print("\nFINAL RESULT")
print("=" * 55)

if (
    not missing
    and integrity == "ok"
    and not foreign_keys
    and ticket_count == 1000
    and failed_queries == 0
    and len(views) >= 2
):
    print("PROJECT STRUCTURE AND DATABASE CHECKS PASSED")
else:
    print("SOME CHECKS NEED ATTENTION")
    if missing:
        print("Missing files:", missing)
    if failed_queries:
        print("Failed SQL queries:", failed_queries)

print("Remember: the 20-ticket sample still needs independent")
print("resolution-time verification if required by your rubric.")
print("=" * 55)
