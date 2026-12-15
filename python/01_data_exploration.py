import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT/"dataset/raw/helpdesk_tickets_raw.csv")
print("Shape:", df.shape)
print("\nMissing values:\n", df.isna().sum())
print("\nDuplicate ticket IDs:", df["ticket_id"].duplicated().sum())
for col in ["priority","category","status","assigned_team"]:
    print(f"\n{col}:\n", df[col].value_counts(dropna=False))
