
from pathlib import Path
import pandas as pd

# Locate the project folders
project_dir = Path(__file__).resolve().parent.parent
raw_dir = project_dir / "Gender_Pay_Gap_Data" / "raw" / "ashegenderpaygap2025provisional"
output_dir = project_dir / "Gender_Pay_Gap_Data" / "processed"

# Select the ONS industry workbook
input_file = raw_dir / (
    "PROV - SIC07 Industry (2) SIC2007 Table 4.12  "
    "Gender pay gap 2025.xlsx"
)

# Create the processed-data folder if it doesn't exist
output_dir.mkdir(parents=True, exist_ok=True)

# Read the All worksheet using the correct header row
df = pd.read_excel(input_file, sheet_name="All", header=4)

# Keep only the columns needed for industry pay-gap analysis
df = df[["Description", "Code", "median", "mean"]].copy()

# Give the columns consistent names
df = df.rename(columns={
    "Description": "industry",
    "Code": "industry_code",
    "median": "median_pay_gap_pct",
    "mean": "mean_pay_gap_pct"
})

# Remove completely empty rows
df = df.dropna(how="all")
# Keep industry codes as two-digit strings (e.g. 05, 06, 11)
df["industry_code"] = df["industry_code"].apply(
    lambda code: str(int(code)).zfill(2) if pd.notna(code) and str(code).strip().isdigit()
    else code
)

# Convert pay-gap values to numeric where possible.
# Values such as 'x' become missing values rather than causing errors.
for column in ["median_pay_gap_pct", "mean_pay_gap_pct"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Save the cleaned data separately from the original workbook
output_file = output_dir / "industry_gender_pay_gap_2025.csv"
df.to_csv(output_file, index=False)

print("Data cleaning completed.")
print(f"Rows saved: {len(df)}")
print(f"Output file: {output_file}")
print("\nPreview of cleaned data:")
print(df.head(10).to_string(index=False))
