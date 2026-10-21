from pathlib import Path
import pandas as pd

# Find the cleaned 2022 CSV
project_folder = Path(__file__).resolve().parent.parent
input_file = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "processed"
    / "pay_gap_clean_2022.csv"
)

if not input_file.exists():
    raise FileNotFoundError(f"Cleaned CSV not found: {input_file}")

df = pd.read_csv(input_file)

checks = []


def record_check(name, passed, details):
    # Keep the result and explanation for each check
    checks.append(
        {
            "check": name,
            "result": "PASS" if passed else "FAIL",
            "details": details,
        }
    )


print("=" * 70)
print("STRUCTURAL AND QUALITY CHECKS: CLEANED 2022 DATA")
print("=" * 70)
print(f"File: {input_file.name}")
print(f"Rows loaded: {len(df)}")
print(f"Columns loaded: {len(df.columns)}")

# Check the columns and their order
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

record_check(
    "Column names and order",
    df.columns.tolist() == expected_columns,
    f"Found {len(df.columns)} columns; expected {len(expected_columns)}.",
)

# Check the total number of rows
record_check(
    "Expected row count",
    len(df) == 660,
    f"Found {len(df)} rows; expected 660.",
)

# Check the year
record_check(
    "Year consistency",
    df["year"].eq(2022).all(),
    f"Years found: {sorted(df['year'].dropna().unique().tolist())}",
)

# Check the working patterns and measures
expected_patterns = {"All employees", "Full-Time", "Part-Time"}
expected_measures = {"Median", "Mean"}

actual_patterns = set(df["working_pattern"].dropna().unique())
actual_measures = set(df["measure"].dropna().unique())

record_check(
    "Working patterns",
    actual_patterns == expected_patterns,
    f"Found: {sorted(actual_patterns)}",
)

record_check(
    "Measures",
    actual_measures == expected_measures,
    f"Found: {sorted(actual_measures)}",
)

# Check the number of rows in each working-pattern and measure group
group_counts = df.groupby(
    ["working_pattern", "measure"],
    dropna=False,
).size()

expected_groups = {
    (pattern, measure): 110
    for pattern in expected_patterns
    for measure in expected_measures
}

groups_correct = (
    len(group_counts) == len(expected_groups)
    and all(
        group_counts.get(group, 0) == expected_count
        for group, expected_count in expected_groups.items()
    )
)

record_check(
    "Rows per working pattern and measure",
    groups_correct,
    "; ".join(
        f"{pattern} / {measure}: "
        f"{group_counts.get((pattern, measure), 0)}"
        for pattern, measure in sorted(expected_groups)
    ),
)

# Check missing values in the main columns
required_columns = [
    "industry",
    "working_pattern",
    "year",
    "measure",
    "quality_flag",
    "ons_x_marker",
]

missing_required = int(df[required_columns].isna().sum().sum())

record_check(
    "Required fields are not missing",
    missing_required == 0,
    f"Missing required field values: {missing_required}.",
)

record_check(
    "Industry names are not blank",
    df["industry"].astype("string").str.strip().ne("").all(),
    f"Blank industry names: "
    f"{int(df['industry'].astype('string').str.strip().eq('').sum())}.",
)

# Check that pay-gap values are numeric
original_pay_gap = df["pay_gap"].copy()
numeric_pay_gap = pd.to_numeric(original_pay_gap, errors="coerce")

non_numeric_values = int(
    (original_pay_gap.notna() & numeric_pay_gap.isna()).sum()
)

record_check(
    "Pay-gap values are numeric or missing",
    non_numeric_values == 0,
    f"Non-numeric pay-gap values: {non_numeric_values}.",
)

df["pay_gap"] = numeric_pay_gap

# Check the ONS x markers against missing values
marker_text = df["ons_x_marker"].astype("string").str.lower()
valid_marker_values = marker_text.isin(["true", "false"])
markers = marker_text.map({"true": True, "false": False})

record_check(
    "ONS marker values are valid",
    valid_marker_values.all(),
    f"Invalid or missing marker values: "
    f"{int((~valid_marker_values).sum())}.",
)

x_markers = markers.eq(True)
missing_pay_gap = df["pay_gap"].isna()

