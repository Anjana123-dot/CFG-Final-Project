# Trends handover — Anjana, Role 5 (R5)

**Final file:** [Industry trends notebook](../notebooks/05_industry_trends.ipynb)

> **In one line:** between 2019 and 2025, 15 of 20 UK industry sections moved closer to equal pay, but **none improved every year**, and 5 change direction if you start counting from 2021.

| | |
| --- | --- |
| **Notebook** | [`notebooks/05_industry_trends.ipynb`](../notebooks/05_industry_trends.ipynb) |
| **Output files** | 4 CSVs in [`Gender_Pay_Gap_Data/processed/`](../Gender_Pay_Gap_Data/processed/) |
| **Input** | Kate's database `database/industry_design.duckdb` (see [handover-Kate.md](handover-Kate.md)) |
| **Measure** | Full-time, median hourly gender pay gap · 21 broad sections (A–U) · 2019–2025 |
| **Pull requests** | T01 #5 · T02 #6 · T03 #7 (all merged into `main`) |
| **Extra package** | `scipy` (added to `requirements.txt`) |

## Contents

1. [Quick start (5 minutes)](#1-quick-start-5-minutes)
2. [What I did](#2-what-i-did)
3. [Key definitions](#3-key-definitions)
4. [Output files and columns](#4-output-files-and-columns)
5. [Main results](#5-main-results)
6. [How to use my outputs in your role](#6-how-to-use-my-outputs-in-your-role)
7. [Things to know before you use the results](#7-things-to-know-before-you-use-the-results)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Quick start (5 minutes)

**Only need the results?** You don't have to run anything. Open the CSVs in section 4, or load them with the code in section 6.

**Want to rerun my notebook?** Follow these steps once, in order.

| Step | Do this | You should see |
| --- | --- | --- |
| 1 | Set up the project once: [README setup instructions](../README.md#how-to-run-the-analysis) | A `.venv` folder in the project |
| 2 | Build the database once: run `notebooks/03_database_and_join.ipynb` ([Kate's section A](handover-Kate.md#a-create-the-database-and-query-it-in-my-notebook)) | `database/industry_design.duckdb` |
| 3 | In the VS Code terminal, with `(.venv)` showing, run each line on its own:<br>`git switch main`<br>`git pull --ff-only origin main`<br>`python -m pip install -r requirements.txt` | `Successfully installed scipy…` (or "already satisfied") |
| 4 | Open `notebooks/05_industry_trends.ipynb`, select the **.venv** kernel, click **Restart** then **Run All** | Green ticks on every cell |
| 5 | Check these lines appear in the outputs | `All hand checks agree with the code` (Step 3)<br>`Manufacturing hand check agrees with the code` (Steps 12 and 18)<br>`Saved …` (Steps 6, 15 and 21) |

**After running:** if you changed nothing, undo the notebook's output changes so they are not committed by mistake:

```powershell
git restore notebooks/05_industry_trends.ipynb
```

The notebook opens the database **read-only**, so it cannot damage the tables.

---

## 2. What I did

| Task | Question it answers | What was built | Notebook steps |
| --- | --- | --- | --- |
| **T01** Prototype change calculations | How do we measure progress towards equal pay? | `signed_change`, `progress_to_zero` and `describe` functions, tested on 5 hand-worked cases | 1–6 |
| **T02** Trends and endpoint changes | Which industries moved closer, and was progress steady? | Annual trends table, 2019→2025 changes and ranks, year-by-year setbacks, a pattern label per industry, quick line chart and heatmap | 7–15 |
| **T03** Repeat with alternative baseline | Does the answer depend on the start year? | Same comparison from 2021; direction changes, rank agreement, top-5 overlap, sensitivity chart | 16–21 |

Each stage was built on its own Git branch, tested against answers worked out by hand (`assert`), and merged through a pull request. The code is commented line by line.

---

## 3. Key definitions

All changes are in **percentage points (pp)**.

| Term | Formula | How to read it |
| --- | --- | --- |
| **Signed change** | end gap − start gap | Negative = the gap figure fell |
| **Progress towards zero** | \|start gap\| − \|end gap\| | **Positive = closer to equal pay**; negative = further away |
| **Setback** | a year-to-year move with negative progress | The gap moved further from zero that year |
| **Pattern** | from progress + setbacks | *Steady improvement* · *Improved overall, with setbacks* · *Worse overall* · *Missing endpoint* |

**Why progress, not signed change?** A falling number is not always progress. Example: 2% → −5% falls by 7 pp, but moves 3 pp **further** from equality. Always rank industries by `progress_to_zero_pp`.

---

## 4. Output files and columns

Folder: `Gender_Pay_Gap_Data/processed/`. Every file has one row per broad section (21 rows) and the columns `industry_code` and `industry_name`.

### `t02_annual_trends_2019_2025.csv` — the gap every year

| Column | Meaning |
| --- | --- |
| `2019` … `2025` | Full-time median gap (%) in that year; empty = not published |
| `years_available` | How many of the 7 years have a figure |

### `t02_endpoint_changes_2019_2025.csv` — change 2019 → 2025

| Column | Meaning |
| --- | --- |
| `start_gap`, `end_gap` | Gap (%) in 2019 and 2025 |
| `signed_change_pp` | end − start |
| `progress_to_zero_pp` | Closer (+) or further (−) from equal pay |
| `movement` | Text label, e.g. *Closer to zero*, *Further from zero (crossed zero)* |
| `progress_rank` | 1 = most progress; ties share a rank |
| `moves_known` | Number of year pairs with both figures (max 6) |
| `years_closer`, `setbacks` | Year pairs that moved closer / further |
| `largest_setback_pp` | Biggest single-year move away from zero |
| `setback_years` | Which year pairs went backwards, e.g. `2021-2022, 2024-2025` |
| `pattern` | Overall label (see section 3) |

### `t03_baseline_sensitivity_2019_vs_2021.csv` — does the start year matter?

| Column | Meaning |
| --- | --- |
| `gap_2019`, `gap_2021`, `gap_2025` | Gap (%) in each year |
| `progress_2019_pp`, `progress_2021_pp` | Progress towards zero from each start year |
| `rank_2019`, `rank_2021` | Progress rank from each start year |
| `direction_2019`, `direction_2021` | *Closer* / *Further* / *No change* / *Missing* |
| `direction_changed` | `True` if the direction differs between start years |
| `rank_change` | rank_2021 − rank_2019 (positive = ranked lower from 2021) |

### `t01_change_prototype_2019_2025.csv`

The T01 test run. **Use the T02 endpoint file instead**; it has the same numbers plus ranks and setbacks.

---

## 5. Main results

**T02: 2019 → 2025**

- **15 of 20** sections moved closer to equal pay, **5** moved further away, **1** (U) has no 2025 figure.
- Most progress: Agriculture (10.4% → 2.2%, **8.2 pp**), Electricity & gas (**7.4 pp**), Arts & recreation (**7.1 pp**).
- Further away: Mining (−17.5% → 26.7%, crossed zero), Construction (8.6% → 13.4%), Water supply, Transport, Administrative services.
- **No section improved every year.** All 15 improvers had at least one setback; Education and Wholesale & retail had only one each.

**T03: starting from 2021 instead**

- The overall result holds: **12 of 20** closer.
- **5 sections change direction:** Manufacturing, Wholesale & retail, Accommodation & food (closer → further); Water supply (further → closer); Households (closer → no change).
- Robust: Agriculture and Arts stay in the top 3; Construction, Transport and Administrative services are worse both times.
- Rank agreement (Spearman) = **0.67**. Finance & insurance drops from 4th to 12th.

**What to say in the report:** "most industries moved closer to equal pay" can be stated with confidence; individual industry rankings should be described cautiously, always with the years.

---

## 6. How to use my outputs in your role

**Load the files (any notebook in `notebooks/`):**

```python
# Load the R5 trend results.
import pandas as pd
from pathlib import Path

folder = Path('Gender_Pay_Gap_Data/processed')
if Path.cwd().name == 'notebooks':          # works from notebooks/ or the project root
    folder = Path('..') / folder

trends = pd.read_csv(folder / 't02_annual_trends_2019_2025.csv', dtype={'industry_code': str})         # gap by year
changes = pd.read_csv(folder / 't02_endpoint_changes_2019_2025.csv', dtype={'industry_code': str})     # 2019→2025 change
baseline = pd.read_csv(folder / 't03_baseline_sensitivity_2019_vs_2021.csv', dtype={'industry_code': str})  # 2019 vs 2021 start
```

`dtype={'industry_code': str}` keeps codes as text, matching the database.

| Who | Use | Suggested starting point |
| --- | --- | --- |
| **R6 Reliability (R03)** | Check which claims depend on dates | `baseline[baseline['direction_changed']]` lists the 5 sections whose direction flips |
| **R7 Charts (V02)** | Line chart of trends | `trends` (columns `2019`–`2025`); pick a few sections such as A, C, F, K |
| **R7 Charts (V02)** | Industry × year heatmap | `trends`, with sections as rows and years as columns; keep missing years visible |
| **R7 Charts (V02)** | Progress bar chart | `changes.sort_values('progress_rank')`, bars of `progress_to_zero_pp` with a zero line |
| **Report / presentation** | Headline numbers | Section 5 above, or `changes['pattern'].value_counts()` |

---

## 7. Things to know before you use the results

- **Missing stays missing.** Empty cells mean ONS did not publish a figure; they are never 0. A 0 gap is a real result.
- **Section U** has only 2 of 7 years and is excluded from comparisons. **Mining (B)** is missing 2022 and 2024.
- **Broad sections only.** Don't mix them with sub-industries (divisions) from the database.
- **Pandemic years:** 2020 and 2021 were affected by furlough and disrupted data collection.
- **Survey estimates:** changes of 1–2 pp, and results for small sections (Mining, Households), may be within sampling error. No formal significance tests were run; the Spearman value is descriptive.
- **The charts in my notebook are quick checks.** The final styled charts are R7's.

---

## 8. Troubleshooting

| Problem | Cause | Fix |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'scipy'` in Step 19 | SciPy not installed yet | `python -m pip install -r requirements.txt`, then **Restart** the kernel |
| Database file not found (Step 4 or 7) | Database not built on your laptop | Run `03_database_and_join.ipynb` once (Quick start, step 2) |
| `NameError` in a cell | An earlier cell was skipped | **Restart**, then **Run All** |
| Git won't switch branch: "local changes would be overwritten" | You re-ran the notebook, which changes its saved outputs | `git restore notebooks/05_industry_trends.ipynb` |
| `Unlink of file … failed. Should I try again? (y/n)` | A CSV is open in Excel | Close Excel, then type `y` |
| CSV changed after opening in Excel | Excel re-saves the file format | Close without saving; if already saved, `git restore <file>` |

Questions about the R5 work: ask Anjana in the team chat.
