
import sqlite3
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "database" / "helpdesk.db"
DOCS = BASE / "documentation"
REPORTS = BASE / "reports"

DOCS.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

def one(query):
    return cur.execute(query).fetchone()[0]

def rows(query):
    return cur.execute(query).fetchall()

# Core metrics
total = one("SELECT COUNT(*) FROM VW_TICKET_OVERVIEW")
resolved = one("""
    SELECT COUNT(*) FROM VW_TICKET_OVERVIEW
    WHERE final_resolved_at IS NOT NULL
""")
unresolved = total - resolved
eligible = one("""
    SELECT COUNT(*) FROM VW_TICKET_OVERVIEW
    WHERE sla_breached IS NOT NULL
""")
breached = one("""
    SELECT COUNT(*) FROM VW_TICKET_OVERVIEW
    WHERE sla_breached = 1
""")
compliant = eligible - breached
reopened = one("""
    SELECT COUNT(*) FROM VW_TICKET_OVERVIEW
    WHERE is_reopened = 1
""")
avg_hours = cur.execute("""
    SELECT ROUND(AVG(business_resolution_hours), 2)
    FROM VW_TICKET_OVERVIEW
""").fetchone()[0]

breach_pct = round((breached / eligible) * 100, 2) if eligible else 0

# Distribution summaries
priority_rows = rows("""
    SELECT priority, COUNT(*) AS tickets
    FROM VW_TICKET_OVERVIEW
    GROUP BY priority ORDER BY tickets DESC
""")

category_rows = rows("""
    SELECT category, COUNT(*) AS tickets
    FROM VW_TICKET_OVERVIEW
    GROUP BY category ORDER BY tickets DESC
""")

sla_rows = rows("""
    SELECT priority,
           COUNT(*) AS eligible,
           SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS breached,
           ROUND(100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END)
                 / NULLIF(COUNT(sla_breached), 0), 2) AS breach_pct
    FROM VW_TICKET_OVERVIEW
    WHERE sla_breached IS NOT NULL
    GROUP BY priority
    ORDER BY breach_pct DESC
""")

# Data quality checks
duplicate_ids = one("""
    SELECT COUNT(*) FROM (
        SELECT ticket_id
        FROM VW_TICKET_OVERVIEW
        GROUP BY ticket_id
        HAVING COUNT(*) > 1
    )
""")

missing_created = one("""
    SELECT COUNT(*) FROM VW_TICKET_OVERVIEW
    WHERE created_at IS NULL
""")

missing_resolved = unresolved

# Data quality report
quality = f"""# Data Quality Report

**Project:** IT Help-Desk Ticket Analysis  
**Generated:** {datetime.now().strftime("%d %B %Y, %H:%M")}  
**Data source:** Synthetic help-desk ticket dataset

## Record summary

| Check | Result |
|---|---:|
| Total ticket records | {total} |
| Resolved tickets | {resolved} |
| Unresolved tickets | {unresolved} |
| Duplicate ticket IDs | {duplicate_ids} |
| Missing creation timestamps | {missing_created} |
| Tickets without resolution timestamp | {missing_resolved} |

## SLA data completeness

| Check | Result |
|---|---:|
| SLA-eligible tickets | {eligible} |
| SLA-breached tickets | {breached} |
| SLA-compliant tickets | {compliant} |
| SLA breach percentage | {breach_pct}% |

Unresolved tickets are retained in the dataset. Tickets without an SLA evaluation are represented with a NULL SLA result and excluded from the SLA breach percentage denominator.

## Notes

- The dataset is synthetic and is used for project demonstration and analysis.
- Duplicate ticket IDs are checked in the final analytical view.
- Missing resolution timestamps are expected for unresolved tickets.
- Public holidays are not included in the business-hours SLA calculation.
- The report is generated from the SQLite analytical view.
"""

(DOCS / "data_quality_report.md").write_text(quality, encoding="utf-8")

