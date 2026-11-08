# Cleaning and Validation of Pay Gap Data (2019–2025)

**Final file:** [Validated pay gap data for 2019–2025](pay_gap_combined_clean.csv)

## Summary
The seven yearly files were loaded into one table of 4,620 rows (7 years × 660 rows). The original CSVs in the repo were not changed. Cleaned data is saved as new files.

## Output files

| File | Rows | Description |
|---|---|---|
| `pay_gap_combined_clean.csv` | 4,578 | Main file for the join. Every row has an industry code. |
| `pay_gap_not_classified.csv` | 42 | NOT CLASSIFIED rows with no industry code. Kept for reference, as they cannot match in a join. |

## Steps taken

1. **Loaded and combined** the seven yearly files into one table.

2. **Fixed industry codes.** In some years codes lost their leading zero (`1` instead of `01`). They were converted to text and padded to 2 characters, so all codes now appear in all 7 years.

3. **Merged inconsistent column names.** 2022–2024 used `measure` and `pay_gap`; the other years used `gap_measure` and `gap_percent`. These were merged into `gap_measure` and `gap_percent` and the duplicates dropped. No values were lost.

4. **Removed `ons_x_marker`.** It was redundant: it was `True` only where `gap_percent` is blank, and `quality_flag` already covered those rows.

5. **Standardised `quality_flag`** to two labels (`Published` / `Unreliable/unavailable (ONS x)`), derived from whether `gap_percent` is blank. Verified against the original flags: 3,887 published and 733 unavailable, with no rows where the old flag and the data disagreed.

6. **Standardised `working_pattern`.** Some rows said `All` and others `All employees`. These were merged into `All employees`.

7. **Handled NOT CLASSIFIED rows.** 42 rows (6 per year) have a blank `industry_code` and the industry "NOT CLASSIFIED". They cannot join on a code, so they were saved separately rather than deleted. A `code_note` column preserves the original wording ("Missing industry code" or "review industry code"). [Edit: 35 of the 42 have a note and 7 are blank because their original flag did not mention the code / all 42 hold the original flag text.]

## Checks passed
- All columns have consistent data types and units across years.
- No duplicates: each row is unique on `industry_code` + `year` + `working_pattern` + `gap_measure`.
- `gap_measure` has 2 labels and `working_pattern` has 3.

## Not yet done
- **The employment data has not been compared with these files.** Before joining, check its industry code format (text vs number, leading zeros, level of detail, letter codes) and which years it covers.
- The join itself.

## For the next person
- `industry_code` includes some letter codes (e.g. `0A`, `0B`) alongside 2-digit numeric codes. These appear to be broader groupings and may overlap with the numeric divisions. Check against the employment data's coding before joining.
- Keep `industry_code` as text, or leading zeros will be lost. In pandas, use `pd.read_csv("pay_gap_combined_clean.csv", dtype={"industry_code": str})`.
- Filter to one working pattern and one measure (for example `All employees` and `Median`) before joining, or each employment row will be repeated 6 times.
- Do not mix Median and Mean in the same calculation.
- Blank `gap_percent` values are suppressed values, not zeros.
- The NOT CLASSIFIED rows are in a separate file and will not match any employment code.