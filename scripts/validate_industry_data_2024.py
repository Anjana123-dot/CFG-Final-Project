
from pathlib import Path
import pandas as pd

# Find the original workbook and the cleaned CSV file
project_folder = Path(__file__).resolve().parent.parent

raw_folder = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "raw"
    / "ashegenderpaygap2024revised"
)

cleaned_file = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "processed"
    / "pay_gap_clean_2024.csv"
)

# Find the original 2024 workbook
workbooks = list(raw_folder.glob("SIC07 Industry (2) SIC2007 Table 4.12*2024.xlsx"))

if len(workbooks) != 1:
    raise RuntimeError(
        f"Expected one matching workbook, but found {len(workbooks)}."
    )

if not cleaned_file.exists():
    raise FileNotFoundError(f"Cleaned CSV not found: {cleaned_file}")

workbook = workbooks[0]
cleaned = pd.read_csv(cleaned_file)

# Match each workbook sheet to the working pattern in the cleaned CSV
sheet_patterns = {
    "All": "All",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time",
}

# These are the summary rows that should not be included as industries
summary_rows = [
    "ALL EMPLOYEES",
    "All Industries and Services",
    "All Index of Production Industries",
    "All Manufacturing",
    "All Service Industries",
]


def normalise_code(value):
    # Keep industry codes consistent and treat missing codes as None
    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value or value.lower() in {"nan", "none", "<na>"}:
        return None

    # Remove .0 if a code has been read as a number
    if value.endswith(".0") and value[:-2].isdigit():
        value = value[:-2]

    return value


def normalise_industry(value):
    # Remove extra spaces from industry names
    if pd.isna(value):
        return None

    return str(value).strip()


def read_source_sheet(sheet_name):
    # Read the workbook using the column headings on Excel row 5
    source = pd.read_excel(
        workbook,
        sheet_name=sheet_name,
        header=4,
        dtype=object,
    )

    # Keep the four columns needed for the validation
    source = source.iloc[:, :4].copy()
    source.columns = [
        "industry",
        "industry_code",
        "median_source",
        "mean_source",
    ]

    # Make industry names and codes consistent
    source["industry"] = source["industry"].map(normalise_industry)
    source["industry_code"] = source["industry_code"].map(normalise_code)

    # Remove summary rows and empty rows, but keep NOT CLASSIFIED
    source = source[
        source["industry"].notna()
        & source["industry"].ne("")
        & ~source["industry"].isin(summary_rows)
    ].copy()

    # Remove the footnotes at the bottom of the workbook
    footer_rows = source["industry"].str.startswith(
        ("^", "^^", "Source:"),
        na=False,
    )
    source = source[~footer_rows].copy()

    return source


def source_value(value):
    # Check whether the original value is numeric or marked with x
    if pd.isna(value):
        return None, False

    text_value = str(value).strip()

    if text_value.lower() == "x":
        return None, True

    numeric_value = pd.to_numeric(text_value, errors="coerce")

    if pd.isna(numeric_value):
        return None, False

    return float(numeric_value), False


print("=" * 70)
print("VALIDATING CLEANED 2024 DATA AGAINST THE ORIGINAL ONS WORKBOOK")
print("=" * 70)
print(f"Original workbook: {workbook.name}")
print(f"Cleaned file: {cleaned_file.name}")

# Make the cleaned industry names and codes consistent before comparing
cleaned["industry"] = cleaned["industry"].map(normalise_industry)
cleaned["industry_code"] = cleaned["industry_code"].map(normalise_code)

# Check that there are no duplicate industry records
key_columns = [
    "industry",
    "industry_code",
    "working_pattern",
    "measure",
]

if cleaned.duplicated(subset=key_columns).any():
    raise ValueError(
        "The cleaned CSV has duplicate industry/working-pattern/measure keys."
    )

# Create a lookup so each source record can be matched to the cleaned CSV
cleaned_lookup = {}

for _, row in cleaned.iterrows():
    key = (
        row["industry"],
        row["industry_code"],
        row["working_pattern"],
        row["measure"],
    )
    cleaned_lookup[key] = row

# Keep track of any problems found during the comparison
mismatches = []
missing_cleaned_rows = []
source_keys = set()

source_records_checked = 0
x_markers_checked = 0
negative_values_checked = 0
zero_values_checked = 0

