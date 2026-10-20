
# Import Path so I can locate the source workbook and save the cleaned data
from pathlib import Path

# Import pandas so I can clean and reshape the data
import pandas as pd


# Set the folder containing the revised 2021 ONS workbooks
raw_folder = Path(
    "Gender_Pay_Gap_Data/raw/genderpaygap2021updatedrevised"
)

# Set the folder where I will save the cleaned CSV
output_folder = Path("Gender_Pay_Gap_Data/processed")

# Find the 2021 industry-level SIC07 Table 4.12 workbook
file_path = next(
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

# Stop the script if the source workbook cannot be found
if file_path is None:
    raise FileNotFoundError(
        "The 2021 SIC07 Industry Table 4.12 workbook "
        "could not be found."
    )


# List the three worksheets containing employee-group data
working_patterns = {
    "All": "All employees",
    "Full-Time": "Full-Time",
    "Part-Time": "Part-Time",
}

# List the summary rows that should not be included as individual industries
summary_rows = [
    "ALL EMPLOYEES",
    "All Industries and Services",
    "All Index of Production Industries",
    "All Manufacturing",
    "All Service Industries",
]

# Store the cleaned data from each worksheet here
cleaned_data = []


# Read and clean each worksheet separately
for sheet_name, working_pattern in working_patterns.items():

    # Read the worksheet using row 5 as the column headings
    # header=4 means Pandas uses the fifth Excel row as the header
    df = pd.read_excel(
        file_path,
        sheet_name=sheet_name,
        header=4
    )

    # Keep only the four columns needed for the project
    df = df[["Description", "Code", "median", "mean"]].copy()

    # Remove rows where the industry description is missing
    df = df.dropna(subset=["Description"]).copy()

    # Remove extra spaces from industry descriptions
    df["Description"] = df["Description"].astype("string").str.strip()

    # Remove the five summary rows
    # These are totals or group summaries, not individual industries
    df = df[~df["Description"].isin(summary_rows)].copy()

    # Remove the explanatory footnote and source rows
    footer_rows = df["Description"].str.startswith(
        ("^", "^^", "Source:"),
        na=False
    )
    df = df[~footer_rows].copy()

    # Rename the columns to match the project's standard format
    df = df.rename(
        columns={
            "Description": "industry",
            "Code": "industry_code",
            "median": "Median",
            "mean": "Mean",
        }
    )

    # Clean the industry codes and store them as text
    # This helps preserve the original codes without treating them as numbers
    df["industry_code"] = (
        df["industry_code"]
        .astype("string")
        .str.strip()
    )

    # Convert blank industry codes into proper missing values
    df["industry_code"] = df["industry_code"].replace("", pd.NA)

    # Keep a copy of the original Median and Mean values
    # This allows me to identify ONS x markers before converting figures
    original_values = df[["Median", "Mean"]].copy()

    # Reshape Median and Mean into separate rows
    # Each industry will have one row for Median and one for Mean
    df = df.melt(
        id_vars=["industry", "industry_code"],
        value_vars=["Median", "Mean"],
        var_name="gap_measure",
        value_name="gap_percent"
    )

    # Reshape the original values in the same order
    # This lets me identify which missing values came from an ONS x marker
    original_long = original_values.melt(
        var_name="gap_measure",
        value_name="original_value"
    )

    # Confirm that the reshaped original values align with the cleaned data
    if len(original_long) != len(df):
        raise ValueError(
            f"Unexpected row mismatch in the {sheet_name} worksheet."
        )

    # Mark values that the ONS originally reported as x
    original_text = (
        original_long["original_value"]
        .astype("string")
        .str.strip()
        .str.lower()
    )
    was_x = original_text.eq("x").fillna(False)

    # Convert the pay-gap figures to numeric values
    # Strip spaces and handle x markers consistently
    df["gap_percent"] = pd.to_numeric(
        df["gap_percent"]
        .astype("string")
        .str.strip()
        .replace({"x": pd.NA, "X": pd.NA, "": pd.NA}),
        errors="coerce"
    )

    # Add a quality flag so missing or unreliable values can be identified
    df["quality_flag"] = ""

    # Flag values that were marked x in the original workbook
    df.loc[was_x.to_numpy(), "quality_flag"] = (
        "Unreliable/unavailable (ONS x)"
    )

    # Flag records where the industry code is missing
    missing_code = df["industry_code"].isna()
    df.loc[missing_code, "quality_flag"] = (
        df.loc[missing_code, "quality_flag"]
        .apply(
            lambda flag: (
                f"{flag}; Missing industry code"
                if flag
                else "Missing industry code"
            )
        )
    )

    # Add the year and the employee group for this worksheet
    df["year"] = 2021
    df["working_pattern"] = working_pattern

    # Put the columns into the agreed order for the project
    df = df[
        [
            "industry_code",
            "industry",
            "year",
            "working_pattern",
            "gap_measure",
            "gap_percent",
            "quality_flag",
        ]
    ]

    # Store this cleaned worksheet so I can combine all three later
    cleaned_data.append(df)


# Combine the three cleaned worksheets into one dataset
cleaned_df = pd.concat(cleaned_data, ignore_index=True)

# Create the processed folder if it does not already exist
output_folder.mkdir(parents=True, exist_ok=True)

# Set the output filename for the cleaned 2021 data
output_file = output_folder / "pay_gap_clean_2021.csv"

# Save the cleaned data without adding an extra index column
cleaned_df.to_csv(output_file, index=False)


# Print a summary so I can check the output
print("2021 industry pay-gap data cleaned successfully.")
print("Source workbook:", file_path.name)
print("Output file:", output_file)
print("Total rows:", len(cleaned_df))

# Show the number of rows for each employee group
print("\nRows by working pattern:")
print(cleaned_df["working_pattern"].value_counts().to_string())

# Show the number of rows for each pay-gap measure
print("\nRows by pay-gap measure:")
print(cleaned_df["gap_measure"].value_counts().to_string())

# Count missing industry codes
print("\nMissing industry codes:", cleaned_df["industry_code"].isna().sum())

# Count missing numeric pay-gap values
print("Missing pay-gap values:", cleaned_df["gap_percent"].isna().sum())

# Count values marked with the ONS x flag
print(
    "ONS x flags:",
    cleaned_df["quality_flag"]
    .str.contains("ONS x", na=False)
    .sum()
)

# Count records flagged for missing industry codes
print(
    "Missing-code flags:",
    cleaned_df["quality_flag"]
    .str.contains("Missing industry code", na=False)
    .sum()
)

# Check for duplicate records using the expected industry-level identifiers
duplicate_columns = [
    "industry_code",
    "industry",
    "year",
    "working_pattern",
    "gap_measure",
]
print(
    "Duplicate records:",
    cleaned_df.duplicated(subset=duplicate_columns).sum()
)

# Display a few rows so I can check the final structure
print("\nFirst 10 cleaned rows:")
print(cleaned_df.head(10).to_string(index=False))
