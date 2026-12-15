# Data Quality Report

**Project:** IT Help-Desk Ticket Analysis  
**Generated:** 15 December 2026, 04:36  
**Data source:** Synthetic help-desk ticket dataset

## Record summary

| Check | Result |
|---|---:|
| Total ticket records | 1000 |
| Resolved tickets | 706 |
| Unresolved tickets | 294 |
| Duplicate ticket IDs | 0 |
| Missing creation timestamps | 5 |
| Tickets without resolution timestamp | 294 |

## SLA data completeness

| Check | Result |
|---|---:|
| SLA-eligible tickets | 694 |
| SLA-breached tickets | 152 |
| SLA-compliant tickets | 542 |
| SLA breach percentage | 21.9% |

Unresolved tickets are retained in the dataset. Tickets without an SLA evaluation are represented with a NULL SLA result and excluded from the SLA breach percentage denominator.

## Notes

- The dataset is synthetic and is used for project demonstration and analysis.
- Duplicate ticket IDs are checked in the final analytical view.
- Missing resolution timestamps are expected for unresolved tickets.
- Public holidays are not included in the business-hours SLA calculation.
- The report is generated from the SQLite analytical view.
