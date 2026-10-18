
from pathlib import Path
import pandas as pd

# Locate project folders
project_dir = Path(__file__).resolve().parent.parent
raw_file = (
    project_dir / "Gender_Pay_Gap_Data" / "raw"
    / "JOBS03" / "jobs03sep2026.xls"
)
output_dir = project_dir / "Gender_Pay_Gap_Data" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

# Read the female employee-jobs worksheet
df = pd.read_excel(
    raw_file,
    sheet_name="5. UK female",
    header=None
)

# The workbook has industry descriptions in row 4,
# SIC sections in row 5, divisions in row 6,
# and quarterly observations from row 7 onwards.
industry_names = df.iloc[3].tolist()
sic_sections = df.iloc[4].tolist()
sic_divisions = df.iloc[5].tolist()

# Keep the date column and industry columns
# Exclude the first two non-industry columns.
data = df.iloc[6:, [0] + list(range(2, df.shape[1]))].copy()

# Give the quarterly date column a consistent name.
data = data.rename(columns={0: "quarter"})

# Convert the wide table into one row per quarter and industry.
data = data.melt(
    id_vars="quarter",
    var_name="column_index",
    value_name="female_jobs_thousands"
)

# Attach industry details using the original column positions.
data["industry"] = data["column_index"].map(
    lambda i: industry_names[i]
)
data["sic_section"] = data["column_index"].map(
    lambda i: sic_sections[i]
)
data["sic_division"] = data["column_index"].map(
    lambda i: sic_divisions[i]
)

# Remove blank dates and rows without industry descriptions.
data = data.dropna(subset=["quarter", "industry"]).copy()
data["quarter"] = data["quarter"].astype(str).str.strip()
data["industry"] = data["industry"].astype(str).str.strip()

# Convert figures to numeric where possible.
data["female_jobs_thousands"] = pd.to_numeric(
    data["female_jobs_thousands"], errors="coerce"
)

# Keep only rows that represent a quarter, not workbook notes.
data = data[data["quarter"].str.match(
    r"^(Mar|Jun|Sep|Dec)\s+\d{2}", case=False, na=False
)].copy()

# Save the cleaned female data.
output_file = output_dir / "jobs03_female_long.csv"
data.to_csv(output_file, index=False)

print("Female JOBS03 data reshaped.")
print(f"Rows saved: {len(data)}")
print(f"Output file: {output_file}")
print("\nPreview:")
print(data.head(10).to_string(index=False))


# Basic data-quality checks
print("\n--- Data quality checks ---")

print("Number of rows:", len(data))
print("Number of unique quarters:", data["quarter"].nunique())
print("Number of unique industries:", data["industry"].nunique())

print("\nMissing values:")
print(data[[
    "quarter",
    "industry",
    "sic_section",
    "sic_division",
    "female_jobs_thousands"
]].isna().sum())

print("\nDuplicate quarter-industry combinations:")
print(
    data.duplicated(
        subset=["quarter", "industry", "sic_division"]
    ).sum()
)

print("\nLatest quarters:")
print(data["quarter"].drop_duplicates().tail(8).to_list())

print("\nRows with missing SIC divisions:")
print(
    data[data["sic_division"].isna()][
        ["quarter", "industry", "female_jobs_thousands"]
    ].head(10).to_string(index=False)
)
