from pathlib import Path
import pandas as pd

# Find the original workbook and cleaned CSV
project_folder = Path(__file__).resolve().parent.parent
raw_folder = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "raw"
    / "ashetable42022provisional"
)
cleaned_file = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "processed"
    / "pay_gap_clean_2022.csv"
)

workbooks = list(raw_folder.glob("*4.12*2022*.xls"))

if len(workbooks) != 1:
    raise RuntimeError(
        f"Expected one matching workbook, but found {len(workbooks)}."
    )

if not cleaned_file.exists():
    raise FileNotFoundError(f"Cleaned CSV not found: {cleaned_file}")

workbook = workbooks[0]
cleaned = pd.read_csv(cleaned_file)

sheet_patterns = {
    "All": "All employees",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time",
}

summary_rows = [
    "ALL EMPLOYEES",
    "All Industries and Services",
    "All Index of Production Industries",
    "All Manufacturing",
    "All Service Industries",
]


def normalise_code(value):
    # Keep codes as text and treat missing codes consistently
    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value or value.lower() in {"nan", "none", "<na>"}:
        return None

    # Handle codes that may have been read as numbers ending in .0
    if value.endswith(".0") and value[:-2].isdigit():
        value = value[:-2]

    return value


def normalise_industry(value):
    if pd.isna(value):
        return None
    return str(value).strip()


def read_source_sheet(sheet_name):
    # Read the source sheet using the headings on Excel row 5
    source = pd.read_excel(
        workbook,
        sheet_name=sheet_name,
        header=4,
        dtype=object,
    )

    source = source.iloc[:, :4].copy()
    source.columns = [
        "industry",
        "industry_code",
        "median_source",
        "mean_source",
    ]

    source["industry"] = source["industry"].map(normalise_industry)
    source["industry_code"] = source["industry_code"].map(normalise_code)

    # Remove summary rows and footnotes, keeping NOT CLASSIFIED
    source = source[
        source["industry"].notna()
        & source["industry"].ne("")
        & ~source["industry"].isin(summary_rows)
    ].copy()

    footer_rows = source["industry"].str.startswith(
        ("^", "^^", "Source:"),
        na=False,
    )
    source = source[~footer_rows].copy()

    return source


def source_value(value):
    # Return the numeric value and whether ONS marked it with x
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
print("VALIDATING CLEANED 2022 DATA AGAINST THE ORIGINAL ONS WORKBOOK")
print("=" * 70)
print(f"Original workbook: {workbook.name}")
print(f"Cleaned file: {cleaned_file.name}")

# Prepare the cleaned data for comparisons
cleaned["industry"] = cleaned["industry"].map(normalise_industry)
cleaned["industry_code"] = cleaned["industry_code"].map(normalise_code)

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

cleaned_lookup = {}

for _, row in cleaned.iterrows():
    key = (
        row["industry"],
        row["industry_code"],
        row["working_pattern"],
        row["measure"],
    )
    cleaned_lookup[key] = row

mismatches = []
missing_cleaned_rows = []
source_records_checked = 0
x_markers_checked = 0
negative_values_checked = 0
zero_values_checked = 0

# Compare every source value with its matching cleaned record
for sheet_name, working_pattern in sheet_patterns.items():

    print(f"\nChecking source sheet: {sheet_name}")

    source = read_source_sheet(sheet_name)
    print(f"Source industry rows after filtering: {len(source)}")

    for _, source_row in source.iterrows():

        industry = source_row["industry"]
        industry_code = source_row["industry_code"]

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

            source_records_checked += 1

            if expected_x:
                x_markers_checked += 1

            if expected_value is not None and expected_value < 0:
                negative_values_checked += 1

            if expected_value == 0:
                zero_values_checked += 1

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
            actual_x = bool(cleaned_row["ons_x_marker"])

            if expected_value is None:
                value_matches = pd.isna(actual_value)
            else:
                value_matches = (
                    pd.notna(actual_value)
                    and abs(float(actual_value) - expected_value) < 1e-9
                )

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

# Print the validation results
print("\n" + "=" * 70)
print("VALIDATION RESULTS")
print("=" * 70)
print(f"Source records checked: {source_records_checked}")
print(f"Source x markers checked: {x_markers_checked}")
print(f"Negative source values checked: {negative_values_checked}")
print(f"Zero source values checked: {zero_values_checked}")
print(f"Missing cleaned records: {len(missing_cleaned_rows)}")
print(f"Value or marker mismatches: {len(mismatches)}")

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

# Show selected records, including negative values and x markers
print("\n" + "=" * 70)
print("SELECTED SOURCE-TO-CLEANED COMPARISONS")
print("=" * 70)

examples = [
    (
        "All employees",
        "Crop and animal production, hunting and related service activities",
        "1",
    ),
    ("All employees", "Manufacture of basic metals", "24"),
    ("Full-Time", "Manufacture of basic metals", "24"),
    (
        "Full-Time",
        "Motion picture, video and television programme production, sound recording and music publishing activities",
        "59",
    ),
    ("Part-Time", "Fishing and aquaculture", "3"),
    ("All employees", "NOT CLASSIFIED", None),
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
            # Match by name because NOT CLASSIFIED has no industry code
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