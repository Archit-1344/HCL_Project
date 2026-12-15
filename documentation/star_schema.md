# Database Star Schema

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
