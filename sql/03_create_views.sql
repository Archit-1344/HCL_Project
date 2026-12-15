
-- View 1: Ticket overview
CREATE VIEW IF NOT EXISTS VW_TICKET_OVERVIEW AS
SELECT
    f.ticket_id,
    f.created_at,
    f.final_resolved_at,
    p.priority_name AS priority,
    c.category_name AS category,
    s.status_name AS status,
    t.team_name AS assigned_team,
    a.agent_name AS assigned_agent,
    f.business_resolution_hours,
    f.calendar_resolution_hours,
    f.sla_target_hours,
    f.sla_breached,
    f.is_reopened
FROM FACT_TICKETS f
LEFT JOIN DIM_PRIORITY p ON f.priority_key = p.priority_key
LEFT JOIN DIM_CATEGORY c ON f.category_key = c.category_key
LEFT JOIN DIM_STATUS s ON f.status_key = s.status_key
LEFT JOIN DIM_TEAM t ON f.team_key = t.team_key
LEFT JOIN DIM_AGENT a ON f.agent_key = a.agent_key;

-- View 2: SLA performance
CREATE VIEW IF NOT EXISTS VW_SLA_PERFORMANCE AS
SELECT
    p.priority_name AS priority,
    COUNT(*) AS eligible_tickets,
    SUM(CASE WHEN f.sla_breached = 1 THEN 1 ELSE 0 END)
        AS breached_tickets,
    ROUND(
        100.0 * SUM(CASE WHEN f.sla_breached = 1 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0), 2
    ) AS breach_percentage
FROM FACT_TICKETS f
JOIN DIM_PRIORITY p ON f.priority_key = p.priority_key
WHERE f.sla_breached IS NOT NULL
  AND f.invalid_resolution = 0
GROUP BY p.priority_name;
