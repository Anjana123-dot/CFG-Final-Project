
from pathlib import Path
import pandas as pd

# Set up the folders for the raw and cleaned data
project_dir = Path(__file__).resolve().parent.parent
raw_dir = (
    project_dir
    / "Gender_Pay_Gap_Data"
    / "raw"
    / "ashegenderpaygap2025provisional"
)
output_dir = project_dir / "Gender_Pay_Gap_Data" / "processed"

# Find the 2025 ONS industry workbook
input_file = raw_dir / (
    "PROV - SIC07 Industry (2) SIC2007 Table 4.12  "
    "Gender pay gap 2025.xlsx"
)

# Create the processed folder if it doesn't exist
output_dir.mkdir(parents=True, exist_ok=True)

# Read the All worksheet from the workbook
df = pd.read_excel(input_file, sheet_name="All", header=4)

# Keep the columns needed for the analysis
df = df[["Description", "Code", "median", "mean"]].copy()

# Rename the columns to make them easier to work with
df = df.rename(columns={
    "Description": "industry",
    "Code": "industry_code",
    "median": "median_pay_gap_pct",
    "mean": "mean_pay_gap_pct"
})

# Remove empty rows and clean up industry descriptions
df = df.dropna(how="all")
df["industry"] = df["industry"].astype("string").str.strip()

# Remove notes and source information from the bottom of the table
df = df[
    df["industry"].notna()
    & ~df["industry"].str.startswith(("^", "Source:"), na=False)
].copy()

# Remove summary rows because we need individual industry data
summary_rows = [
    "ALL EMPLOYEES",
    "All Industries and Services",
    "All Index of Production Industries",
    "All Manufacturing",
    "All Service Industries"
]

df = df[~df["industry"].isin(summary_rows)].copy()

# Keep industry codes as text so codes like 01 stay as 01
def clean_industry_code(code):
    if pd.isna(code):
        return pd.NA

    code = str(code).strip()

    if code.endswith(".0"):
        code = code[:-2]

    if code.isdigit():
        return code.zfill(2)

    return code

df["industry_code"] = df["industry_code"].apply(clean_industry_code)

# Convert pay-gap figures to numbers
# Values such as x will be treated as missing, not as zero
for column in ["median_pay_gap_pct", "mean_pay_gap_pct"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Put mean and median figures into separate rows
df = df.melt(
    id_vars=["industry_code", "industry"],
    value_vars=["median_pay_gap_pct", "mean_pay_gap_pct"],
    var_name="gap_measure",
    value_name="gap_percent"
)

# Give the measures clearer names
df["gap_measure"] = df["gap_measure"].map({
    "median_pay_gap_pct": "Median",
    "mean_pay_gap_pct": "Mean"
})

# Add the year and working pattern
df["year"] = 2025
df["working_pattern"] = "All employees"

# Mark which values are present and which are missing
df["quality_flag"] = df["gap_percent"].apply(
    lambda value: "Missing" if pd.isna(value) else "Published"
)

# Keep rows with no industry code separate for review
df.loc[df["industry_code"].isna(), "quality_flag"] = (
    df.loc[df["industry_code"].isna(), "quality_flag"]
    .apply(lambda flag: "Review - no industry code" if flag == "Published"
           else "Missing; review industry code")
)

# Put the columns in the agreed order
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

# Save the cleaned data without changing the original workbook or CSV
output_file = output_dir / "pay_gap_clean_2025.csv"
df.to_csv(output_file, index=False)

# Check the results
print("Data cleaning completed.")
print(f"Rows saved: {len(df)}")
print(f"Output file: {output_file}")

print("\nPreview of cleaned data:")
print(df.head(10).to_string(index=False))

print("\nQuality check:")
print(df["quality_flag"].value_counts(dropna=False).to_string())

print("\nRows without an industry code:")
print(
    df.loc[df["industry_code"].isna(), ["industry", "gap_measure"]]
    .to_string(index=False)
)

print("\nDuplicate rows:", df.duplicated().sum())


