
from pathlib import Path
import pandas as pd

# Load the cleaned 2023 data
project_folder = Path(__file__).resolve().parent.parent
csv_file = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "processed"
    / "pay_gap_clean_2023.csv"
)

df = pd.read_csv(csv_file)

print("=" * 70)
print("FINAL VISUAL INSPECTION: CLEANED 2023 INDUSTRY DATA")
print("=" * 70)

# Check the beginning and end of the file
print("\nFIRST 10 RECORDS")
print(df.head(10).to_string(index=False))

print("\nLAST 10 RECORDS")
print(df.tail(10).to_string(index=False))

# Check that NOT CLASSIFIED has been kept
print("\nNOT CLASSIFIED RECORDS")
print(
    df[df["industry"] == "NOT CLASSIFIED"]
    .to_string(index=False)
)

# Inspect some records where ONS used x markers
print("\nEXAMPLES OF ONS X MARKERS")
print(
    df[df["ons_x_marker"]]
    .head(10)
    .to_string(index=False)
)

# Inspect negative values and zeros
print("\nEXAMPLES OF NEGATIVE PAY-GAP VALUES")
print(
    df[df["pay_gap"] < 0]
    .head(10)
    .to_string(index=False)
)

print("\nALL ZERO PAY-GAP VALUES")
print(
    df[df["pay_gap"] == 0]
    .to_string(index=False)
)

# Summarise records by working pattern and measure
print("\nRECORD COUNTS BY WORKING PATTERN AND MEASURE")
print(
    df.groupby(["working_pattern", "measure"])
    .size()
    .to_string()
)

print("\nVISUAL INSPECTION COMPLETE")
