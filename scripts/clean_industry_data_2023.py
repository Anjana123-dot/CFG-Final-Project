
from pathlib import Path
import pandas as pd

# Find the project folder and the original 2023 ONS workbook
project_folder = Path(__file__).resolve().parent.parent

workbook = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "raw"
    / "genderpaygap2023revised"
    / "SIC07 Industry (2) SIC2007 Table 4.12  Gender pay gap 2023.xlsx"
)

# Save the cleaned data in the processed folder
output_folder = project_folder / "Gender_Pay_Gap_Data" / "processed"
output_folder.mkdir(parents=True, exist_ok=True)
output_file = output_folder / "pay_gap_clean_2023.csv"

# Check that the source workbook exists before continuing
if not workbook.exists():
    raise FileNotFoundError(f"Workbook not found: {workbook}")

# Keep the original x marker so it is not confused with an ordinary blank
def clean_measure(value):
    if pd.isna(value):
        return None, False

    if str(value).strip().lower() == "x":
        return None, True

    return float(value), False


# Read each working-pattern sheet and keep only the industry records
cleaned_data = []

for sheet in ["All", "Full-Time", "Part-Time"]:
    df = pd.read_excel(workbook, sheet_name=sheet, header=4)

    # The industry records are Excel rows 11-120
    industries = df.iloc[5:115, :4].copy()
    industries.columns = ["industry", "industry_code", "median", "mean"]

    # Tidy the industry names and codes without removing NOT CLASSIFIED
    industries["industry"] = industries["industry"].astype(str).str.strip()
    industries["industry_code"] = industries["industry_code"].astype("string").str.strip()
    industries["industry_code"] = industries["industry_code"].replace("", pd.NA)

    # Store median and mean as separate records for each industry
    for _, row in industries.iterrows():
        for measure in ["median", "mean"]:
            pay_gap, has_x_marker = clean_measure(row[measure])

            # Flag values that ONS marks as unreliable or unavailable
            if has_x_marker:
                quality_flag = "Unreliable/unavailable (ONS x)"
            elif pd.isna(pay_gap):
                quality_flag = "Missing"
            elif pd.isna(row["industry_code"]):
                quality_flag = "Published; review industry code"
            else:
                quality_flag = "Published"

            cleaned_data.append({
                "industry": row["industry"],
                "industry_code": row["industry_code"],
                "working_pattern": sheet,
                "year": 2023,
                "measure": measure.capitalize(),
                "pay_gap": pay_gap,
                "quality_flag": quality_flag,
                "ons_x_marker": has_x_marker,
            })

# Put the records into a DataFrame with consistent columns
cleaned_df = pd.DataFrame(cleaned_data, columns=[
    "industry",
    "industry_code",
    "working_pattern",
    "year",
    "measure",
    "pay_gap",
    "quality_flag",
    "ons_x_marker",
])

# Save the cleaned dataset as a CSV
cleaned_df.to_csv(output_file, index=False)

print("=" * 70)
print("2023 INDUSTRY GENDER PAY-GAP DATA CLEANED")
print("=" * 70)
print(f"Source workbook: {workbook.name}")
print(f"Output file: {output_file}")
print(f"Rows saved: {len(cleaned_df)}")
print(f"Columns: {list(cleaned_df.columns)}")
print("\nRows per working pattern:")
print(cleaned_df["working_pattern"].value_counts().to_string())

print("\nRecords by measure:")
print(cleaned_df["measure"].value_counts().to_string())

print("\nONS x markers:", cleaned_df["ons_x_marker"].sum())
print("Missing numeric pay-gap values:", cleaned_df["pay_gap"].isna().sum())
print("Negative pay-gap values:", (cleaned_df["pay_gap"] < 0).sum())
print("Zero pay-gap values:", (cleaned_df["pay_gap"] == 0).sum())

print("\nQuality flags:")
print(cleaned_df["quality_flag"].value_counts().to_string())

print("\nCleaning complete. The original workbook has not been changed.")