# Compare the original workbook with the cleaned data sheet by sheet
for sheet_name, working_pattern in sheet_patterns.items():

    print(f"\nChecking source sheet: {sheet_name}")

    source = read_source_sheet(sheet_name)
    print(f"Source industry rows after filtering: {len(source)}")

    for _, source_row in source.iterrows():

        industry = source_row["industry"]
        industry_code = source_row["industry_code"]

        # Check both the median and mean pay gaps for each industry
        for measure, source_column in [
            ("Median", "median_source"),
            ("Mean", "mean_source"),
        ]:

            expected_value, expected_x = source_value(
                source_row[source_column]
            )

            key = (
                industry,
                industry_code,
                working_pattern,
                measure,
            )

            source_keys.add(key)
            source_records_checked += 1

            # Count the x markers, negative values and zeros in the source
            if expected_x:
                x_markers_checked += 1

            if expected_value is not None and expected_value < 0:
                negative_values_checked += 1

            if expected_value == 0:
                zero_values_checked += 1

            # Check whether the original record exists in the cleaned CSV
            if key not in cleaned_lookup:
                missing_cleaned_rows.append(
                    {
                        "industry": industry,
                        "industry_code": industry_code,
                        "working_pattern": working_pattern,
                        "measure": measure,
                    }
                )
                continue

            cleaned_row = cleaned_lookup[key]
            actual_value = cleaned_row["pay_gap"]

            # Read the x marker as a True or False value
            actual_x = (
                str(cleaned_row["ons_x_marker"]).strip().lower()
                == "true"
            )

            # Check that the cleaned value matches the original value
            if expected_value is None:
                value_matches = pd.isna(actual_value)
            else:
                value_matches = (
                    pd.notna(actual_value)
                    and abs(float(actual_value) - expected_value) < 1e-9
                )

            # Record any differences between the source and cleaned data
            if not value_matches or actual_x != expected_x:
                mismatches.append(
                    {
                        "industry": industry,
                        "industry_code": industry_code,
                        "working_pattern": working_pattern,
                        "measure": measure,
                        "source_value": expected_value,
                        "cleaned_value": (
                            None
                            if pd.isna(actual_value)
                            else float(actual_value)
                        ),
                        "source_x_marker": expected_x,
                        "cleaned_x_marker": actual_x,
                        "value_matches": value_matches,
                        "marker_matches": actual_x == expected_x,
                    }
                )

# Check whether the cleaned CSV contains records that are not in the source
extra_cleaned_rows = []

for key in cleaned_lookup:
    if key not in source_keys:
        extra_cleaned_rows.append(
            {
                "industry": key[0],
                "industry_code": key[1],
                "working_pattern": key[2],
                "measure": key[3],
            }
        )

# Print the results so any problems can be investigated
print("\n" + "=" * 70)
print("VALIDATION RESULTS")
print("=" * 70)
print(f"Source records checked: {source_records_checked}")
print(f"Source x markers checked: {x_markers_checked}")
print(f"Negative source values checked: {negative_values_checked}")
print(f"Zero source values checked: {zero_values_checked}")
print(f"Missing cleaned records: {len(missing_cleaned_rows)}")
print(f"Value or marker mismatches: {len(mismatches)}")
print(f"Extra cleaned records: {len(extra_cleaned_rows)}")

if missing_cleaned_rows:
    print("\nMISSING CLEANED RECORDS")
    print(pd.DataFrame(missing_cleaned_rows).to_string(index=False))
else:
    print("\nAll source records have matching cleaned records.")

if mismatches:
    print("\nMISMATCHES TO INVESTIGATE")
    print(pd.DataFrame(mismatches).to_string(index=False))
else:
    print("\nAll compared values and x markers match the source workbook.")

if extra_cleaned_rows:
    print("\nEXTRA CLEANED RECORDS NOT FOUND IN SOURCE")
    print(pd.DataFrame(extra_cleaned_rows).to_string(index=False))
else:
    print("\nNo extra cleaned records were found.")

# Display a few examples to check the cleaned values more closely
print("\n" + "=" * 70)
print("SELECTED SOURCE-TO-CLEANED COMPARISONS")
print("=" * 70)

examples = [
    (
        "All",
        "Crop and animal production, hunting and related service activities",
        "1",
    ),
    ("All", "Manufacture of basic metals", "24"),
    ("Full-Time", "Manufacture of basic metals", "24"),
    (
        "Full-Time",
        "Motion picture, video and television programme production, sound recording and music publishing activities",
        "59",
    ),
    ("Part-Time", "Fishing and aquaculture", "3"),
    ("All", "NOT CLASSIFIED", None),
    ("Full-Time", "NOT CLASSIFIED", None),
    ("Part-Time", "NOT CLASSIFIED", None),
]

for working_pattern, industry, code in examples:

    code = normalise_code(code)

    for measure in ["Median", "Mean"]:

        key = (industry, code, working_pattern, measure)

        if key in cleaned_lookup:
            row = cleaned_lookup[key]

        elif industry == "NOT CLASSIFIED":
            # NOT CLASSIFIED has no industry code, so match using its name
            matches = cleaned[
                cleaned["industry"].eq(industry)
                & cleaned["working_pattern"].eq(working_pattern)
                & cleaned["measure"].eq(measure)
            ]

            if len(matches) != 1:
                print(
                    f"Expected one NOT CLASSIFIED record, found {len(matches)}: "
                    f"{working_pattern} | {measure}"
                )
                continue

            row = matches.iloc[0]

        else:
            print(
                f"Record not found: {industry} | {working_pattern} | {measure}"
            )
            continue

        print(
            f"{industry} | Code: {code} | {working_pattern} | {measure} "
            f"| Pay gap: {row['pay_gap']} "
            f"| ONS x: {row['ons_x_marker']}"
        )

print("\n" + "=" * 70)
print("SOURCE COMPARISON FINISHED")
print("Review any missing records or mismatches before proceeding.")
print("=" * 70)
