from pathlib import Path
import pandas as pd

# Set up the file paths for the original workbook and cleaned CSV
project_folder = Path(__file__).resolve().parent.parent
raw_folder = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "raw"
    / "ashetable42022provisional"
)
output_folder = project_folder / "Gender_Pay_Gap_Data" / "processed"
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "pay_gap_clean_2022.csv"

# These are the three sheets containing the pay-gap data
sheets = {
    "All": "All employees",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time",
}

# Find the original 2022 gender pay-gap workbook
workbooks = list(raw_folder.glob("*4.12*2022*.xls"))

if not workbooks:
    raise FileNotFoundError(
        f"No 2022 gender pay-gap workbook found in {raw_folder}"
    )

if len(workbooks) > 1:
    raise RuntimeError(
        "More than one matching workbook was found:\n"
        + "\n".join(str(path) for path in workbooks)
    )

workbook = workbooks[0]

print("=" * 60)
print("Cleaning ONS gender pay-gap data for 2022")
print("=" * 60)
print(f"Using workbook: {workbook.name}")

cleaned_sheets = []

# Read each sheet and clean the data
for sheet_name, working_pattern in sheets.items():

    print(f"\nCleaning sheet: {sheet_name}")

    # The column headings are on Excel row 5, so use header=4
    df = pd.read_excel(
        workbook,
        sheet_name=sheet_name,
        header=4,
        dtype=object,
    )

    print(f"Original shape: {df.shape}")

    # Keep the four columns we need for the project
    df = df.iloc[:, :4].copy()
    df.columns = [
        "industry",
        "industry_code",
        "median_pay_gap",
        "mean_pay_gap",
    ]

    # Tidy up industry names and keep SIC codes as text
    df["industry"] = df["industry"].astype("string").str.strip()
    df["industry_code"] = df["industry_code"].astype("string").str.strip()

    # Remove summary rows but keep actual industries,
    # including NOT CLASSIFIED
    summary_rows = [
        "ALL EMPLOYEES",
        "All Industries and Services",
        "All Index of Production Industries",
        "All Manufacturing",
        "All Service Industries",
    ]

    df = df[
        df["industry"].notna()
        & df["industry"].ne("")
        & ~df["industry"].isin(summary_rows)
    ].copy()

    # Remove the notes and source information at the bottom
    footer_rows = df["industry"].str.startswith(
        ("^", "^^", "Source:"),
        na=False,
    )
    df = df[~footer_rows].copy()

    # Record which values were marked as x in the original workbook
    for column in ["median_pay_gap", "mean_pay_gap"]:

        original_values = df[column].astype("string").str.strip()

        x_marker = original_values.str.lower().eq("x").fillna(False)
        df[f"{column}_ons_x"] = x_marker

        # Convert the pay-gap values to numbers and turn x into missing values
        df[column] = pd.to_numeric(
            original_values.mask(x_marker),
            errors="coerce",
        )

    # Add the year and working pattern
    df["year"] = 2022
    df["working_pattern"] = working_pattern

    # Use the same columns for both measures
    common_columns = [
        "industry",
        "industry_code",
        "working_pattern",
        "year",
    ]

    # Prepare the Median records
    median_data = df[
        common_columns + ["median_pay_gap", "median_pay_gap_ons_x"]
    ].copy()

    median_data = median_data.rename(
        columns={
            "median_pay_gap": "pay_gap",
            "median_pay_gap_ons_x": "ons_x_marker",
        }
    )
    median_data["measure"] = "Median"

    # Flag the Median using its own x marker and industry code
    median_data["quality_flag"] = "OK"

    missing_median_code = (
        median_data["industry_code"].isna()
        | median_data["industry_code"].eq("")
    )
    median_data.loc[
        missing_median_code, "quality_flag"
    ] = "Missing industry code"

    median_data.loc[
        median_data["ons_x_marker"] & missing_median_code,
        "quality_flag",
    ] = "Missing industry code; Unreliable/unavailable (ONS x)"

    median_data.loc[
        median_data["ons_x_marker"] & ~missing_median_code,
        "quality_flag",
    ] = "Unreliable/unavailable (ONS x)"

    # Prepare the Mean records
    mean_data = df[
        common_columns + ["mean_pay_gap", "mean_pay_gap_ons_x"]
    ].copy()

    mean_data = mean_data.rename(
        columns={
            "mean_pay_gap": "pay_gap",
            "mean_pay_gap_ons_x": "ons_x_marker",
        }
    )
    mean_data["measure"] = "Mean"

    # Flag the Mean using its own x marker and industry code
    mean_data["quality_flag"] = "OK"

    missing_mean_code = (
        mean_data["industry_code"].isna()
        | mean_data["industry_code"].eq("")
    )
    mean_data.loc[
        missing_mean_code, "quality_flag"
    ] = "Missing industry code"

    mean_data.loc[
        mean_data["ons_x_marker"] & missing_mean_code,
        "quality_flag",
    ] = "Missing industry code; Unreliable/unavailable (ONS x)"

    mean_data.loc[
        mean_data["ons_x_marker"] & ~missing_mean_code,
        "quality_flag",
    ] = "Unreliable/unavailable (ONS x)"

    # Combine Median and Mean into one dataset
    sheet_data = pd.concat(
        [median_data, mean_data],
        ignore_index=True,
    )

    # Keep the columns in the same order for every sheet
    sheet_data = sheet_data[
        [
            "industry",
            "industry_code",
            "working_pattern",
            "year",
            "measure",
            "pay_gap",
            "quality_flag",
            "ons_x_marker",
        ]
    ]

    print(f"Industries kept: {len(df)}")
    print(f"Rows after reshaping: {len(sheet_data)}")
    print(f"Missing industry codes: {df['industry_code'].isna().sum()}")
    print(f"Median x markers: {int(df['median_pay_gap_ons_x'].sum())}")
    print(f"Mean x markers: {int(df['mean_pay_gap_ons_x'].sum())}")

    cleaned_sheets.append(sheet_data)

