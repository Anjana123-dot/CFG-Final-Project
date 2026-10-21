
from pathlib import Path
import pandas as pd

# Set up the project folders
project_dir = Path(__file__).resolve().parent.parent
raw_dir = project_dir / "Gender_Pay_Gap_Data" / "raw"
output_dir = project_dir / "Gender_Pay_Gap_Data" / "processed"

# Find the 2019 SIC07 industry workbook
matches = [
    file for file in raw_dir.rglob("*.xlsx")
    if "2019" in file.name
    and "table 4.12" in file.name.lower()
    and "sic07 industry" in file.name.lower()
]

if len(matches) != 1:
    raise FileNotFoundError(
        f"Expected one 2019 industry workbook, found {len(matches)}."
    )

input_file = matches[0]
output_dir.mkdir(parents=True, exist_ok=True)

# Define the employee groups to process
sheet_patterns = {
    "All": "All employees",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time"
}

# Exclude summary rows so the dataset focuses on individual industries
summary_rows = [
    "ALL EMPLOYEES",
    "All Industries and Services",
    "All Index of Production Industries",
    "All Manufacturing",
    "All Service Industries"
]


def clean_industry_code(code):
    """Keep industry codes as text and preserve leading zeros."""
    if pd.isna(code):
        return pd.NA

    code = str(code).strip()

    if code.endswith(".0"):
        code = code[:-2]

    if code.isdigit():
        return code.zfill(2)

    return code


all_data = []

# Read and clean all three worksheets
for sheet_name, working_pattern in sheet_patterns.items():

    # The column headings are on Excel row 5
    df = pd.read_excel(
        input_file,
        sheet_name=sheet_name,
        header=4,
        dtype={"Code": "string"}
    )

    # Keep only the columns required for analysis
    df = df[["Description", "Code", "median", "mean"]].copy()

    # Rename columns consistently
    df = df.rename(columns={
        "Description": "industry",
        "Code": "industry_code",
        "median": "median_pay_gap_pct",
        "mean": "mean_pay_gap_pct"
    })

    # Remove rows where both industry description and code are missing
    df = df.dropna(
        subset=["industry", "industry_code"],
        how="all"
    )

    # Clean industry descriptions
    df["industry"] = df["industry"].astype("string").str.strip()

    # Remove summary rows and source notes
    df = df[
        df["industry"].notna()
        & ~df["industry"].isin(summary_rows)
        & ~df["industry"].str.startswith(
            ("^", "Source:"), na=False
        )
    ].copy()

    # Clean industry codes
    df["industry_code"] = df["industry_code"].apply(
        clean_industry_code
    )

    # Reshape median and mean figures into separate rows
    df = df.melt(
        id_vars=["industry_code", "industry"],
        value_vars=["median_pay_gap_pct", "mean_pay_gap_pct"],
        var_name="gap_measure",
        value_name="raw_gap_value"
    )

    # Use clear names for the two measures
    df["gap_measure"] = df["gap_measure"].map({
        "median_pay_gap_pct": "Median",
        "mean_pay_gap_pct": "Mean"
    })

    # Identify ONS x markers before converting values to numbers
    marked_x = (
        df["raw_gap_value"]
        .astype("string")
        .str.strip()
        .str.lower()
        .eq("x")
        .fillna(False)
    )

    # Convert pay-gap values to numbers.
    # Unavailable or non-numeric values become missing, not zero.
    df["gap_percent"] = pd.to_numeric(
        df["raw_gap_value"],
        errors="coerce"
    )

    # Record the status of each estimate
    df["quality_flag"] = "Published"

    df.loc[
        marked_x,
        "quality_flag"
    ] = "Unreliable/unavailable (ONS x)"

    df.loc[
        df["raw_gap_value"].isna(),
        "quality_flag"
    ] = "Missing"

    # Add year and employee group
    df["year"] = 2019
    df["working_pattern"] = working_pattern

    # Flag missing industry codes without inventing replacements
    no_code = df["industry_code"].isna()

    df.loc[
        no_code & df["quality_flag"].eq("Published"),
        "quality_flag"
    ] = "Published; review industry code"

    df.loc[
        no_code & df["quality_flag"].eq("Missing"),
        "quality_flag"
    ] = "Missing; review industry code"

    df.loc[
        no_code
        & df["quality_flag"].eq("Unreliable/unavailable (ONS x)"),
        "quality_flag"
    ] = (
        "Unreliable/unavailable (ONS x); review industry code"
    )

    # Keep the agreed column order
    df = df[
        [
            "industry_code",
            "industry",
            "year",
            "working_pattern",
            "gap_measure",
            "gap_percent",
            "quality_flag"
        ]
    ]

    all_data.append(df)

# Combine all employee groups into one dataset
cleaned_df = pd.concat(all_data, ignore_index=True)

# Save the cleaned CSV without changing the original workbook
output_file = output_dir / "pay_gap_clean_2019.csv"
cleaned_df.to_csv(output_file, index=False)

# Report the results
print("2019 data cleaning completed.")
print(f"Source workbook: {input_file.name}")
print(f"Rows saved: {len(cleaned_df)}")
print(f"Output file: {output_file}")

print("\nRows by working pattern:")
print(
    cleaned_df["working_pattern"]
    .value_counts()
    .to_string()
)

print("\nQuality check:")
print(
    cleaned_df["quality_flag"]
    .value_counts()
    .to_string()
)

print("\nMissing values by column:")
print(
    cleaned_df.isna()
    .sum()
    .to_string()
)

print("\nDuplicate rows:", cleaned_df.duplicated().sum())

print("\nFirst 10 cleaned rows:")
print(cleaned_df.head(10).to_string(index=False))

# Inspect records requiring industry-code review
print("\nRows requiring industry-code review:")
print(
    cleaned_df.loc[
        cleaned_df["industry_code"].isna(),
        [
            "industry",
            "working_pattern",
            "gap_measure",
            "gap_percent",
            "quality_flag"
        ]
    ].to_string(index=False)
)

