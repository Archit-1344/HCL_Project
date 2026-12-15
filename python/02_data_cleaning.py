import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset" / "raw" / "helpdesk_tickets_raw.csv"
OUT = ROOT / "dataset" / "processed" / "helpdesk_tickets_cleaned.csv"
QUALITY = ROOT / "reports" / "data_quality_summary.csv"

df = pd.read_csv(RAW)
raw_rows = len(df)
duplicate_rows = int(df.duplicated(subset=["ticket_id"]).sum())

date_cols = ["created_at", "first_response_at", "resolved_at",
             "final_resolved_at", "closed_at"]
for col in date_cols:
    df[col] = pd.to_datetime(df[col], errors="coerce")

# Keep one record per ticket. For this generated dataset duplicates are repeated rows.
df = df.drop_duplicates(subset=["ticket_id"], keep="first").copy()

# Standardize categorical values without inventing missing priorities.
for col in ["priority", "category", "status", "assigned_team", "assigned_agent"]:
    df[col] = df[col].astype("string").str.strip()

df["priority"] = df["priority"].str.title()
df["category"] = df["category"].fillna("Unknown")
df["priority"] = df["priority"].fillna("Unknown")
df["reopened_count"] = pd.to_numeric(df["reopened_count"], errors="coerce").fillna(0).clip(lower=0).astype(int)
df["is_reopened"] = df["reopened_count"] > 0

# Flag impossible timestamp sequences; do not silently fix them.
df["invalid_first_response"] = (
    df["first_response_at"].notna() & df["created_at"].notna() &
    (df["first_response_at"] < df["created_at"])
)
df["invalid_resolution"] = (
    df["final_resolved_at"].notna() & df["created_at"].notna() &
    (df["final_resolved_at"] < df["created_at"])
)
df["invalid_closure"] = (
    df["closed_at"].notna() & df["final_resolved_at"].notna() &
    (df["closed_at"] < df["final_resolved_at"])
)
df["data_quality_flag"] = (
    df["created_at"].isna() | df["invalid_first_response"] |
    df["invalid_resolution"] | df["invalid_closure"]
)

# Calendar elapsed time
df["calendar_resolution_hours"] = (
    (df["final_resolved_at"] - df["created_at"]).dt.total_seconds() / 3600
)
df.loc[df["calendar_resolution_hours"] < 0, "calendar_resolution_hours"] = np.nan

# Business time: Monday-Friday, 09:00-17:00, no public-holiday calendar.
def business_hours_between(start, end):
    if pd.isna(start) or pd.isna(end) or end < start:
        return np.nan
    total = 0.0
    day = start.normalize()
    while day <= end.normalize():
        if day.weekday() < 5:
            opening = day + pd.Timedelta(hours=9)
            closing = day + pd.Timedelta(hours=17)
            left = max(start, opening)
            right = min(end, closing)
            if right > left:
                total += (right-left).total_seconds()/3600
        day += pd.Timedelta(days=1)
    return round(total, 2)

df["business_resolution_hours"] = df.apply(
    lambda r: business_hours_between(r["created_at"], r["final_resolved_at"]), axis=1
)

sla = {"Critical": 4, "High": 8, "Medium": 24, "Low": 48}
df["sla_target_hours"] = df["priority"].map(sla)

# Resolved-ticket SLA status; unresolved tickets remain pending for a later as-of calculation.
df["sla_breached"] = pd.Series(pd.NA, index=df.index, dtype="boolean")
eligible = (
    df["final_resolved_at"].notna() &
    df["business_resolution_hours"].notna() &
    df["sla_target_hours"].notna() &
    (~df["data_quality_flag"])
)
df.loc[eligible, "sla_breached"] = (
    df.loc[eligible, "business_resolution_hours"] >
    df.loc[eligible, "sla_target_hours"]
)

df["created_date"] = df["created_at"].dt.date
df["created_weekday"] = df["created_at"].dt.day_name()
df["created_on_weekend"] = df["created_at"].dt.day_of_week >= 5

df.to_csv(OUT, index=False)

quality = pd.DataFrame([
    ["Raw rows", raw_rows],
    ["Unique tickets after deduplication", len(df)],
    ["Duplicate rows removed", duplicate_rows],
    ["Missing/invalid created timestamps", int(df["created_at"].isna().sum())],
    ["Missing categories assigned Unknown", int((df["category"]=="Unknown").sum())],
    ["Missing priorities assigned Unknown", int((df["priority"]=="Unknown").sum())],
    ["Reopened tickets", int(df["is_reopened"].sum())],
    ["Unresolved tickets", int(df["final_resolved_at"].isna().sum())],
    ["Flagged data-quality records", int(df["data_quality_flag"].sum())],
], columns=["metric","value"])
quality.to_csv(QUALITY, index=False)
print(f"Cleaned dataset saved: {OUT}")
print(quality.to_string(index=False))
