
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

# Check that the original workbook exists before inspecting it
if not workbook.exists():
    raise FileNotFoundError(f"Workbook not found: {workbook}")

print("=" * 70)
print("INSPECTING 2023 INDUSTRY GENDER PAY-GAP DATA")
print("=" * 70)
print(f"Workbook: {workbook.name}")

# Check which sheets are available in the workbook
excel = pd.ExcelFile(workbook)
print("\nSheets:", excel.sheet_names)

# Inspect each working pattern separately
for sheet in ["All", "Full-Time", "Part-Time"]:

    # Read the sheet without treating any row as the column headers
    df = pd.read_excel(workbook, sheet_name=sheet, header=None)

    print("\n" + "=" * 70)
    print(f"SHEET: {sheet}")
    print("=" * 70)

    # Check the number of rows and columns in the sheet
    print("Dimensions:", df.shape)

    # Display the first rows to check the headings and summary figures
    print("\nFirst 16 rows:")
    print(df.head(16).to_string(index=True, header=False))

    # Display the final industry records before the notes and footers
    print("\nLast 8 rows:")
    print(df.tail(8).to_string(index=True, header=False))

    # Industry records run from Pandas index 10 to index 119
    industries = df.iloc[10:120, :4].copy()
    industries.columns = ["industry", "industry_code", "median", "mean"]

    # Check how many x markers appear in each pay-gap measure
    for measure in ["median", "mean"]:
        values = industries[measure]

        x_count = (
            values.astype(str)
            .str.strip()
            .str.lower()
            .eq("x")
            .sum()
        )

        # Convert values to numbers for checking; x markers become missing
        numeric_values = pd.to_numeric(values, errors="coerce")

        print(f"\n{measure.title()} pay gap:")
        print("x markers:", x_count)
        print("Numeric values:", numeric_values.notna().sum())
        print("Missing after conversion:", numeric_values.isna().sum())
        print("Negative values:", (numeric_values < 0).sum())
        print("Zero values:", (numeric_values == 0).sum())

    # Check the industry names and codes, including NOT CLASSIFIED
    print("\nIndustry records:", len(industries))
    print("Missing industry names:", industries["industry"].isna().sum())
    print("Missing industry codes:", industries["industry_code"].isna().sum())
    print(
        "NOT CLASSIFIED records:",
        industries["industry"].astype(str).str.strip()
        .str.upper().eq("NOT CLASSIFIED").sum()
    )

print("\nInspection complete. The original workbook has not been changed.")
