
from pathlib import Path
import pandas as pd

# Find the original workbook and the cleaned CSV
project_folder = Path(__file__).resolve().parent.parent

workbook = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "raw"
    / "genderpaygap2023revised"
    / "SIC07 Industry (2) SIC2007 Table 4.12  Gender pay gap 2023.xlsx"
)

csv_file = (
    project_folder
    / "Gender_Pay_Gap_Data"
    / "processed"
    / "pay_gap_clean_2023.csv"
)

if not workbook.exists():
    raise FileNotFoundError(f"Original workbook not found: {workbook}")

if not csv_file.exists():
    raise FileNotFoundError(f"Cleaned CSV not found: {csv_file}")

cleaned = pd.read_csv(csv_file)

# Turn source values into numbers while keeping track of ONS x markers
def read_source_value(value):
    if pd.isna(value):
        return None, False

    if str(value).strip().lower() == "x":
        return None, True

    return float(value), False


def normalise_code(value):
    if pd.isna(value) or str(value).strip() == "":
        return None
    return str(value).strip()


# Rebuild the expected records directly from the original workbook
source_records = []

for sheet in ["All", "Full-Time", "Part-Time"]:
    source = pd.read_excel(workbook, sheet_name=sheet, header=4)

    # Keep the 110 industry records, excluding summary and footer rows
    industries = source.iloc[5:115, :4].copy()
    industries.columns = ["industry", "industry_code", "median", "mean"]

    for _, row in industries.iterrows():
        industry = str(row["industry"]).strip()
        industry_code = normalise_code(row["industry_code"])

        for measure in ["median", "mean"]:
            pay_gap, has_x_marker = read_source_value(row[measure])

            source_records.append({
                "industry": industry,
                "industry_code": industry_code,
                "working_pattern": sheet,
                "year": 2023,
                "measure": measure.capitalize(),
                "source_pay_gap": pay_gap,
                "source_x_marker": has_x_marker,
            })

source_df = pd.DataFrame(source_records)

# Make the industry codes comparable between Excel and CSV
cleaned["industry_code_normalised"] = cleaned["industry_code"].map(
    normalise_code
)

# Match each source record to its corresponding cleaned record
keys = ["industry", "working_pattern", "year", "measure"]

comparison = source_df.merge(
    cleaned,
    on=keys,
    how="outer",
    indicator=True,
    suffixes=("_source", "_cleaned"),
)

# Check the values and marker flags record by record
matched = comparison["_merge"].eq("both")

codes_match = (
    comparison.loc[matched, "industry_code_source"].fillna("").eq(
        comparison.loc[matched, "industry_code_normalised"].fillna("")
    )
)

source_values = comparison.loc[matched, "source_pay_gap"]
cleaned_values = comparison.loc[matched, "pay_gap"]

values_match = (
    source_values.isna() & cleaned_values.isna()
) | (
    source_values.notna()
    & cleaned_values.notna()
    & (source_values - cleaned_values).abs().le(1e-9)
)

markers_match = comparison.loc[matched, "source_x_marker"].eq(
    comparison.loc[matched, "ons_x_marker"]
)

print("=" * 70)
print("2023 CLEANED DATA: COMPARISON WITH ORIGINAL ONS WORKBOOK")
print("=" * 70)

checks = {
    "Source contains 660 expected records": len(source_df) == 660,
    "Cleaned CSV contains 660 records": len(cleaned) == 660,
    "Every source record has a matching cleaned record": matched.all(),
    "No extra cleaned records": not comparison["_merge"].eq("right_only").any(),
    "Industry codes match the source": codes_match.all(),
    "Pay-gap values match the source": values_match.all(),
    "ONS x markers match the source": markers_match.all(),
}

for description, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {description}")

print("\n" + "=" * 70)
print("COMPARISON SUMMARY")
print("=" * 70)
print(f"Records in source comparison: {len(comparison)}")
print(f"Matched records: {matched.sum()}")
print(f"Source records without a match: {(comparison['_merge'] == 'left_only').sum()}")
print(f"Extra cleaned records: {(comparison['_merge'] == 'right_only').sum()}")
print(f"Industry code mismatches: {(~codes_match).sum()}")
print(f"Pay-gap value mismatches: {(~values_match).sum()}")
print(f"ONS marker mismatches: {(~markers_match).sum()}")

if all(checks.values()):
    print("\nAll source-comparison checks passed.")
else:
    print("\nSome checks failed. Review the results before continuing.")

    # Show a sample of records that did not match
    print("\nRecords with missing source or cleaned matches:")
    print(
        comparison.loc[~matched, keys + ["_merge"]]
        .head(20)
        .to_string(index=False)
    )

    if not codes_match.all():
        print("\nIndustry code mismatches:")
        print(
            comparison.loc[matched].loc[
                ~codes_match.to_numpy(),
                keys + ["industry_code_source", "industry_code_normalised"],
            ].head(20).to_string(index=False)
        )

    if not values_match.all():
        print("\nPay-gap value mismatches:")
        print(
            comparison.loc[matched].loc[
                ~values_match.to_numpy(),
                keys + ["source_pay_gap", "pay_gap"],
            ].head(20).to_string(index=False)
        )

    if not markers_match.all():
        print("\nONS marker mismatches:")
        print(
            comparison.loc[matched].loc[
                ~markers_match.to_numpy(),
                keys + ["source_x_marker", "ons_x_marker"],
            ].head(20).to_string(index=False)
        )
