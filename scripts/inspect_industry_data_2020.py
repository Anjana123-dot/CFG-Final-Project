
# Import Path so I can locate the revised 2020 workbook
from pathlib import Path

# Import pandas so I can read and inspect the Excel data
import pandas as pd


# Set the folder containing the revised 2020 ONS workbooks
raw_folder = Path(
    "Gender_Pay_Gap_Data/raw/updatedgenderpaygap2020revised1"
)

# Find the 2020 industry-level Table 4.12 workbook
file_path = next(
    (
        path for path in raw_folder.iterdir()
        if path.is_file()
        and "Table 4.12" in path.name
        and "2020" in path.name
        and path.suffix.lower() in [".xlsx", ".xls"]
    ),
    None
)

# Check that the workbook exists before inspecting it
if file_path is None:
    print("Table 4.12 for 2020 could not be found.")

else:
    # Print the filename so I can confirm the source
    print("Workbook:", file_path.name)

    # Check each worksheet containing employee-group data
    for sheet_name in ["All", "Full-Time", "Part-Time"]:

        # Read the worksheet using row 5 as the column headings
        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            header=4
        )

        # Keep only the four columns needed for the project
        df = df[["Description", "Code", "median", "mean"]].copy()

        # Remove rows where the industry description is missing
        df = df.dropna(subset=["Description"]).copy()

        # Remove any spaces around the industry descriptions
        df["Description"] = df["Description"].astype("string").str.strip()

        # Remove the five summary rows and the three footer rows
        summary_rows = [
            "ALL EMPLOYEES",
            "All Industries and Services",
            "All Index of Production Industries",
            "All Manufacturing",
            "All Service Industries",
        ]

        footer_rows = df["Description"].str.startswith(
            ("^", "^^", "Source:"),
            na=False
        )

        df = df[
            ~df["Description"].isin(summary_rows)
            & ~footer_rows
        ].copy()

        # Clean the industry codes while keeping them as text
        # This helps preserve codes such as 01 if they occur
        df["Code"] = df["Code"].astype("string").str.strip()

        # Display the number of rows left after removing summaries and notes
        print(f"\n--- {sheet_name} ---")
        print("Rows after removing summaries and footnotes:", len(df))

        # Count remaining missing industry codes
        print("Missing industry codes:", df["Code"].isna().sum())

        # Show the rows that still have no industry code
        print("\nRows with missing industry codes:")
        print(
            df[df["Code"].isna()][
                ["Description", "Code", "median", "mean"]
            ].to_string(index=False)
        )

        # Show the first and last five remaining rows for a visual check
        print("\nFirst five remaining rows:")
        print(df.head(5).to_string(index=False))

        print("\nLast five remaining rows:")
        print(df.tail(5).to_string(index=False))


