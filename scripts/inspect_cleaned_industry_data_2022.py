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

print("=" * 65)
print("INSPECTING CLEANED ONS GENDER PAY-GAP DATA: 2022")
print("=" * 65)

# Check the size and columns
print("\n1. FILE SIZE")
print("-" * 65)
print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")

print("\n2. COLUMN NAMES AND DATA TYPES")
print("-" * 65)
print(df.dtypes.to_string())

print("\n3. FIRST 10 ROWS")
print("-" * 65)
print(df.head(10).to_string(index=False))

print("\n4. LAST 10 ROWS")
print("-" * 65)
print(df.tail(10).to_string(index=False))

# Check how the records are split between working patterns and measures
print("\n5. ROWS BY WORKING PATTERN")
print("-" * 65)
print(df["working_pattern"].value_counts(dropna=False).to_string())

print("\n6. ROWS BY MEASURE")
print("-" * 65)
print(df["measure"].value_counts(dropna=False).to_string())

print("\n7. ROWS BY WORKING PATTERN AND MEASURE")
print("-" * 65)
print(
    df.groupby(
        ["working_pattern", "measure"],
        dropna=False,
    ).size().to_string()
)

# Check missing values in every column
print("\n8. MISSING VALUES BY COLUMN")
print("-" * 65)
print(df.isna().sum().to_string())

# Check whether any rows have missing names or codes
print("\n9. MISSING INDUSTRY NAMES AND CODES")
print("-" * 65)
print(f"Missing industry names: {df['industry'].isna().sum()}")
print(f"Blank industry names: {df['industry'].eq('').sum()}")
print(f"Missing industry codes: {df['industry_code'].isna().sum()}")
print(f"Blank industry codes: {df['industry_code'].eq('').sum()}")

# Check the quality flags
print("\n10. QUALITY FLAG COUNTS")
print("-" * 65)
print(df["quality_flag"].value_counts(dropna=False).to_string())

# Check the ONS x markers
print("\n11. ONS X MARKER COUNTS")
print("-" * 65)
print(df["ons_x_marker"].value_counts(dropna=False).to_string())

print("\nX MARKERS BY WORKING PATTERN AND MEASURE")
print(
    df.groupby(
        ["working_pattern", "measure"],
        dropna=False,
    )["ons_x_marker"].sum().to_string()
)

# Check that x markers and missing pay-gap values agree
print("\n12. X MARKERS VERSUS MISSING PAY-GAP VALUES")
print("-" * 65)

x_markers = df["ons_x_marker"].fillna(False).astype(bool)
missing_values = df["pay_gap"].isna()

print(f"Rows with an ONS x marker: {int(x_markers.sum())}")
print(f"Rows with a missing pay-gap value: {int(missing_values.sum())}")
print(
    "X marker present but pay gap is not missing: "
    f"{int((x_markers & ~missing_values).sum())}"
)
print(
    "Pay gap is missing but there is no x marker: "
    f"{int((~x_markers & missing_values).sum())}"
)

# Check numeric values, including negative values and zeros
print("\n13. PAY-GAP VALUE CHECKS")
print("-" * 65)

print(f"Numeric pay-gap values: {int(df['pay_gap'].notna().sum())}")
print(f"Negative pay-gap values: {int((df['pay_gap'] < 0).sum())}")
print(f"Zero pay-gap values: {int((df['pay_gap'] == 0).sum())}")
print(f"Positive pay-gap values: {int((df['pay_gap'] > 0).sum())}")

print("\nLowest 10 non-missing pay-gap values")
print(
    df.nsmallest(10, "pay_gap")[
        ["industry", "industry_code", "working_pattern", "measure", "pay_gap"]
    ].to_string(index=False)
)

print("\nHighest 10 non-missing pay-gap values")
print(
    df.nlargest(10, "pay_gap")[
        ["industry", "industry_code", "working_pattern", "measure", "pay_gap"]
    ].to_string(index=False)
)

# Check for duplicate records using the identifying columns
print("\n14. DUPLICATE CHECK")
print("-" * 65)

duplicate_columns = [
    "industry",
    "industry_code",
    "working_pattern",
    "measure",
]

duplicate_rows = df[
    df.duplicated(subset=duplicate_columns, keep=False)
].sort_values(duplicate_columns)

print(f"Duplicate rows found: {len(duplicate_rows)}")

if duplicate_rows.empty:
    print("No duplicate records found.")
else:
    print(duplicate_rows.to_string(index=False))

# Check the year and expected categories
print("\n15. YEAR AND CATEGORY CHECKS")
print("-" * 65)

print("Years found:")
print(df["year"].value_counts(dropna=False).to_string())

print("\nWorking patterns found:")
print(sorted(df["working_pattern"].dropna().unique().tolist()))

print("\nMeasures found:")
print(sorted(df["measure"].dropna().unique().tolist()))

print("\nUnexpected years:", int((df["year"] != 2022).sum()))

# Check NOT CLASSIFIED records
print("\n16. NOT CLASSIFIED RECORDS")
print("-" * 65)

not_classified = df[
    df["industry"].astype("string").str.upper().eq("NOT CLASSIFIED")
]

print(f"Number of NOT CLASSIFIED records: {len(not_classified)}")

if not not_classified.empty:
    print(
        not_classified[
            [
                "industry",
                "industry_code",
                "working_pattern",
                "measure",
                "pay_gap",
                "quality_flag",
                "ons_x_marker",
            ]
        ].to_string(index=False)
    )

# Show any missing industry codes outside NOT CLASSIFIED
print("\n17. OTHER RECORDS WITH MISSING INDUSTRY CODES")
print("-" * 65)

other_missing_codes = df[
    df["industry_code"].isna()
    & ~df["industry"].astype("string").str.upper().eq("NOT CLASSIFIED")
]

print(f"Records found: {len(other_missing_codes)}")

if other_missing_codes.empty:
    print("No other records with missing industry codes.")
else:
    print(
        other_missing_codes[
            [
                "industry",
                "industry_code",
                "working_pattern",
                "measure",
                "pay_gap",
                "quality_flag",
                "ons_x_marker",
            ]
        ].to_string(index=False)
    )

# Check that each working pattern has the same number of industry records
print("\n18. INDUSTRY COUNTS BY WORKING PATTERN")
print("-" * 65)

industry_counts = (
    df.groupby("working_pattern")["industry"]
    .nunique()
)

print(industry_counts.to_string())

# Final reminder
print("\n" + "=" * 65)
print("INSPECTION COMPLETE")
print("This script has not changed the cleaned CSV.")
print("Review the results before deciding whether the data is ready.")
print("=" * 65)