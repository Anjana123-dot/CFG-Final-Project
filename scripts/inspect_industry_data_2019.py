
from pathlib import Path
import pandas as pd

project_dir = Path(__file__).resolve().parent.parent
raw_dir = project_dir / "Gender_Pay_Gap_Data" / "raw"

matches = [
    file for file in raw_dir.rglob("*.xlsx")
    if "2019" in file.name
    and "table 4.12" in file.name.lower()
    and "sic07 industry" in file.name.lower()
]

if len(matches) != 1:
    print(f"Expected one workbook, found {len(matches)}.")
else:
    input_file = matches[0]

    for sheet in ["All", "Full-Time", "Part-Time"]:
        print(f"\n{'=' * 60}")
        print(f"WORKSHEET: {sheet}")
        print("=" * 60)

        df = pd.read_excel(
            input_file,
            sheet_name=sheet,
            header=4
        )

        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nFirst 25 rows (all columns):")
        print(df.head(25).to_string(index=False))

        print("\nData types:")
        print(df.dtypes.to_string())

        print("\nMissing values by column:")
        print(df.isna().sum().to_string())

        print("\nRows containing quality-related symbols or notes:")
        for column in df.columns:
            if df[column].dtype == "object" or isinstance(
                df[column].dtype, pd.StringDtype
            ):
                mask = df[column].astype("string").str.contains(
                    r"[a-zA-Z*†‡]",
                    regex=True,
                    na=False
                )
                if mask.any():
                    print(f"\nColumn: {column}")
                    print(df.loc[mask].head(10).to_string(index=False))
