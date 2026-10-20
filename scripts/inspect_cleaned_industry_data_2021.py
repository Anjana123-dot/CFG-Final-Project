
from pathlib import Path
import pandas as pd

# Load the cleaned 2021 dataset
file_path = Path(
    "Gender_Pay_Gap_Data/processed/pay_gap_clean_2021.csv"
)

df = pd.read_csv(file_path)

print("=" * 60)
print("CLEANED 2021 DATA: DETAILED INSPECTION")
print("=" * 60)

# 1. Check the columns and data types
print("\n1. COLUMN NAMES AND ORDER")
print(df.columns.tolist())

print("\nDATA TYPES")
print(df.dtypes.to_string())

# 2. Check the overall structure
print("\n2. DATASET SHAPE")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\n3. MISSING VALUES BY COLUMN")
print(df.isna().sum().to_string())

# 3. Check records by working pattern
print("\n4. ROW COUNTS BY WORKING PATTERN")
print(df["working_pattern"].value_counts().to_string())

print("\nMISSING PAY-GAP VALUES BY WORKING PATTERN")
print(
    df.groupby("working_pattern")["gap_percent"]
    .apply(lambda values: values.isna().sum())
    .to_string()
)

# 4. Check the pay-gap measures
print("\n5. ROW COUNTS BY PAY-GAP MEASURE")
print(df["gap_measure"].value_counts().to_string())

# 5. Check quality flags
print("\n6. QUALITY FLAG COUNTS")
print(df["quality_flag"].value_counts(dropna=False).to_string())

print("\nROWS FLAGGED WITH ONS x")
print(
    df[df["quality_flag"].str.contains("ONS x", na=False)]
    .to_string(index=False)
)

# 6. Check missing industry codes
print("\n7. RECORDS WITH MISSING INDUSTRY CODES")
print(
    df[df["industry_code"].isna()][
        [
            "industry_code",
            "industry",
            "working_pattern",
            "gap_measure",
            "gap_percent",
            "quality_flag",
        ]
    ].to_string(index=False)
)

# 7. Check NOT CLASSIFIED records
print("\n8. NOT CLASSIFIED RECORDS")
print(
    df[df["industry"].str.upper().eq("NOT CLASSIFIED")].to_string(
        index=False
    )
)

# 8. Check negative and genuine zero values
print("\n9. NEGATIVE PAY-GAP VALUES")
negative_rows = df[df["gap_percent"] < 0]
print("Count:", len(negative_rows))
print(negative_rows.to_string(index=False))

print("\n10. ZERO PAY-GAP VALUES")
zero_rows = df[df["gap_percent"] == 0]
print("Count:", len(zero_rows))
print(zero_rows.to_string(index=False))

# 9. Check for duplicate records
duplicate_columns = [
    "industry_code",
    "industry",
    "year",
    "working_pattern",
    "gap_measure",
]

print("\n11. DUPLICATE RECORDS")
duplicates = df[df.duplicated(subset=duplicate_columns, keep=False)]
print("Count:", len(duplicates))
print(duplicates.to_string(index=False))

# 10. Check that every record has the expected year
print("\n12. YEAR VALUES")
print(df["year"].value_counts(dropna=False).to_string())

print("\nINSPECTION COMPLETE")
