
from pathlib import Path
import pandas as pd


# Find the project folder and locate the original ONS data
project_folder = Path(__file__).resolve().parent.parent
raw_folder = project_folder / "Gender_Pay_Gap_Data" / "raw"


# Check that the data folder exists before inspecting files
if not raw_folder.exists():
    print(f"Data folder not found: {raw_folder}")
    print("Check that Gender_Pay_Gap_Data/raw exists in your project.")

else:
    # Find Excel workbooks with common Excel file extensions
    excel_files = sorted(
        file
        for pattern in ("*.xlsx", "*.xls", "*.xlsm")
        for file in raw_folder.rglob(pattern)
    )

    print(f"Data folder: {raw_folder}")
    print(f"Number of Excel files found: {len(excel_files)}")

    if not excel_files:
        print("No Excel files found. Check the folder and file locations.")

    # Inspect each workbook without modifying the original data
    for file in excel_files:
        print(f"\n{'=' * 60}")
        print(f"File: {file.name}")

        try:
            # Open the workbook and list its worksheets
            with pd.ExcelFile(file) as workbook:
                print("Worksheets:", workbook.sheet_names)

                # Preview the first five rows of each worksheet
                for sheet in workbook.sheet_names:
                    df = pd.read_excel(
                        workbook,
                        sheet_name=sheet,
                        nrows=5
                    )

                    print(f"\nWorksheet: {sheet}")
                    print(f"Columns: {list(df.columns)}")
                    print(df.to_string(index=False))

        except Exception as error:
            # Report a problem with this workbook and continue to the next
            print(f"Could not inspect this workbook: {error}")
