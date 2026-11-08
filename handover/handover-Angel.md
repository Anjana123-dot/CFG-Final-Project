## Handover 

**Final file:** [Current pay gaps notebook](../notebooks/04_current_gaps.ipynb)

Rerun the analysis 
1. Set up the project and its .venv using README sections 1-2. Install the required packages in requirements.txt
2. Build the database using Kate's instructions and 03_database_and_join_ipynb
3. Check Anjana's endpoint CSV is present as my consistency check reads this file. 
4. Close any other database connections 
4. Open 04_current_gaps.ipynb and select the .venv and run all 

### What I did - output:
- Selected the 2025 median observations using SQL, joining pay data to industry names - 21 sections for each working pattern

- Checked coverage, missing values and duplicate industry/working patterns - coverage counts

- Ranked full time gaps by signed value and separately by distance from zero - latest_gaps.csv 

- Put full time and part time figures side by side and calculated their difference - working_pattern_comparison.csv 

- Explained findings and limitations and retained the source quality labels 

- Compared 2025 full time figures with endpoint results produced by Anjana 

- Counted industries by the direction of the gap for each working pattern 

### Definitions 

Positive gap - men's median hourly pay is higher than women's in that employee group

Negative gap - women's median hourly pay is higher than men's in that employee group

Zero measured gap - the published median gap is zero, different from an unavailable figure 

Working pattern difference - full time gap minus part time gap, measured in percentage points. A higher signed gap does not necessarily mean further from zero.

I use the median measure, the same year and broad sections to keep comparisons consistent with the team's analysis. 

### Output Files 

All output files are saved in Gender_Pay_Gap_Data/processed/
- latest_gaps.csv 
- working_pattern_comparison.csv
- pay_gap_direction_summary_2025.csv

### Main results - 2025 full time median gaps

Highest signed gaps 
1. Mining and quarrying = 26.7%
2. Financial and insurance = 22.3%
3. Professional, scientific and technical activities = 16.4%
4. Construction = 13.4%
5. Manufacturing = 12.5%

Closest to zero 
1. Households as employers = 0.6%
2. Transportation and storage = 1.7%
3. Agriculture, forestry and fishing = 2.2%
4. Arts, entertainment and recreation = 3.0%
5. Accomodation and food service activities = 3.4%

All rankings use the 20 sections with published full time figures. 

Of the 18 industries with both figures available, 4 had a higher full-time signed gap and 4 had a higher part-time signed gap. Water supply had the largest absolute difference: −6.1% for full-time employees and 16.8% for part-time employees, a difference of 22.9 percentage points.

### Checks completed
- Consistency: outer merge which checks that my full time table and Anjana's endpoints contain the same industry codes. All 21 industry codes match, and the figures agree, including missing values. This checks consistency between our outputs, rather than independently checking the original ONS data.
- Calculations to check percentage points have been accurately reported. E.g. manufacturing 12.5 - 4.8 = 7.7 percentage points

### How to use my outputs 

```python
from pathlib import Path
import pandas as pd

# Find the same processed-data folder from either supported location.
folder = Path("Gender_Pay_Gap_Data") / "processed"
if Path.cwd().name == "notebooks":
    folder = Path("..") / folder

# Read my two industry tables with text codes, matching the database.
latest = pd.read_csv(folder / "latest_gaps.csv", dtype={"industry_code": str})
patterns = pd.read_csv(
    folder / "working_pattern_comparison.csv",
    dtype={"industry_code": str}
)
directions = pd.read_csv(folder / "pay_gap_direction_summary_2025.csv")

# Keep only published full-time figures for the ranking chart.
current_chart = latest.dropna(subset=["gap_percent"]).sort_values(
    ["gap_percent", "industry_code"], ascending=[False, True]
)

# Use matched pairs for the grouped working-pattern chart.
paired_chart = patterns.loc[patterns["comparison_available"]].sort_values(
    ["full_time_gap_percent", "industry_code"], ascending=[False, True]
)
```
## Potential charting uses 
1. Current full time gaps (using latest_gaps.csv): horizontal bars showing gap percent, ordered from highest to lowest signed gap, with industry names as labels and a zero reference line. Retain negative values. Plot the 20 available figures and note that section U is unavailable.
2. Full time vs part time comparison (using working_pattern_comparison.csv): grouped horizontal bars showing full time gap percent and part time gap percent, using the 18 rows where comparison_available is True. Able to visualise the differences in signed gaps for each industry in the full time and part time working pattern.

## Limitation of my results 
- This is only a snapshot of the 2025 data and as a result, it is unable to establish whether gaps are closing over time
- This analysis compares employee groups and does not establish unequal pay for identical work or identify causes 
- A zero figure is a zero published estimate and does not prove equality for every employee. Small positive or negative figures also need cautious interpretation.
- Missing figures remain unavailable and must not be treated as zero. Sections B and D lack part time figures. Section U lacks both figures.