# Combine the three sheets into one dataset
cleaned_data = pd.concat(cleaned_sheets, ignore_index=True)

# Keep industry codes as text
cleaned_data["industry_code"] = cleaned_data["industry_code"].astype("string")

# Check that the expected categories are present
if set(cleaned_data["working_pattern"].dropna().unique()) != {
    "All employees",
    "Full-Time",
    "Part-Time",
}:
    raise ValueError("Unexpected working-pattern categories.")

if set(cleaned_data["measure"].dropna().unique()) != {"Median", "Mean"}:
    raise ValueError("Unexpected measure categories.")

if not pd.api.types.is_numeric_dtype(cleaned_data["pay_gap"]):
    raise TypeError("The pay_gap column must be numeric.")

# Save the cleaned data without changing the original workbook
cleaned_data.to_csv(output_file, index=False)

# Print a summary so we can check the results
print("\n" + "=" * 60)
print("Cleaning summary")
print("=" * 60)
print(f"Output file: {output_file}")
print(f"Total rows: {len(cleaned_data)}")
print(f"Total columns: {len(cleaned_data.columns)}")

print("\nRows by working pattern:")
print(cleaned_data["working_pattern"].value_counts().to_string())

print("\nRows by measure:")
print(cleaned_data["measure"].value_counts().to_string())

print("\nMissing pay-gap values:")
print(int(cleaned_data["pay_gap"].isna().sum()))

print("\nONS x markers:")
print(int(cleaned_data["ons_x_marker"].sum()))

print("\nQuality flags:")
print(cleaned_data["quality_flag"].value_counts(dropna=False).to_string())

# Check that NOT CLASSIFIED has been kept
print("\nNOT CLASSIFIED records:")
print(
    cleaned_data.loc[
        cleaned_data["industry"].str.upper().eq("NOT CLASSIFIED"),
        [
            "industry",
            "industry_code",
            "working_pattern",
            "measure",
            "pay_gap",
            "quality_flag",
            "ons_x_marker",
        ],
    ].to_string(index=False)
)

print("\nCleaning finished. The original workbook has not been changed.")

