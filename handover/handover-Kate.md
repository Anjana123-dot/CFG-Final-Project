**Final file:** [Database and SQL notebook](../notebooks/03_database_and_join.ipynb)

**For running and connection instructions, [go to How to run the work](#how-to-run-the-work).**
**The first part explains what I completed and what the database contains.**

# Database handover — Kate, Role 3

## What I did

I created three linked tables: Industry, PayGapObservation and
EmploymentObservation. I loaded the team's cleaned CSVs, added primary and
foreign keys, and included example SQL queries in section 11 of my notebook.
The queries show results directly; each analyst can choose their own filters.

## Data loaded from the team

- [data_validation/pay_gap_combined_clean.csv](../data_validation/pay_gap_combined_clean.csv): pay data for 2019-2025.
- [Gender_Pay_Gap_Data/processed/jobs03_female_long.csv](../Gender_Pay_Gap_Data/processed/jobs03_female_long.csv): four quarters of 2025.
- [Gender_Pay_Gap_Data/processed/jobs03_male_2025.csv](../Gender_Pay_Gap_Data/processed/jobs03_male_2025.csv): the same four quarters.

I used these cleaned files without changing them or repeating their cleaning.
The other existing processed files are not inputs to this database load.

## What is in each table

- Industry: 114 codes, names, levels and broad section codes. The code is unique.
- PayGapObservation: 4,578 rows. Each row is identified by industry code, year,
  working pattern and measure (Mean or Median).
- EmploymentObservation: 328 rows. Each row is identified by industry code,
  year and quarter, with female and male job counts in separate columns.

## Table diagram

![Database tables and relationships](../sql/database_diagram.svg)

**PK** means primary key and **FK** means foreign key. Several fields marked PK in the
same table form one combined primary key. The lines connect `Industry.industry_code`
to the `industry_code` foreign key in each observation table. Each observation belongs
to one industry; an industry can have many pay and employment records.

## Important details

- Codes are text: 01 keeps its leading zero. Section labels such as 0C become C.
- Industry levels are section, division and division_group. Compare matching
  levels; do not count broad sections and their divisions together.
- Employment counts are thousands of jobs, not individual people.
- Quarters 1-4 mean March, June, September and December.
- Missing figures stay NULL. Zero and negative pay gaps remain valid figures.
- Combined employment groups such as 11-12 stay together. Services and Total
  Industries are excluded because they overlap the individual industries.

## Using the SQL examples

- The latest-year and trend queries select broad sections and Median gaps,
  keeping all three working patterns. Choose one working pattern for a ranking
  or trend comparison. Change the WHERE conditions if another selection is agreed.
- The relationship example uses 2025 All employees Median gaps. It adds job
  counts within each broad section and quarter, then joins to published section
  pay gaps. Section U remains visible with no employment match.
- The same annual pay figure appears beside four employment quarters. Choose
  an employment period before analysis; these are not four independent pay figures.
- Teammates can query the original three tables directly. Agree any CSV exports
  with the person who needs them, including columns, filters and row definitions.

## How to run the work

### A. Create the database and query it in my notebook

If you have not set up the project yet, follow [README setup instructions](../README.md#how-to-run-the-analysis) for
repository access, cloning, Python setup and choosing the .venv kernel.

Open notebooks/03_database_and_join.ipynb and run the code cells in order from
the top. This installs the database packages, creates the tables and loads the
data into database/industry_design.duckdb on your own computer. You do not need
to run sql/schema.sql separately; it is a reference copy of the definitions.

If you want to run more queries in my notebook, **leave the final closing cell unrun**. 
That cell contains `%sql --close cfg`. You can add new %%sql cells after
the examples while the connection is still open.

If you use Run All, the final cell closes the connection. In that case, rerun
only the connection cell in section 1 before adding more queries. You do not
need to rebuild the tables or load the CSVs again just to run another query.

Close the connection when you finish. If you want to work in your own notebook,
close my notebook's connection first and follow section B below.

#### Rerunning the notebook

Existing primary keys are skipped to prevent duplicate inserts. The inserts do
not update an old value when an input CSV changes. Arrange a deliberate reload
if the cleaned inputs are revised.

### B. Connect from your own Jupyter notebook

#### 1. Keep one local project folder

Use the repository you cloned by following [README setup instructions](../README.md#how-to-run-the-analysis). Clone it only
once; if it is already on your computer, use that copy. Open the whole project
folder in VS Code. General Python and Jupyter setup is in [README setup instructions](../README.md#how-to-run-the-analysis).

Keep the existing folders and put your analysis notebook directly in notebooks/:

```text
CFG-Final-Project/
|-- README.md
|-- requirements.txt
|-- handover.md
|-- notebooks/
|   |-- 03_database_and_join.ipynb
|   `-- your_analysis.ipynb            <- your notebook; choose its filename
|-- data_validation/
|   `-- pay_gap_combined_clean.csv
|-- Gender_Pay_Gap_Data/
|   `-- processed/
|       |-- jobs03_female_long.csv
|       `-- jobs03_male_2025.csv
|-- sql/
|   |-- schema.sql
|   `-- database_diagram.svg
`-- database/
    `-- industry_design.duckdb        <- created by my notebook in section A
```

These files belong to the same project but are not all in the same subfolder.
Keep the repository's other files too. The notebook and three CSVs are needed
to build the database; after that, SQL queries read the .duckdb file. Keep the
CSVs so the database can be rebuilt later.

The database file is generated locally, so it is not included in Git. Each
teammate must complete section A once before connecting from another notebook.
There is no database server, login or password, and you do not need my .venv
folder or my computer's file paths.

#### 2. Open a connection in your notebook

Select the project's .venv kernel. Copy the following into the first code cell
of your analysis notebook and run it:

```python
# Enable SQL cells and import the connection tools.
%load_ext sql
from pathlib import Path
import duckdb

# Use the same database from notebooks/ or the project root.
database_file = Path('database/industry_design.duckdb')
if Path.cwd().name == 'notebooks':
    database_file = Path('..') / database_file

# Open the existing database for queries without changing its stored tables.
connection = duckdb.connect(str(database_file), read_only=True)
%sql connection --alias cfg
```

This opens the existing database for reading. read_only=True protects the
stored tables and prevents a wrong path from creating an empty database.
cfg is the connection name used by SQL cells in this notebook.
The path works when Jupyter runs from notebooks/ or the project root. A notebook
saved somewhere else needs a different path.

#### 3. Write SQL in new cells

Start each SQL cell with %%sql. For example:

```sql
%%sql
SELECT * FROM Industry LIMIT 10;
```

You can query all three tables without importing CSVs or recreating the tables.
Copy and adapt the SQL examples from section 11 of my notebook if useful.

#### 4. Close the connection when finished

Put this in the last code cell of your analysis notebook:

```python
%sql --close cfg
```

After closing it or restarting the kernel, run the connection cell again before
any SQL queries.

#### If something goes wrong

- "No active connection": rerun the connection cell in the current notebook.
- Database file missing: check the folder layout and build it using section A.
- File-lock or connection-configuration error: close connections in other
  notebooks. Analysis connections should use read_only=True. Close them before
  rebuilding the database.
