# KPI Definitions

- Total Tickets: count of distinct ticket IDs.
- Resolved Tickets: tickets with a final_resolved_at timestamp.
- Open/Unresolved Tickets: tickets without a final_resolved_at timestamp.
- Calendar Resolution Hours: elapsed clock hours between created_at and final_resolved_at.
- Business Resolution Hours: elapsed time within Monday-Friday, 09:00-17:00 only. Public holidays are not excluded.
- SLA Targets: Critical 4 business hours; High 8; Medium 24; Low 48.
- Resolved-ticket SLA Breach %: breached resolved tickets divided by resolved tickets with a valid SLA calculation.
- Reopened Ticket: reopened_count greater than zero.
- Data-quality flags: missing/invalid creation timestamp or impossible timestamp sequence.

Important: Unknown priority tickets are excluded from SLA calculations. Unresolved tickets are not included in resolved-ticket average resolution time or resolved-ticket SLA breach percentage. An operational SLA measure including overdue unresolved tickets requires an explicit reporting as-of timestamp.
