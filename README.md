# IT Help-Desk Ticket Analysis

A data analytics project combining Python, Oracle SQL, and Power BI to analyze IT support ticket resolution and SLA performance.

## Quick start
1. Create a Python environment and install `requirements.txt`.
2. Run `python python/01_data_exploration.py`.
3. Run `python python/02_data_cleaning.py`.
4. Run `python python/04_validation.py`.
5. Execute SQL scripts in `sql/` in Oracle SQL Developer after loading the processed CSV and populating dimension/fact tables.
6. Connect Power BI to Oracle and build the dashboard using the views and measures.

## Dataset
A synthetic dataset of 1,000 unique help-desk tickets plus 10 duplicate rows, with deliberate missing values and invalid timestamps for data-quality practice.

## SLA assumptions
Monday-Friday, 09:00-17:00; Critical 4h, High 8h, Medium 24h, Low 48h. Public holidays are not excluded.
