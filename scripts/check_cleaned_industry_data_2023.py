
from pathlib import Path
import pandas as pd

# Find the cleaned 2023 CSV
project_folder = Path(__file__).resolve().parent.parent
csv_file = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "processed"
    / "pay_gap_clean_2023.csv"
)

if not csv_file.exists():
    raise FileNotFoundError(f"Cleaned CSV not found: {csv_file}")

df = pd.read_csv(csv_file)

print("=" * 70)
print("2023 CLEANED INDUSTRY DATA: STRUCTURAL AND QUALITY CHECKS")
print("=" * 70)

# Check that all expected columns are present in the correct order
expected_columns = [
    "industry",
    "industry_code",
    "working_pattern",
    "year",
    "measure",
    "pay_gap",
    "quality_flag",
    "ons_x_marker",
]

checks = {}

checks["Correct columns and order"] = list(df.columns) == expected_columns
checks["Correct total row count (660)"] = len(df) == 660
checks["All records are for 2023"] = df["year"].eq(2023).all()
checks["No missing industry names"] = (
    df["industry"].notna() & df["industry"].str.strip().ne("")
).all()
checks["No missing working patterns"] = df["working_pattern"].notna().all()
checks["No missing measures"] = df["measure"].notna().all()
checks["No missing quality flags"] = df["quality_flag"].notna().all()
checks["No missing marker flags"] = df["ons_x_marker"].notna().all()

# Check the expected working patterns and measures
checks["Only the three expected working patterns"] = (
    set(df["working_pattern"].unique()) == {"All", "Full-Time", "Part-Time"}
)
checks["Only Median and Mean measures"] = (
    set(df["measure"].unique()) == {"Median", "Mean"}
)

checks["220 records per working pattern"] = (
    df.groupby("working_pattern").size().eq(220).all()
)
checks["330 records per measure"] = (
    df.groupby("measure").size().eq(330).all()
)

# Check the number of industries in each working pattern
industry_counts = df.groupby("working_pattern")["industry"].nunique()
checks["110 industries per working pattern"] = industry_counts.eq(110).all()

# Check that pay-gap values are numeric where present
checks["Pay-gap values are numeric or missing"] = (
    pd.to_numeric(df["pay_gap"], errors="coerce").notna()
    | df["pay_gap"].isna()
).all()

# Check that ONS x markers are correctly represented
checks["Exactly 89 ONS x markers"] = df["ons_x_marker"].sum() == 89
checks["Exactly 89 missing numeric values"] = df["pay_gap"].isna().sum() == 89
checks["Every x marker has a missing numeric value"] = (
    df.loc[df["ons_x_marker"], "pay_gap"].isna().all()
)
checks["Every missing numeric value has an x marker"] = (
    df.loc[df["pay_gap"].isna(), "ons_x_marker"].all()
)

# Check that the quality flags match the data
checks["All x markers have the correct quality flag"] = (
    df.loc[df["ons_x_marker"], "quality_flag"]
    .eq("Unreliable/unavailable (ONS x)")
    .all()
)
checks["No ordinary Missing quality flags"] = not (
    df["quality_flag"] == "Missing"
).any()

# NOT CLASSIFIED should be retained, even though its industry code is blank
not_classified = df["industry"].eq("NOT CLASSIFIED")
checks["Six NOT CLASSIFIED records retained"] = not_classified.sum() == 6
checks["Only NOT CLASSIFIED has a missing industry code"] = (
    df.loc[df["industry_code"].isna(), "industry"].eq("NOT CLASSIFIED").all()
    and df["industry_code"].isna().sum() == 6
)
checks["Five valid NOT CLASSIFIED records flagged for code review"] = (
    df.loc[
        not_classified & ~df["ons_x_marker"], "quality_flag"
    ].eq("Published; review industry code").sum() == 5
)

# Each industry should have one record for each pattern and measure
duplicate_keys = ["industry", "working_pattern", "measure", "year"]
checks["No duplicate industry records"] = not df.duplicated(
    subset=duplicate_keys
).any()

# Check the known negative and zero values
checks["115 negative pay-gap values"] = (df["pay_gap"] < 0).sum() == 115
checks["Six zero pay-gap values"] = (df["pay_gap"] == 0).sum() == 6

# Print every check so any problems are easy to spot
for description, passed in checks.items():
    result = "PASS" if passed else "FAIL"
    print(f"{result}: {description}")

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print(f"Total records: {len(df)}")
print(f"Distinct industries: {df['industry'].nunique()}")
print(f"ONS x markers: {df['ons_x_marker'].sum()}")
print(f"Missing numeric values: {df['pay_gap'].isna().sum()}")
print(f"Negative values: {(df['pay_gap'] < 0).sum()}")
print(f"Zero values: {(df['pay_gap'] == 0).sum()}")
print(f"Checks passed: {sum(checks.values())}/{len(checks)}")

if all(checks.values()):
    print("\nAll structural and quality checks passed.")
else:
    print("\nSome checks failed. Review the results before continuing.")
