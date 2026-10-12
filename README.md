# CFG final project: UK gender pay gaps

**Our question:** Is the gender pay gap closing equally across UK industries?

**Team:** Kate, Priya, Samira, Momoko, Anjana, Dila and Angel.

I have set up this repository for our shared code, notebooks, charts and final files. Please use our [team tracker](https://docs.google.com/spreadsheets/d/1xGSxr4x75BDDbw83uYm72ZaaEZluWAcEe3N_gSla79Y/edit) for task owners, progress, availability and CFG activity logs.

**Start with sections 1–2 once. Then use sections 3–4 while working.** This is a starting proposal: please suggest or make improvements, and discuss changes that affect someone else's work.

## 1. Get access and open the project

1. Please send me your GitHub username so I can invite you. This repository is private; the link alone does not give access.
2. Accept the invitation using your own GitHub account.
3. Install [Git](https://git-scm.com/downloads), [Python](https://www.python.org/downloads/) and [VS Code](https://code.visualstudio.com/download). Let's agree the same Python minor version; I suggest 3.12.
4. In VS Code, install the **Python** and **Jupyter** extensions published by Microsoft. Restart VS Code after installing Git/Python.
5. Open the Command Palette (**Ctrl+Shift+P** on Windows or **Cmd+Shift+P** on Mac), choose **Git: Clone**, and paste:

```text
https://github.com/Kate-Maksimcuka/CFG-Final-Project.git
```

6. Choose a folder on your laptop, sign into GitHub if prompted using the invited account, then select **Open**. Everyone uses this same repository; clone it once.
7. Open **Terminal > New Terminal** inside the project. Set your commit name and email, replacing these examples with your own GitHub details:

```bash
git config user.name "Your Name"
git config user.email "your-github-email@example.com"
```

## 2. Set up Python and Jupyter

Run these commands in the **VS Code terminal**, from the folder containing requirements.txt.

**Windows — PowerShell:**

```powershell
py -3 -m venv .venv
& ./.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
```

**Mac:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Use the agreed Python version when creating .venv. If you have several versions, use **py -3.12** on Windows or **python3.12** on Mac for the first command, if 3.12 is installed.

In the Command Palette, choose **Python: Select Interpreter** and select this project's **.venv**. In each notebook, use **Select Kernel** to choose the same environment.

With .venv active, check the installation:

```bash
python -c "import numpy, pandas, matplotlib, duckdb, openpyxl; print('Ready')"
```

When opening a new terminal later, run only the activation command again. Please ask in our chat if setup fails. We will record tested package versions before submission.

## 3. Suggested folders and notebook names

Let's start in **Jupyter notebooks (.ipynb)**. Separate Python scripts are optional later. Create folders and notebooks when needed; the examples below have not been created for you.

| Folder | What goes here |
| --- | --- |
| data/raw/ | Original ONS spreadsheets; keep unchanged |
| data/processed/ | Clean CSV tables that others can use |
| notebooks/ | Working notebooks and the final combined notebook |
| figures/ | Charts for the report and presentation |
| reports/ | Report and presentation files |
| sql/ or src/ | Optional saved SQL or reusable Python functions |

| Suggested filename in notebooks/ | Main purpose |
| --- | --- |
| 01_prepare_pay_gap.ipynb | Clean and check the pay-gap data |
| 02_prepare_employment.ipynb | Clean and check the employment data |
| 03_database_and_join.ipynb | Design DuckDB tables, load data and check joins |
| 04_current_gaps.ipynb | Compare current gaps and full-time/part-time patterns |
| 05_industry_trends.ipynb | Explore changes over time and uneven progress |
| 06_employment_relationship.ipynb | Investigate our chosen jobs/pay-gap relationship |
| 07_visualisations.ipynb | Create and save checked Matplotlib charts |
| 99_final_project.ipynb | Later, combine checked work for submission |

These names are suggestions, not role assignments or a fixed running order. Use **lowercase_words_with_underscores** and meaningful names, such as **pay_gap_clean.csv** or **gap_trends_by_industry.png**. Avoid multiple "final_v2_v3" copies; Git keeps revision history.

Please agree input/output filenames and table columns with anyone using your results. If you rename a shared file, update the code that refers to it.

## 4. Share your work

**Start a new task:** first save and commit any unfinished work on its existing branch. With a clean working folder, run:

```bash
git switch main
git pull --ff-only origin main
git switch -c yourname/task-name
```

Replace **yourname/task-name** with a new name, such as **kate/database-design**. For an unfinished task, switch back to its existing branch without **-c**.

1. Work in your task notebook. Put the author, question, inputs and expected outputs in the first Markdown cell. Add short headings explaining the code and results.
2. Before review, **restart the kernel and run all cells in order**, check the output, then save. Save shared tables in data/processed/ and chart images in figures/.
3. In VS Code **Source Control**, check your changes, stage relevant files using **+**, write a clear message, then choose **Commit** and **Publish Branch** (or **Push** for later changes). A commit stays on your laptop until pushed.
4. On GitHub, open **Pull requests > New pull request**, with **base: main** and **compare: your branch**. Briefly explain what changed and how you checked it, then share the link with your buddy.
5. Ask your buddy to review the code and outputs. Agree who will merge the checked work into main. Update the tracker and your named CFG log; the master log fills automatically.

Please agree one editor per notebook at a time. We can work at different times in separate notebooks. If Git reports a conflict, ask your buddy before changing or discarding work.

## 5. Data and files to share

Starting sources: [ONS ASHE pay-gap tables](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/annualsurveyofhoursandearningsashegenderpaygaptables), [ONS JOBS03 jobs by industry and sex](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/employeejobsbyindustryjobs03), or [ONS JOBS02 workforce jobs](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/workforcejobsbyindustryjobs02). Confirm our questions and second source in the tracker.

- Record source links and downloaded editions in your preparation notebook. Use relative paths so files work on everyone's laptop.
- .gitignore excludes local Python environments, caches, Jupyter checkpoints, personal VS Code settings, generated DuckDB files and hidden/temporary computer files. Share the code that rebuilds the database.
- Notebooks, source spreadsheets, clean CSVs, charts and reports can be shared. Check file sizes and notebook outputs before committing; use documented download instructions for large source files. Do not upload passwords or access tokens.
- Before submission, assemble and run our final notebook, finish the report/presentation and confirm instructor access. The guidebook names **CFGer**; let's confirm with our instructor.

## Help when needed

[VS Code cloning and Git](https://code.visualstudio.com/docs/sourcecontrol/repos-remotes) · [Jupyter in VS Code](https://code.visualstudio.com/docs/datascience/jupyter-notebooks) · [Python environments](https://code.visualstudio.com/docs/python/environments)
