# Is the gender pay gap closing equally across UK industries?

** CFG Degree Data Science group project** (team of seven,see *Who did what* below)

** My role (Anjana Ganguli):

** Trend analysis of the gender pay gap over time

## Why we chose this project

A UK-wide figure can hide differences between industries. We wanted to see where the gender pay gap was largest, which industries moved closer to equal pay between 2019 and 2025, and whether that progress was steady. We also looked at whether industries with a higher share of jobs held by women had smaller pay gaps in 2025.

We used two Office for National Statistics datasets. The Annual Survey of Hours and Earnings (ASHE) gave us comparable yearly pay gap estimates. The JOBS03 employee jobs data let us calculate women's share of jobs by industry for the 2025 comparison. The analysis describes patterns across industries. It cannot establish what caused those patterns.

## Who did what

- **Samira Hussein** cleaned and checked the yearly ONS pay gap data and prepared an initial comparison with the jobs data.
- **Dila Cakmak** combined and validated the yearly pay gap files, standardised industry codes and flags, and kept records without an industry code in a separate file. [Data validation handover](data_validation/handover.md)
- **Kate Maksimcuka** designed and populated the DuckDB database, checked the loaded tables and wrote SQL queries to retrieve and link the data. DuckDB allowed the team to work with the same tables locally without setting up a database server. [Database handover](handover/handover-Kate.md)
- **Ángel Dim** compared the 2025 pay gaps across industries and working patterns and checked that the full-time results agreed with the trends analysis. [Current gaps handover](handover/handover-Angel.md)
- **Anjana Ganguli** analysed changes from 2019 to 2025, checked whether progress was steady and repeated the comparison using 2021 as the starting year. [Trends handover](handover/handover-Anjana.md)
- **Momoko Coombes** compared the March 2025 share of jobs held by women with the 2025 pay gap and checked how sensitive the results were to unusual industries and the choice of pay measure. [Relationship notebook](notebooks/06_employment_relationship.ipynb)
- **Priya Gordon** developed the project charts using the team's analysis outputs. [Visualisation notebook](notebooks/07_Visualisations.ipynb)

We split the work into data preparation, database and analysis, and visualisation. The team used a shared spreadsheet to record owners, tasks and progress. The Master Activity Log shows how the work was organised and handed over between stages. [Team tracker and Master Activity Log](https://docs.google.com/spreadsheets/d/1xGSxr4x75BDDbw83uYm72ZaaEZluWAcEe3N_gSla79Y/edit?gid=1761000020#gid=1761000020)

## Where to find the files

- [notebooks/](notebooks/) contains the original notebooks for the database, current gaps, trends, employment relationship and visualisations. It also contains the combined notebook for marking.
- [handover/](handover/) contains the database, current gaps and trends handover notes.
- [scripts/](scripts/) contains scripts for inspecting, cleaning and checking the source data.
- [data_validation/](data_validation/) contains the validated ASHE file, the records without an industry code and the validation handover.
- [Gender_Pay_Gap_Data/processed/](Gender_Pay_Gap_Data/processed/) contains the prepared JOBS03 files, chart lookup data and analysis outputs.
- [sql/](sql/) contains the database schema and the diagram showing how the tables relate. Running the database notebook creates the DuckDB file in the local `database/` folder.
- [requirements.txt](requirements.txt) lists the Python packages used by the notebooks.
- The report PDF is pending.

## How to run the analysis

Download or clone the repository, then open the project folder in VS Code or Jupyter. The prepared CSVs are included, so the cleaning scripts do not need to be run again.

1. From the project folder, create a virtual environment with `python -m venv .venv`.
2. Activate it with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell.
3. Install the packages with `python -m pip install -r requirements.txt`.
4. In Jupyter, select the `.venv` Python kernel and run the cells from top to bottom.

Start with the [combined notebook](notebooks/combined_analysis.ipynb) to run the analysis in one place. It starts from the prepared CSVs. The data preparation scripts and validation handover document how those inputs were produced. It uses the original analysis and plotting code. It skips the separate DuckDB and JupySQL install cell because both packages are in `requirements.txt`. The original notebooks are included for reviewing each contribution.

If you wish to run the original notebooks separately, use the order below. Run trends before current gaps because the current gaps notebook uses the trends output for a consistency check. Shut down each notebook's kernel after it finishes so the next notebook can open the database file.

1. [Build and check the DuckDB database](notebooks/03_database_and_join.ipynb)
2. [Analyse trends from 2019 to 2025](notebooks/05_industry_trends.ipynb)
3. [Compare current pay gaps](notebooks/04_current_gaps.ipynb)
4. [Compare women's share of jobs and the pay gap](notebooks/06_employment_relationship.ipynb)
5. [Create the project charts](notebooks/07_Visualisations.ipynb)

## For the instructor

For marking, open the combined analysis notebook and run it from top to bottom. It brings the database, analysis and charts together in one place. [Combined analysis notebook](notebooks/combined_analysis.ipynb)