marker_value_mismatches = int(
    (x_markers != missing_pay_gap).sum()
)

record_check(
    "ONS x markers match missing pay-gap values",
    marker_value_mismatches == 0,
    f"Rows where marker and missing value disagree: "
    f"{marker_value_mismatches}.",
)

record_check(
    "Expected ONS x marker count",
    int(x_markers.sum()) == 105,
    f"Found {int(x_markers.sum())}; source validation confirmed 105.",
)

record_check(
    "Expected missing pay-gap count",
    int(missing_pay_gap.sum()) == 105,
    f"Found {int(missing_pay_gap.sum())}; expected 105.",
)

# Check the quality flags against each record's own marker and code
missing_code = (
    df["industry_code"].isna()
    | df["industry_code"].astype("string").str.strip().eq("").fillna(False)
)

expected_flags = pd.Series("OK", index=df.index, dtype="string")

expected_flags.loc[missing_code] = "Missing industry code"

expected_flags.loc[
    x_markers & ~missing_code
] = "Unreliable/unavailable (ONS x)"

expected_flags.loc[
    x_markers & missing_code
] = "Missing industry code; Unreliable/unavailable (ONS x)"

quality_flags_match = df["quality_flag"].astype("string").eq(
    expected_flags
)

record_check(
    "Quality flags match each record",
    quality_flags_match.all(),
    f"Incorrect quality flags: {int((~quality_flags_match).sum())}.",
)

# Check missing industry codes
missing_code_count = int(missing_code.sum())

record_check(
    "Expected missing industry code count",
    missing_code_count == 6,
    f"Found {missing_code_count}; expected 6 for NOT CLASSIFIED.",
)

not_classified = (
    df["industry"].astype("string").str.upper().eq("NOT CLASSIFIED")
)

record_check(
    "All missing codes belong to NOT CLASSIFIED",
    bool((~missing_code | not_classified).all()),
    f"Records with missing codes outside NOT CLASSIFIED: "
    f"{int((missing_code & ~not_classified).sum())}.",
)

record_check(
    "NOT CLASSIFIED has six records",
    int(not_classified.sum()) == 6,
    f"Found {int(not_classified.sum())}; expected 6.",
)

# Check for duplicate records
key_columns = [
    "industry",
    "industry_code",
    "working_pattern",
    "measure",
]

duplicate_count = int(
    df.duplicated(subset=key_columns, keep=False).sum()
)

record_check(
    "No duplicate industry records",
    duplicate_count == 0,
    f"Rows involved in duplicates: {duplicate_count}.",
)

# Check that every working pattern has 110 distinct industry names
industry_counts = df.groupby("working_pattern")["industry"].nunique()

industry_counts_correct = (
    set(industry_counts.index) == expected_patterns
    and industry_counts.eq(110).all()
)

record_check(
    "Industry counts by working pattern",
    industry_counts_correct,
    "; ".join(
        f"{pattern}: {count}"
        for pattern, count in industry_counts.items()
    ),
)

# Check that negative and zero values were preserved
negative_count = int((df["pay_gap"] < 0).sum())
zero_count = int((df["pay_gap"] == 0).sum())

record_check(
    "Negative values match source validation",
    negative_count == 99,
    f"Found {negative_count}; source validation confirmed 99.",
)

record_check(
    "Zero values match source validation",
    zero_count == 5,
    f"Found {zero_count}; source validation confirmed 5.",
)

# Print the full results
print("\n" + "=" * 70)
print("CHECK RESULTS")
print("=" * 70)

for number, check in enumerate(checks, start=1):
    print(
        f"{number:02d}. [{check['result']}] {check['check']}\n"
        f"    {check['details']}"
    )

passed = sum(check["result"] == "PASS" for check in checks)
failed = sum(check["result"] == "FAIL" for check in checks)

print("\n" + "=" * 70)
print("FINAL SUMMARY")
print("=" * 70)
print(f"Checks passed: {passed}")
print(f"Checks failed: {failed}")
print(f"Total checks: {len(checks)}")

if failed == 0:
    print("\nAll structural and quality checks passed.")
    print("The cleaned CSV has not been changed.")
else:
    print("\nSome checks failed. Review the results before proceeding.")
    print("The cleaned CSV has not been changed.")

print("=" * 70)
