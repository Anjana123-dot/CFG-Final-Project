
from pathlib import Path
import pandas as pd

# Locate project folders
project_dir = Path(__file__).resolve().parent.parent
processed_dir = project_dir / "Gender_Pay_Gap_Data" / "processed"

# Input files
ashe_file = processed_dir / "industry_gender_pay_gap_2025.csv"
jobs_file = processed_dir / "jobs03_women_share_2025.csv"

# Output files
joined_file = processed_dir / "joined_gender_pay_gap_2025.csv"
unmatched_file = processed_dir / "unmatched_ashe_industries_2025.csv"

# Read the cleaned datasets
ashe = pd.read_csv(ashe_file, dtype={"industry_code": str})
jobs = pd.read_csv(jobs_file, dtype={"sic_division": str})

# Keep ASHE rows with individual two-digit SIC industry codes
ashe["industry_code"] = ashe["industry_code"].str.strip()
ashe_industries = ashe[
    ashe["industry_code"].str.fullmatch(r"\d{2}", na=False)
].copy()

# Standardise SIC codes before matching
ashe_industries["sic_code"] = ashe_industries["industry_code"].str.zfill(2)
jobs["sic_division"] = jobs["sic_division"].str.strip().str.zfill(2)

# Keep the employment-share columns needed for the join
jobs_for_join = jobs[
    ["sic_division", "avg_women_jobs_share_pct", "quarters_available"]
].copy()

# Remove rows without a SIC division code
jobs_for_join = jobs_for_join.dropna(subset=["sic_division"])

# Remove blank codes as well
jobs_for_join["sic_division"] = jobs_for_join["sic_division"].str.strip()
jobs_for_join = jobs_for_join[
    jobs_for_join["sic_division"] != ""
]

# Check whether JOBS03 has duplicate SIC division codes
if jobs_for_join["sic_division"].duplicated().any():
    duplicates = jobs_for_join.loc[
        jobs_for_join["sic_division"].duplicated(keep=False),
        "sic_division"
    ].tolist()
    raise ValueError(f"Duplicate JOBS03 SIC codes found: {duplicates}")

# Join on exact SIC codes only; do not force combined categories to match
joined = ashe_industries.merge(
    jobs_for_join,
    left_on="sic_code",
    right_on="sic_division",
    how="left",
    validate="one_to_one"
)

# Keep a clear record of the source industry and matched employment category
joined = joined.rename(columns={"industry": "ashe_industry"})
joined = joined.drop(columns=["sic_division"])

# Save all ASHE industry rows, including rows with missing pay-gap estimates
joined.to_csv(joined_file, index=False)

# Save ASHE industries without an exact JOBS03 SIC-code match
unmatched = joined[joined["avg_women_jobs_share_pct"].isna()][
    ["ashe_industry", "industry_code", "sic_code"]
].copy()
unmatched.to_csv(unmatched_file, index=False)

# Print validation results
print("Joining completed.")
print(f"ASHE industry rows: {len(ashe_industries)}")
print(f"Rows with a JOBS03 match: {joined['avg_women_jobs_share_pct'].notna().sum()}")
print(f"Rows without a JOBS03 match: {joined['avg_women_jobs_share_pct'].isna().sum()}")
print(f"Duplicate ASHE SIC codes: {joined['sic_code'].duplicated().sum()}")
print(f"Joined dataset saved to: {joined_file}")
print(f"Unmatched industries saved to: {unmatched_file}")
