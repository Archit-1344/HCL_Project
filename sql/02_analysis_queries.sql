
-- IT Help-Desk Ticket Analysis
-- Database: SQLite

-- 1. Total tickets
SELECT COUNT(*) AS total_tickets
FROM FACT_TICKETS;

-- 2. Tickets by priority
SELECT
    p.priority_name AS priority,
    COUNT(*) AS total_tickets
FROM FACT_TICKETS f
JOIN DIM_PRIORITY p ON f.priority_key = p.priority_key
GROUP BY p.priority_name
ORDER BY total_tickets DESC;

-- 3. Tickets by category
SELECT
    c.category_name AS category,
    COUNT(*) AS total_tickets
FROM FACT_TICKETS f
JOIN DIM_CATEGORY c ON f.category_key = c.category_key
GROUP BY c.category_name
ORDER BY total_tickets DESC;

-- 4. Tickets by status
SELECT
    s.status_name AS status,
    COUNT(*) AS total_tickets
FROM FACT_TICKETS f
JOIN DIM_STATUS s ON f.status_key = s.status_key
GROUP BY s.status_name
ORDER BY total_tickets DESC;

-- 5. Average resolution time
SELECT
    ROUND(AVG(calendar_resolution_hours), 2)
        AS avg_calendar_resolution_hours,
    ROUND(AVG(business_resolution_hours), 2)
        AS avg_business_resolution_hours
FROM FACT_TICKETS
WHERE final_resolved_at IS NOT NULL
  AND invalid_resolution = 0;

-- 6. SLA breach percentage
SELECT
    COUNT(*) AS eligible_tickets,
    SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END)
        AS breached_tickets,
    ROUND(
        100.0 * SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0), 2
    ) AS sla_breach_percentage
FROM FACT_TICKETS
WHERE sla_breached IS NOT NULL
  AND invalid_resolution = 0;

-- 7. SLA performance by priority
SELECT
    p.priority_name,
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
GROUP BY p.priority_name
ORDER BY breach_percentage DESC;

-- 8. Reopened tickets
SELECT
    COUNT(*) AS reopened_tickets,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF((SELECT COUNT(*) FROM FACT_TICKETS), 0), 2
    ) AS reopened_percentage
FROM FACT_TICKETS
WHERE is_reopened = 1;

-- 9. Weekend ticket volume
SELECT
    d.is_weekend,
    COUNT(*) AS ticket_count
FROM FACT_TICKETS f
JOIN DIM_DATE d ON f.date_key = d.date_key
GROUP BY d.is_weekend;

-- 10. Team performance
SELECT
    t.team_name,
    COUNT(*) AS total_tickets,
    ROUND(AVG(f.business_resolution_hours), 2)
        AS avg_business_resolution_hours
FROM FACT_TICKETS f
JOIN DIM_TEAM t ON f.team_key = t.team_key
WHERE f.final_resolved_at IS NOT NULL
  AND f.invalid_resolution = 0
GROUP BY t.team_name
ORDER BY avg_business_resolution_hours;

-- 11. Tickets with data-quality issues
SELECT
    COUNT(*) AS tickets_with_quality_issues
FROM FACT_TICKETS
WHERE data_quality_flag = 1;

-- 12. Unresolved tickets
SELECT
    COUNT(*) AS unresolved_tickets
FROM FACT_TICKETS
WHERE final_resolved_at IS NULL;
