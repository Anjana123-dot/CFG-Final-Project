
from pathlib import Path
import pandas as pd

# Path to the original 2021 ONS workbook
workbook_path = Path(
    "Gender_Pay_Gap_Data/raw/genderpaygap2021updatedrevised/"
    "Sic07 Industry (2) SIC2007 Table 4.12  Gender pay gap 2021.xls"
)

# Check that the workbook exists
if not workbook_path.exists():
    raise FileNotFoundError(f"Workbook not found: {workbook_path}")

# Display the workbook's worksheet names
excel_file = pd.ExcelFile(workbook_path)

print("=" * 60)
print("2021 ONS WORKBOOK INSPECTION")
print("=" * 60)

print("\nWORKSHEETS:")
print(excel_file.sheet_names)

# Inspect each worksheet without assuming the header row
for sheet in excel_file.sheet_names:
    print("\n" + "=" * 60)
    print(f"WORKSHEET: {sheet}")
    print("=" * 60)

    df = pd.read_excel(
        workbook_path,
        sheet_name=sheet,
        header=None
    )

    print(f"Shape: {df.shape}")

    # Display the first 12 rows to identify headings and footers
    print("\nFirst 12 rows:")
    print(df.head(12).to_string(index=True, header=False))

    # Display the last 6 rows to identify footnotes and source notes
    print("\nLast 6 rows:")
    print(df.tail(6).to_string(index=True, header=False))
