
# Import Path so I can locate the cleaned 2021 CSV
from pathlib import Path

# Import pandas so I can run the validation checks
import pandas as pd


# Set the location of the cleaned 2021 data
file_path = Path(
    "Gender_Pay_Gap_Data/processed/pay_gap_clean_2021.csv"
)

# Stop if the cleaned file cannot be found
if not file_path.exists():
    raise FileNotFoundError("The cleaned 2021 CSV could not be found.")

# Load industry codes as text so they are not treated as numbers
df = pd.read_csv(file_path, dtype={"industry_code": "string"})

# Keep a record of any checks that fail
failures = []
total_checks = 0


# Check a condition and report whether it passed
def check(description, condition):
    global total_checks
    total_checks += 1

    if condition:
        print(f"PASS: {description}")
    else:
        print(f"FAIL: {description}")
        failures.append(description)


print("2021 CLEANED DATA VALIDATION")
print("=" * 40)

# Check that the columns appear in the agreed order
expected_columns = [
    "industry_code",
    "industry",
    "year",
    "working_pattern",
    "gap_measure",
    "gap_percent",
    "quality_flag",
]

check(
    "Correct column names and order",
    df.columns.tolist() == expected_columns
)

# Check the total number of rows
check("Total row count is 660", len(df) == 660)

# Check that every row belongs to 2021
check(
    "All rows have year 2021",
    df["year"].eq(2021).all()
)

# Check the three expected working patterns
expected_patterns = {
    "All employees",
    "Full-Time",
    "Part-Time",
}
check(
    "Only the three expected working patterns are present",
    set(df["working_pattern"].unique()) == expected_patterns
)

# Check that each working pattern contains 220 rows
pattern_counts = df["working_pattern"].value_counts()
check(
    "Each working pattern has 220 rows",
    all(
        pattern_counts.get(pattern, 0) == 220
        for pattern in expected_patterns
    )
)

# Check that Median and Mean are the only measures
expected_measures = {"Median", "Mean"}
check(
    "Only Median and Mean measures are present",
    set(df["gap_measure"].unique()) == expected_measures
)

# Check that there are 330 rows for each measure
measure_counts = df["gap_measure"].value_counts()
check(
    "Median and Mean each contain 330 rows",
    measure_counts.get("Median", 0) == 330
    and measure_counts.get("Mean", 0) == 330
)

# Check that pay-gap values are stored as numeric data
check(
    "Pay-gap values are numeric",
    pd.api.types.is_numeric_dtype(df["gap_percent"])
)

# Check that there are no duplicate industry-level records
duplicate_columns = [
    "industry_code",
    "industry",
    "year",
    "working_pattern",
    "gap_measure",
]
check(
    "No duplicate industry-level records",
    df.duplicated(subset=duplicate_columns).sum() == 0
)

# Check that six records have missing industry codes
check(
    "Six records have missing industry codes",
    df["industry_code"].isna().sum() == 6
)

# Check that 118 pay-gap values are missing
check(
    "There are 118 missing pay-gap values",
    df["gap_percent"].isna().sum() == 118
)

# Check that all missing pay-gap values have the ONS x flag
missing_values = df["gap_percent"].isna()
check(
    "All missing pay-gap values have the ONS x flag",
    df.loc[missing_values, "quality_flag"]
    .str.contains("ONS x", na=False)
    .all()
)

# Check that all ONS x flags correspond to missing numeric values
ons_x_flags = df["quality_flag"].str.contains("ONS x", na=False)
check(
    "All ONS x flags correspond to missing numeric values",
    df.loc[ons_x_flags, "gap_percent"].isna().all()
)

# Check that there are 118 ONS x flags
check(
    "There are 118 ONS x flags",
    ons_x_flags.sum() == 118
)

# Check that six records have a missing industry code flag
missing_code_flags = df["quality_flag"].str.contains(
    "Missing industry code",
    na=False
)
check(
    "Six records have a missing industry code flag",
    missing_code_flags.sum() == 6
)

# Check that negative values have been preserved
check(
    "Negative pay-gap values are retained",
    (df["gap_percent"].dropna() < 0).any()
)

# Check that zero values have been preserved
check(
    "Zero pay-gap values are retained",
    (df["gap_percent"] == 0).any()
)

# Check that NOT CLASSIFIED is retained for every group and measure
not_classified = df[df["industry"] == "NOT CLASSIFIED"]
check(
    "NOT CLASSIFIED has six records",
    len(not_classified) == 6
)

# Check that every NOT CLASSIFIED record has a missing-code flag
check(
    "All NOT CLASSIFIED records have a missing-code flag",
    not_classified["quality_flag"]
    .str.contains("Missing industry code", na=False)
    .all()
)

# Check that every NOT CLASSIFIED record has a missing industry code
check(
    "All NOT CLASSIFIED records have a missing industry code",
    not_classified["industry_code"].isna().all()
)

# Print the final result using the actual number of checks run
print("\n" + "=" * 40)
print("Checks run:", total_checks)
print("Checks passed:", total_checks - len(failures))
print("Checks failed:", len(failures))

if failures:
    print("\nChecks needing attention:")
    for failure in failures:
        print("-", failure)
    raise ValueError("The 2021 structural validation needs attention.")

print("\nAll structural and quality checks passed.")
