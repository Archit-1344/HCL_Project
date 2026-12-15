
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import timedelta

ROOT = Path(__file__).resolve().parents[1]

cleaned = pd.read_csv(
    ROOT / "dataset/processed/helpdesk_tickets_cleaned.csv"
)

# Read only the 20 ticket IDs, then retrieve their complete records
sample_ids = pd.read_csv(
    ROOT / "dataset/validation/validation_20_tickets.csv",
    usecols=["ticket_id"]
)

sample = sample_ids.merge(
    cleaned,
    on="ticket_id",
    how="left",
    validate="one_to_one"
)

sample["created_at"] = pd.to_datetime(sample["created_at"])
sample["final_resolved_at"] = pd.to_datetime(
    sample["final_resolved_at"]
)

def calculate_calendar_hours(start, end):
    if pd.isna(start) or pd.isna(end):
        return np.nan
    return (end - start).total_seconds() / 3600

def calculate_business_hours(start, end):
    if pd.isna(start) or pd.isna(end):
        return np.nan

    total = 0.0
    current = start

    while current < end:
        if current.weekday() < 5:
            day_start = current.replace(
                hour=9, minute=0, second=0, microsecond=0
            )
            day_end = current.replace(
                hour=17, minute=0, second=0, microsecond=0
            )

            interval_start = max(current, day_start)
            interval_end = min(end, day_end)

            if interval_end > interval_start:
                total += (
                    interval_end - interval_start
                ).total_seconds() / 3600

        current = current.replace(
            hour=0, minute=0, second=0, microsecond=0
        ) + timedelta(days=1)

    return round(total, 2)

sample["calculated_calendar_hours"] = sample.apply(
    lambda r: calculate_calendar_hours(
        r["created_at"], r["final_resolved_at"]
    ), axis=1
)

sample["calculated_business_hours"] = sample.apply(
    lambda r: calculate_business_hours(
        r["created_at"], r["final_resolved_at"]
    ), axis=1
)

def matches(calculated, expected):
    if pd.isna(calculated) and pd.isna(expected):
        return True
    if pd.isna(calculated) or pd.isna(expected):
        return False
    return np.isclose(calculated, expected, atol=0.01)

sample["calendar_match"] = sample.apply(
    lambda r: matches(
        r["calculated_calendar_hours"],
        r["calendar_resolution_hours"]
    ), axis=1
)

sample["business_match"] = sample.apply(
    lambda r: matches(
        r["calculated_business_hours"],
        r["business_resolution_hours"]
    ), axis=1
)

sample["verification_status"] = (
    sample["calendar_match"] & sample["business_match"]
).map({True: "PASS", False: "FAIL"})

columns = [
    "ticket_id",
    "calendar_resolution_hours",
    "calculated_calendar_hours",
    "business_resolution_hours",
    "calculated_business_hours",
    "calendar_match",
    "business_match",
    "verification_status"
]

results = sample[columns]

out = ROOT / "dataset/validation/validation_results.csv"
results.to_csv(out, index=False)

print(results.to_string(index=False))
print("\nVerification summary:")
print(results["verification_status"].value_counts())
print(f"\nResults saved to: {out}")
