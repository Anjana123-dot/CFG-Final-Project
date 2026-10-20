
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

print("=" * 70)
print("2024 ONS INDUSTRY GENDER PAY-GAP WORKBOOK INSPECTION")
print("=" * 70)
print(f"\nWorkbook: {workbook_path.name}")

# Display workbook sheets
excel_file = pd.ExcelFile(workbook_path)

print("\nWORKSHEETS")
print("-" * 70)

for sheet in excel_file.sheet_names:
    print(f"- {sheet}")

# Inspect every worksheet without assuming the header row
for sheet in excel_file.sheet_names:
    print("\n" + "=" * 70)
    print(f"SHEET: {sheet}")
    print("=" * 70)

    raw = pd.read_excel(
        workbook_path,
        sheet_name=sheet,
        header=None,
        dtype=object
    )

    print(f"\nRaw shape: {raw.shape[0]} rows x {raw.shape[1]} columns")

    print("\nFirst 12 rows (raw, without headers):")
    print(raw.head(12).to_string(index=True, header=True))

    print("\nLast 10 rows (raw, without headers):")
    print(raw.tail(10).to_string(index=True, header=True))

    print("\nNon-empty cell counts by row (first 15 rows):")
    print(raw.notna().sum(axis=1).head(15).to_string())

    print("\nRows containing industry-related keywords:")
    for index, row in raw.iterrows():
        values = row.tolist()
        if any(
            isinstance(value, str)
            and (
                "NOT CLASSIFIED" in value.upper()
                or "INDUSTRY" in value.upper()
                or "SIC" in value.upper()
            )
            for value in values
        ):
            print(f"Row {index}: {values}")

    print("\nRaw missing-value count by column:")
    print(raw.isna().sum().to_string())

print("\n" + "=" * 70)
print("INSPECTION COMPLETE — NO SOURCE DATA WAS MODIFIED")
print("=" * 70)
