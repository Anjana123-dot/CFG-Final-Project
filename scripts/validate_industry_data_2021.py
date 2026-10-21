
# Import Path so I can locate the source and cleaned files
from pathlib import Path

# Import pandas so I can compare the original and cleaned data
import pandas as pd


# Set the locations of the revised workbook and cleaned CSV
raw_folder = Path(
    "Gender_Pay_Gap_Data/raw/genderpaygap2021updatedrevised"
)
cleaned_file = Path(
    "Gender_Pay_Gap_Data/processed/pay_gap_clean_2021.csv"
)

# Find the revised 2021 industry-level Table 4.12 workbook
source_file = next(
    (
        path for path in raw_folder.iterdir()
        if path.is_file()
        and "Table 4.12" in path.name
        and "2021" in path.name
        and "Sic07 Industry" in path.name
        and path.suffix.lower() in [".xlsx", ".xls"]
    ),
    None
)

# Stop if either file is missing
if source_file is None:
    raise FileNotFoundError(
        "The revised 2021 Table 4.12 workbook could not be found."
    )

if not cleaned_file.exists():
    raise FileNotFoundError(
        "The cleaned 2021 CSV could not be found."
    )

# Load the cleaned data, preserving industry codes as strings
cleaned_df = pd.read_csv(
    cleaned_file,
    dtype={"industry_code": "string"}
)

# Match each source worksheet to its cleaned working-pattern label
working_patterns = {
    "All": "All employees",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time",
}

# Select industries covering different types of source values
sample_industries = [
    "AGRICULTURE, FORESTRY AND FISHING",
    "Crop and animal production, hunting and related service activities",
    "MINING AND QUARRYING",
    "Activities of households as employers of domestic personnel",
    "NOT CLASSIFIED",
]

# Keep a record of the checks so I can see whether they passed
results = []


# Convert source values into comparable numbers or missing values
def convert_source_value(value):
    # Treat blank cells and ONS x markers as missing values
    if pd.isna(value):
        return None

    if str(value).strip().lower() == "x":
        return None

    # Convert valid figures into numbers
    return float(value)


# Check the selected industries in each source worksheet
for sheet_name, working_pattern in working_patterns.items():

    # Read the original worksheet using the fifth Excel row as the header
    source_df = pd.read_excel(
        source_file,
        sheet_name=sheet_name,
        header=4
    )

    # Keep only the source columns needed for comparison
    source_df = source_df[
        ["Description", "Code", "median", "mean"]
    ].copy()

    # Clean descriptions so they match the cleaned dataset
    source_df["Description"] = (
        source_df["Description"]
        .astype("string")
        .str.strip()
    )

    # Check each selected industry and both pay-gap measures
    for industry in sample_industries:

        source_rows = source_df[
            source_df["Description"] == industry
        ]

        # Record a failure if the industry cannot be found exactly once
        if len(source_rows) != 1:
            results.append({
                "working_pattern": working_pattern,
                "industry": industry,
                "measure": "Both",
                "source_value": "Expected one source row",
                "cleaned_value": "Not checked",
                "result": "FAIL",
            })
            continue

        # Get the original row for this industry
        source_row = source_rows.iloc[0]

        # Compare Median and Mean separately
        for source_column, measure in [
            ("median", "Median"),
            ("mean", "Mean"),
        ]:

            # Read the expected value from the original workbook
            expected_value = convert_source_value(
                source_row[source_column]
            )

            # Find the matching row in the cleaned CSV
            cleaned_rows = cleaned_df[
                (cleaned_df["industry"] == industry)
                & (cleaned_df["working_pattern"] == working_pattern)
                & (cleaned_df["gap_measure"] == measure)
                & (cleaned_df["year"] == 2021)
            ]

            # Confirm that exactly one cleaned row matches
            if len(cleaned_rows) != 1:
                results.append({
                    "working_pattern": working_pattern,
                    "industry": industry,
                    "measure": measure,
                    "source_value": expected_value,
                    "cleaned_value": "Expected one cleaned row",
                    "result": "FAIL",
                })
                continue

            # Get the cleaned value and its quality flag
            cleaned_row = cleaned_rows.iloc[0]
            actual_value = cleaned_row["gap_percent"]
            quality_flag = str(cleaned_row["quality_flag"])

            # Compare the source and cleaned values
            if expected_value is None:
                value_matches = pd.isna(actual_value)
            else:
                value_matches = (
                    pd.notna(actual_value)
                    and abs(float(actual_value) - expected_value) < 1e-9
                )

            # Check that original x markers are flagged correctly
            source_is_x = (
                str(source_row[source_column]).strip().lower() == "x"
            )

            if source_is_x:
                flag_matches = "ONS x" in quality_flag
            else:
                flag_matches = True

            # Check that NOT CLASSIFIED retains its missing-code flag
            if industry == "NOT CLASSIFIED":
                flag_matches = (
                    flag_matches
                    and "Missing industry code" in quality_flag
                )

            # Record whether this comparison passed
            results.append({
                "working_pattern": working_pattern,
                "industry": industry,
                "measure": measure,
                "source_value": expected_value,
                "cleaned_value": actual_value,
                "result": (
                    "PASS"
                    if value_matches and flag_matches
                    else "FAIL"
                ),
            })


# Display the comparison results
results_df = pd.DataFrame(results)

print("Source workbook:", source_file.name)
print("Cleaned file:", cleaned_file)
print("\nSelected source-value checks:")
print(results_df.to_string(index=False))

# Count the successful and failed comparisons
passed = (results_df["result"] == "PASS").sum()
failed = (results_df["result"] == "FAIL").sum()

print("\nValidation summary:")
print("Checks passed:", passed)
print("Checks failed:", failed)

# Stop with an error if any comparison failed
if failed > 0:
    raise ValueError(
        "Some source-value checks failed. Review the results above."
    )

print("\nAll selected source-value checks passed.")
