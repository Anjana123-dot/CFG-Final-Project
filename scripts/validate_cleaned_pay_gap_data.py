
from pathlib import Path
import pandas as pd

# Set up project paths
project_dir = Path(__file__).resolve().parent.parent
processed_dir = project_dir / "Gender_Pay_Gap_Data" / "processed"

file_2019 = processed_dir / "pay_gap_clean_2019.csv"
file_2025 = processed_dir / "pay_gap_clean_2025.csv"

expected_columns = [
    "industry_code",
    "industry",
    "year",
    "working_pattern",
    "gap_measure",
    "gap_percent",
    "quality_flag"
]

# Check that both files exist
for file in [file_2019, file_2025]:
    if not file.exists():
        raise FileNotFoundError(f"File not found: {file}")

# Load the cleaned datasets
df_2019 = pd.read_csv(
    file_2019,
    dtype={"industry_code": "string"}
)

df_2025 = pd.read_csv(
    file_2025,
    dtype={"industry_code": "string"}
)

# Check 1: column names and order
print("=" * 60)
print("CHECK 1: COLUMN STRUCTURE")
print("=" * 60)

for year, df in [(2019, df_2019), (2025, df_2025)]:
    print(f"\n{year} columns match expected structure:",
          df.columns.tolist() == expected_columns)
    print("Columns:", df.columns.tolist())

# Check 2: row counts
print("\n" + "=" * 60)
print("CHECK 2: ROW COUNTS")
print("=" * 60)

print(f"2019 rows: {len(df_2019)}")
print(f"2025 rows: {len(df_2025)}")

# Check 3: employee groups
print("\n" + "=" * 60)
print("CHECK 3: WORKING PATTERNS")
print("=" * 60)

print("\n2019:")
print(df_2019["working_pattern"].value_counts().to_string())

print("\n2025:")
print(df_2025["working_pattern"].value_counts().to_string())

# Check 4: data types
print("\n" + "=" * 60)
print("CHECK 4: DATA TYPES")
print("=" * 60)

print("\n2019:")
print(df_2019.dtypes.to_string())

print("\n2025:")
print(df_2025.dtypes.to_string())

# Check 5: missing values and duplicates
print("\n" + "=" * 60)
print("CHECK 5: DATA QUALITY")
print("=" * 60)

for year, df in [(2019, df_2019), (2025, df_2025)]:
    print(f"\n{year} missing values:")
    print(df.isna().sum().to_string())
    print(f"Duplicate rows: {df.duplicated().sum()}")

# Check 6: year labels
print("\n" + "=" * 60)
print("CHECK 6: YEAR LABELS")
print("=" * 60)

print("2019 file contains only 2019:",
      df_2019["year"].eq(2019).all())

print("2025 file contains only 2025:",
      df_2025["year"].eq(2025).all())

# Check 7: sample 2019 values for source verification
print("\n" + "=" * 60)
print("CHECK 7: SAMPLE 2019 VALUES")
print("=" * 60)

sample = df_2019[
    (df_2019["industry"] == "AGRICULTURE, FORESTRY AND FISHING")
    & (df_2019["working_pattern"] == "All employees")
]

print(sample.to_string(index=False))

print("\nValidation report completed.")



# Check 8: Compare cleaned values with the original ONS workbooks
print("\n" + "=" * 60)
print("CHECK 8: SOURCE VALUE VERIFICATION")
print("=" * 60)

# Find the original ONS workbooks in the raw data folder
raw_dir = project_dir / "Gender_Pay_Gap_Data" / "raw"

source_files = {
    2019: [
        f for f in raw_dir.rglob("*.xlsx")
        if "2019" in f.name
        and "table 4.12" in f.name.lower()
        and "sic07 industry" in f.name.lower()
    ],
    2025: [
        f for f in raw_dir.rglob("*.xlsx")
        if "2025" in f.name
        and "table 4.12" in f.name.lower()
        and "sic07 industry" in f.name.lower()
    ]
}

# Match each employee group to its worksheet in the source workbook
sheet_names = {
    "All employees": "All",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time"
}

# Match each pay-gap measure to the correct source column
measure_columns = {
    "Median": "median",
    "Mean": "mean"
}

checks_passed = 0
checks_failed = 0

# Check both years against their original ONS workbooks
for year, cleaned in [(2019, df_2019), (2025, df_2025)]:

    # Make sure there is exactly one matching source workbook
    if len(source_files[year]) != 1:
        print(
            f"\n{year}: Expected one source workbook, "
            f"but found {len(source_files[year])}."
        )
        checks_failed += 1
        continue

    source_file = source_files[year][0]
    print(f"\nSource workbook ({year}): {source_file.name}")

    # Check each employee group separately
    for pattern, sheet_name in sheet_names.items():

        # Read the original worksheet; headings are on Excel row 5
        source = pd.read_excel(
            source_file,
            sheet_name=sheet_name,
            header=4,
            dtype={"Code": "string"}
        )

        # Clean up industry names so they can be matched
        source["Description"] = (
            source["Description"].astype("string").str.strip()
        )

        # Get the first available numeric Median and Mean value
        # for this year and employee group
        sample = (
            cleaned[
                (cleaned["year"] == year)
                & (cleaned["working_pattern"] == pattern)
                & cleaned["gap_percent"].notna()
            ]
            .sort_values("gap_measure")
            .drop_duplicates(subset=["gap_measure"])
            .head(2)
        )

        # Compare each selected value with the original workbook
        for _, row in sample.iterrows():

            source_row = source[
                source["Description"] == row["industry"]
            ]

            source_column = measure_columns[row["gap_measure"]]

            # Report if the industry cannot be found in the source
            if source_row.empty:
                print(
                    f"NOT FOUND: {year} | {pattern} | "
                    f"{row['industry']} | {row['gap_measure']}"
                )
                checks_failed += 1
                continue

            # Read the original value from the correct Median or Mean column
            source_value = pd.to_numeric(
                source_row.iloc[0][source_column],
                errors="coerce"
            )

            # Check that the cleaned value matches the original value
            matches = (
                pd.notna(source_value)
                and abs(
                    float(source_value) - row["gap_percent"]
                ) < 1e-9
            )

            if matches:
                print(
                    f"PASS: {year} | {pattern} | "
                    f"{row['industry']} | {row['gap_measure']} "
                    f"| {row['gap_percent']}%"
                )
                checks_passed += 1
            else:
                print(
                    f"CHECK: {year} | {pattern} | "
                    f"{row['industry']} | {row['gap_measure']} "
                    f"| cleaned={row['gap_percent']} "
                    f"| source={source_value}"
                )
                checks_failed += 1

# Print the final results so any problems are easy to spot
print("\nSource verification results:")
print(f"Comparisons passed: {checks_passed}")
print(f"Comparisons needing review: {checks_failed}")

if checks_failed == 0 and checks_passed > 0:
    print("All selected source values match.")
else:
    print("Please review the results above.")

