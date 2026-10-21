
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FOLDER = (
    PROJECT_ROOT
    / "Gender_Pay_Gap_Data"
    / "raw"
    / "ashegenderpaygap2024revised"
)
PROCESSED_FOLDER = PROJECT_ROOT / "Gender_Pay_Gap_Data" / "processed"

# Find the 2024 gender pay-gap workbook
workbooks = list(RAW_FOLDER.glob("*SIC2007 Table 4.12*2024*.xlsx"))

if not workbooks:
    raise FileNotFoundError(
        f"No Table 4.12 2024 workbook found in: {RAW_FOLDER}"
    )

if len(workbooks) > 1:
    raise RuntimeError(
        "More than one matching workbook was found:\n"
        + "\n".join(str(path) for path in workbooks)
    )

workbook_path = workbooks[0]

# Create the processed-data folder if it does not exist
PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)

# Output path for the cleaned 2024 data
output_path = PROCESSED_FOLDER / "pay_gap_clean_2024.csv"

print("=" * 70)
print("CLEANING 2024 ONS INDUSTRY GENDER PAY-GAP DATA")
print("=" * 70)
print(f"Source workbook: {workbook_path.name}")

# Read and clean each employee working-pattern sheet
sheets = {
    "All": "All",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time",
}

cleaned_sheets = []

for sheet_name, working_pattern in sheets.items():

    print(f"\nProcessing sheet: {sheet_name}")

    # Row index 4 contains the column headings
    df = pd.read_excel(
        workbook_path,
        sheet_name=sheet_name,
        header=4,
        dtype=object
    )

    # Keep only the columns needed for the analysis
    df = df[["Description", "Code", "median", "mean"]].copy()

    # Rename columns for consistency
    df = df.rename(
        columns={
            "Description": "industry",
            "Code": "industry_code",
        }
    )

    # Remove the five overall summary rows
    summary_rows = [
        "ALL EMPLOYEES",
        "All Industries and Services",
        "All Index of Production Industries",
        "All Manufacturing",
        "All Service Industries",
    ]

    df = df[~df["industry"].isin(summary_rows)].copy()

    # Remove footer rows and any rows without an industry description
    df = df[
        df["industry"].notna()
        & ~df["industry"].astype(str).str.startswith(
            ("^", "^^", "Source:")
        )
    ].copy()

    # Remove accidental leading or trailing spaces from industry names
    df["industry"] = df["industry"].astype(str).str.strip()

    # Keep industry codes as text and preserve missing codes as missing
    df["industry_code"] = df["industry_code"].map(
        lambda value: str(value).strip()
        if pd.notna(value) else pd.NA
    )

    # Convert the median and mean measures into separate rows
    df = df.melt(
        id_vars=["industry", "industry_code"],
        value_vars=["median", "mean"],
        var_name="measure",
        value_name="raw_pay_gap"
    )

    # Standardise the measure names
    df["measure"] = df["measure"].map(
        {
            "median": "Median",
            "mean": "Mean",
        }
    )

    # Preserve ONS x markers separately before numeric conversion
    df["raw_pay_gap"] = df["raw_pay_gap"].map(
        lambda value: value.strip()
        if isinstance(value, str) else value
    )

    df["ons_x_marker"] = (
        df["raw_pay_gap"]
        .astype("string")
        .str.lower()
        .eq("x")
    )

    # Convert valid pay-gap values to numbers; x and other
    # non-numeric entries become missing values, not zero
    df["pay_gap"] = pd.to_numeric(
        df["raw_pay_gap"].mask(df["ons_x_marker"]),
        errors="coerce"
    )

    # Flag estimates marked x by the ONS
    df["quality_flag"] = df["ons_x_marker"].map(
        {
            True: "unreliable_or_unavailable",
            False: "not_x_marked",
        }
    )

    # Add the year and working-pattern information
    df["year"] = 2024
    df["working_pattern"] = working_pattern

    # Keep the same eight-column structure as the 2022 output
    df = df[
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

    print(f"Industry records: {df['industry'].nunique()}")
    print(f"Rows after reshaping: {len(df)}")
    print(f"ONS x markers: {df['ons_x_marker'].sum()}")
    print(f"Missing numeric pay gaps: {df['pay_gap'].isna().sum()}")

    cleaned_sheets.append(df)

# Combine All, Full-Time and Part-Time into one dataset
cleaned_data = pd.concat(cleaned_sheets, ignore_index=True)

# Save the cleaned data as a CSV file
cleaned_data.to_csv(output_path, index=False)

# Display a summary of the cleaning results
print("\n" + "=" * 70)
print("CLEANING SUMMARY")
print("=" * 70)

print(f"Source workbook: {workbook_path.name}")
print(f"Output file: {output_path}")
print(f"Total rows: {len(cleaned_data)}")
print(f"Total columns: {len(cleaned_data.columns)}")

print("\nRows by working pattern:")
print(cleaned_data["working_pattern"].value_counts().to_string())

print("\nRows by measure:")
print(cleaned_data["measure"].value_counts().to_string())

print("\nMissing numeric pay gaps:")
print(cleaned_data["pay_gap"].isna().sum())

print("\nONS x markers:")
print(cleaned_data["ons_x_marker"].sum())

print("\nFirst 10 rows:")
print(cleaned_data.head(10).to_string(index=False))

print("\n" + "=" * 70)
print("CLEANING COMPLETE")
print("=" * 70)