# Insights summary
priority_text = "\n".join(
    f"- {r['priority']}: {r['tickets']} tickets" for r in priority_rows
)
category_text = "\n".join(
    f"- {r['category']}: {r['tickets']} tickets" for r in category_rows
)
sla_text = "\n".join(
    f"- {r['priority']}: {r['breached']} breached out of "
    f"{r['eligible']} eligible ({r['breach_pct']}%)"
    for r in sla_rows
)

insights = f"""# IT Help-Desk Ticket Analysis — Insights Summary

**Generated:** {datetime.now().strftime("%d %B %Y")}  
**Dataset:** Synthetic help-desk ticket dataset

## Overall performance

- Total tickets: **{total}**
- Resolved tickets: **{resolved}**
- Unresolved tickets: **{unresolved}**
- Average business resolution time: **{avg_hours} hours**
- Reopened tickets: **{reopened}**
- SLA-eligible tickets: **{eligible}**
- SLA breaches: **{breached} ({breach_pct}%)**

## Tickets by priority

{priority_text}

## Tickets by category

{category_text}

## SLA performance by priority

{sla_text}

## Key observations

- The overall SLA breach rate is **{breach_pct}%** among SLA-eligible tickets.
- There are **{unresolved} unresolved tickets**, which should be monitored separately from completed-ticket resolution averages.
- The priority-level SLA breakdown helps identify where service performance needs attention.
- Reopened tickets are tracked as a separate operational indicator.

## Recommendations

1. Investigate causes of SLA breaches in the highest-breach priority groups.
2. Monitor unresolved ticket ageing and escalation.
3. Review recurring ticket categories to identify opportunities for preventive maintenance.
4. Track reopened tickets to identify possible first-time-resolution issues.

## Interpretation note

These findings describe the supplied synthetic dataset. They should not be interpreted as actual operational performance from a live help-desk system.
"""

(DOCS / "insights_summary.md").write_text(insights, encoding="utf-8")

# Generate star-schema diagram from actual SQLite table structure
tables = [
    "FACT_TICKETS",
    "DIM_DATE",
    "DIM_PRIORITY",
    "DIM_CATEGORY",
    "DIM_STATUS",
    "DIM_TEAM",
    "DIM_AGENT"
]

diagram = """# Database Star Schema

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_TICKETS : date
    DIM_PRIORITY ||--o{ FACT_TICKETS : priority
    DIM_CATEGORY ||--o{ FACT_TICKETS : category
    DIM_STATUS ||--o{ FACT_TICKETS : status
    DIM_TEAM ||--o{ FACT_TICKETS : team
    DIM_AGENT ||--o{ FACT_TICKETS : agent

    FACT_TICKETS {
        integer ticket_id
        integer date_key
        integer priority_key
        integer category_key
        integer status_key
        integer team_key
        integer agent_key
        real business_resolution_hours
        real calendar_resolution_hours
        integer sla_breached
    }
    DIM_DATE {
        integer date_key
    }
    DIM_PRIORITY {
        integer priority_key
    }
    DIM_CATEGORY {
        integer category_key
    }
    DIM_STATUS {
        integer status_key
    }
    DIM_TEAM {
        integer team_key
    }
    DIM_AGENT {
        integer agent_key
    }
```

## Tables

- **FACT_TICKETS:** Stores ticket-level records and measurable performance values.
- **DIM_DATE:** Date attributes for time-based analysis.
- **DIM_PRIORITY:** Ticket priority classifications.
- **DIM_CATEGORY:** Ticket issue categories.
- **DIM_STATUS:** Ticket lifecycle statuses.
- **DIM_TEAM:** Assigned support teams.
- **DIM_AGENT:** Assigned support agents.

The diagram is a conceptual overview of the dimensional model. The SQLite database is the implementation source of truth.
"""

(DOCS / "star_schema.md").write_text(diagram, encoding="utf-8")

conn.close()

print("DOCUMENTATION GENERATED SUCCESSFULLY")
print("------------------------------------")
print("Data quality report :", DOCS / "data_quality_report.md")
print("Insights summary    :", DOCS / "insights_summary.md")
print("Star schema diagram :", DOCS / "star_schema.md")
print("Total tickets       :", total)
print("SLA breach rate     :", str(breach_pct) + "%")
