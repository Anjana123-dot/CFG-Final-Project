# CFG final project: UK gender pay gaps

**Research question:** Is the gender pay gap closing equally across UK industries?

**Team:** Kate, Priya, Samira, Momoko, Anjana, Dila and Angel.

I have set up this private repository so we can keep our code, notebooks, SQL, figures and final project files together. Please use the [shared tracker](https://docs.google.com/spreadsheets/d/1xGSxr4x75BDDbw83uYm72ZaaEZluWAcEe3N_gSla79Y/edit) for tasks and CFG activity logs. Record activities there once.

## Start here

1. Please send me your GitHub username so I can invite you to this repository.
2. Accept your invitation, then install Git, Python and VS Code using the steps below.
3. Clone this repository once and set up your own Python environment.
4. Work on a branch for your task, push your changes, and ask your buddy to review a pull request.

We can work at different times. Please keep your own local copy on your laptop and use GitHub to share your changes; we do not need VS Code Live Share.

## 1. Get access to the repository

The repository is **private**. Sending the URL alone does not grant access.

1. Please send me your GitHub username. Use your own GitHub account.
2. I will add you through **Settings > Collaborators > Add people** after checking your username.
3. Accept the invitation while signed into that account. Check your GitHub notifications or the invitation email.
4. Open the repository link again and check that you can see README.md.
5. Before submission, let's confirm the instructor account and give it access. The guidebook names **CFGer**.

Please send only your username; do not share passwords or access tokens.

Repository: https://github.com/Kate-Maksimcuka/CFG-Final-Project

## 2. Install your tools once

| Tool | Purpose | Official download |
| --- | --- | --- |
| Git | Tracks changes and connects your laptop to GitHub | https://git-scm.com/downloads |
| Python | Runs the project code | https://www.python.org/downloads/ |
| Visual Studio Code | Editor for Python, SQL and notebooks | https://code.visualstudio.com/download |

Let's agree one Python minor version before we start the analysis. I suggest Python 3.12 as a starting point. If you already have a compatible installation, you can use it. On Windows, select the installer option to add Python to PATH if offered. Restart VS Code after installing Git or Python.

In VS Code, open **Extensions** from the left sidebar and install:

- **Python**, published by Microsoft.
- **Jupyter**, published by Microsoft.
- Optional: **GitHub Pull Requests**, published by GitHub. You can review pull requests in the browser without this extension.

Open **Terminal > New Terminal** and check:


a) Windows:

```powershell
git --version
py --version
```

b) macOS / Linux:

```bash
git --version
python3 --version
```

A version number is the expected result. If a command is not found, install that tool and restart VS Code. These terminal commands are not Python code: do not paste them into a notebook cell.

## 3. Clone the repository once

**Clone** means download a connected working copy, rather than a ZIP file.

1. Open VS Code.
2. Open the Command Palette: **Ctrl+Shift+P** on Windows/Linux or **Cmd+Shift+P** on macOS.
3. Select **Git: Clone**.
4. Paste this URL:

```text
https://github.com/Kate-Maksimcuka/CFG-Final-Project.git
```

5. Choose a folder on your own laptop, such as Documents/CFG. Avoid a cloud-synchronised folder where possible.
6. If prompted, sign into GitHub in the browser with the account that accepted the invitation, and complete the sign-in flow.
7. Select **Open** when cloning finishes. Trust the folder only after confirming it is this team repository.
8. In Explorer, check that README.md, requirements.txt and .gitignore are visible.

Alternative terminal route, if Git authentication is already configured:

```bash
git clone https://github.com/Kate-Maksimcuka/CFG-Final-Project.git
cd CFG-Final-Project
```

Then use **File > Open Folder** to open CFG-Final-Project in VS Code. The optional command `code .` also opens it if the VS Code command-line launcher is installed.

**Please clone this same repository for our team work.** Do not create a separate repository or fork. Clone once, then use Pull to get later updates.

## 4. Set your Git identity once

In the VS Code terminal, inside CFG-Final-Project, replace the example name and email with your own details:

```bash
git config user.name "Your Name"
git config user.email "your-github-email@example.com"
git config --get user.name
git config --get user.email
```

Use an email associated with your GitHub account, or copy your GitHub-provided no-reply address from **GitHub Settings > Emails**. These commands configure this repository only. They label commits; they do not grant access or sign you in.

## 5. Create your Python environment

A virtual environment is this project's own package folder. Please create your own **.venv** on your laptop using the commands below. Git ignores this folder; do not upload it.

Run commands from the repository root: the folder containing requirements.txt.

### Windows, using the VS Code PowerShell terminal

```powershell
py -3 -m venv .venv
& ./.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If several Python versions are installed, use the agreed version when creating .venv. On Windows, for example, `py -3.12 -m venv .venv`; on macOS/Linux, `python3.12 -m venv .venv`, if that version is installed.

The terminal usually shows **(.venv)** after activation. When you open a new terminal later, activate it again; do not recreate it every session.

If PowerShell blocks activation, you can use the environment directly without changing execution policies:

```powershell
& ./.venv/Scripts/python.exe -m pip install -r requirements.txt
```

For later Python commands in that terminal, replace `python` with `& ./.venv/Scripts/python.exe` until activation is working.

### Select the environment in VS Code

1. Open the Command Palette and select **Python: Select Interpreter**.
2. Choose the Python inside this project's **.venv**. If absent, choose **Enter interpreter path** and browse to it.
3. For each .ipynb notebook, choose **Select Kernel** at the top right, then select the same .venv Python environment.
4. If a notebook offers to install ipykernel, confirm the target is .venv. It is also included in requirements.txt.

### Check that setup worked

With .venv active, run:

```bash
python -c "import numpy, pandas, matplotlib, duckdb, openpyxl; print('Project environment ready')"
```

Expected output: **Project environment ready**. This checks installation only; it does not run the project analysis.

I have added the starting packages without fixed version numbers. Once we have checked that our shared setup works, let's record the agreed Python version and freeze the tested package versions before final submission. Please add extra packages only if we need them for the project.

## 6. Suggested folders and filenames

I suggest we start mainly in **Jupyter notebooks (.ipynb)**, where we can keep Python code, explanations, tables and charts together. You can do data cleaning, DuckDB work, analysis and visualisation in notebooks. There is no need to move everything into separate Python scripts at the start.

**This is a starting proposal, and everyone is welcome to improve it.** Please discuss changes that affect someone else's file or the tables they use. Keep owners and agreed output links in our tracker.

### Where to save things

Create these folders as you add your first files. The tree below is a proposed layout, not a list of files already created. Git tracks files, not empty folders.

```text
CFG-Final-Project/
  README.md
  requirements.txt
  .gitignore
  data/
    raw/          Original ONS spreadsheets; keep unchanged
    processed/    Clean CSV tables for others to use
  notebooks/      Working Jupyter notebooks and final submission notebook
  figures/        Charts saved for the report and slides
  reports/        Report and presentation files
  sql/            Optional: saved database creation and query files
  src/            Optional: reusable Python functions, if needed later
```

### Suggested working notebooks

Please choose the notebook that matches your agreed task. The numbers help us find topics; they do not assign roles or mean every notebook must wait for the previous one. The two data-preparation tasks can start together, and later work can begin with an agreed sample table.

| Suggested filename in notebooks/ | What to put in it | Useful output for the next person |
| --- | --- | --- |
| 01_prepare_pay_gap.ipynb | Read ONS pay-gap spreadsheets; tidy headers, industry labels, years and missing-value flags; show checks before and after cleaning. | data/processed/pay_gap_clean.csv |
| 02_prepare_employment.ipynb | Read the agreed jobs source; tidy industries and dates; calculate annual figures using our agreed timing rule. | data/processed/employment_clean.csv |
| 03_database_and_join.ipynb | Design the DuckDB tables, explain keys and normalisation, load clean data and check joins. SQL can run inside the notebook. | Rebuildable database code and data/processed/industry_analysis.csv at an agreed level of detail |
| 04_current_gaps.ipynb | Compare industries in the latest comparable year and explore full-time versus part-time gaps. | Checked comparison tables and explanations |
| 05_industry_trends.ipynb | Compare changes over time, improvements and reversals; check whether progress differs across industries. | Checked trend tables and explanations |
| 06_employment_relationship.ipynb | Explore the selected relationship question, such as women's share of jobs versus the pay gap; explain limitations. | Checked relationship results and explanations |
| 07_visualisations.ipynb | Create the agreed Matplotlib charts from checked tables and label them clearly. Analysts can also create charts in their own notebooks. | Saved charts in figures/ |
| 99_final_project.ipynb | Later, combine checked work into one clear notebook for submission, following the CFG brief. | Final notebook that runs in order |

These are examples, not required filenames or a requirement to create all eight now. If we change a filename or output table, update its references so other people's code still works. Working notebooks help us develop separately; they do not replace the final combined submission.

### Simple naming rules

- Use lowercase words separated by underscores: **05_industry_trends.ipynb**, rather than spaces or "final final v3".
- Name shared notebooks by task. Record the author and reviewer in the first Markdown cell and the tracker; names are not needed in every shared filename.
- For a separate experiment that you want reviewed, use a distinct name such as **05_industry_trends_kate_exploration.ipynb**. Only add it to Git if it helps the project.
- Keep original downloaded source filenames where practical. If you rename one, record its original name, source link and edition in the preparation notebook. Keep different editions distinguishable.
- Give clean tables clear names, such as **pay_gap_clean.csv**. Agree columns, units and what one row represents before other notebooks rely on them.
- Name charts by what they show, such as **latest_gap_by_industry.png** or **gap_trends_by_industry.png**.
- Use **final_report.docx** and **final_presentation.pptx**, or equivalent agreed formats. Use Git history for revisions rather than making many numbered copies.

### Start and share a notebook

1. Create your task branch using section 7. In VS Code Explorer, create the notebooks folder if needed, then create your .ipynb file. Alternatively, use **Create: New Jupyter Notebook** in the Command Palette and save it there.
2. Choose the project's **.venv** using **Select Kernel**.
3. Add a first Markdown cell with the task/question, author/reviewer, input filenames or source links, and expected outputs.
4. Use short Markdown headings: **Load data**, **Check data**, **Clean or analyse**, **Results**, and **Limitations / next steps**, as appropriate. Put code beneath the relevant headings.
5. Before requesting review, restart the kernel and run all cells from top to bottom. Check that the notebook works without relying on variables from an earlier session, then save it.
6. Keep useful tables and charts visible, but remove huge debug printouts or accidental private information. Save handover tables in data/processed and chart images in figures so others can reuse them.
7. Commit and push the .ipynb file and relevant outputs. Please agree one editor per notebook at a time; a buddy can review it without editing the same file simultaneously.

Use relative paths so code works on everyone's laptop. Check the notebook's working folder with **Path.cwd()** from Python's pathlib module: from notebooks/, the data folder is **../data/**; from the repository root, it is **data/**. Avoid hard-coded paths containing your Windows or Mac username.

### What .gitignore does

I have tailored .gitignore for our notebook work. It keeps local environments, Jupyter checkpoints, Python caches, personal editor settings, temporary files, credentials and generated .duckdb database files out of new commits. Please share the notebook/SQL that rebuilds the database from the agreed data.

**Our .ipynb notebooks, shared CSV files, chart images and reports are not ignored.** The optional data/local/ and notebooks/scratch/ folders are ignored for local experiments only; do not put work that others need there. We do not need to create these folders unless useful.

You can edit .gitignore if our needs change. It does not remove files already tracked by Git, and it does not remove outputs inside a saved notebook. Check Source Control before committing. For large source files, agree documented download instructions with the team and instructor rather than uploading them automatically.

Please use these sources as our starting point:

- [ONS ASHE gender pay-gap tables](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/annualsurveyofhoursandearningsashegenderpaygaptables).
- [ONS JOBS03 employee jobs by industry and sex](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/employeejobsbyindustryjobs03), for women's share of jobs.
- [ONS JOBS02 workforce jobs by industry](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/workforcejobsbyindustryjobs02), alternative for the job-growth question using employee-job figures.

Let's confirm our selected questions and second source in the tracker before we build the analysis. Treat these sources as starting proposals.

## 7. Everyday workflow: one branch per task

A **branch** is your working version. **main** is the team's shared checked version. A **commit** saves a named checkpoint locally; **push** uploads it; a **pull request** asks to combine your branch into main.

### A. Start a new task

First run `git status`. If you have unfinished changes, save/commit them on their existing branch before switching. Do not discard changes just to make a command work.

When the working tree is clean:

```bash
git switch main
git pull --ff-only origin main
git switch -c kate/database-design
```

Replace `kate/database-design` with your own lowercase name and task, for example `priya/pay-data-sample` or `anjana/industry-chart`. Choose the task name that matches your agreed role; these are examples only. Use a fresh branch name for each new task.

### B. Work, check and commit

1. Edit your assigned files in VS Code.
2. Save them and run the affected script or notebook cells. Check the actual output.
3. Open **Source Control** in the left sidebar and inspect the changed files.
4. Stage only the files belonging to this task using the **+** beside them.
5. Write a clear message, such as **Clean industry labels and check missing values**, then choose **Commit**.
6. Choose **Publish Branch** the first time, or **Push** for later commits on this branch. Complete GitHub sign-in if requested.

Terminal equivalent: use the real filenames you changed, not these example filenames unless they exist.

```bash
git status
git add notebooks/01_prepare_pay_gap.ipynb
git commit -m "Clean industry labels and check missing values"
git push -u origin kate/database-design
```

Use your actual branch name in the last command. On later pushes from the same branch, `git push` is enough. A commit alone is not shared: it must also be pushed.

### C. Ask for review and merge

1. Open this repository on GitHub.
2. Choose **Compare & pull request**, or **Pull requests > New pull request**.
3. Set **base: main** and **compare: your task branch**.
4. Describe what changed, how you checked it, and any limitation or help needed. Add the tracker task ID if useful.
5. Choose **Create pull request** and send the link to your buddy in the existing team chat.
6. If you are the reviewer, check the changed code and outputs. If you are the author, make any agreed fixes on the same branch, then commit and push again; the pull request updates automatically.
7. Agree who will merge the pull request once it has been reviewed and any conflicts are resolved. Please ask for review before merging your own work.
8. Update the task status and output link in the tracker, then record your contribution in your CFG log.

Please follow this review process as our working agreement. Branch protection is not currently set up to enforce it automatically.

### D. Continue an unfinished task next time

```bash
git switch kate/database-design
git pull --ff-only
```

Use your own existing branch. This pulls updates from that branch's remote; it does not bring new main changes into it. To include new main changes, first commit your work, then:

```bash
git fetch origin
git merge origin/main
```

If conflicts appear, ask your buddy to help resolve them and test before pushing. Do not use force-push or destructive reset commands to bypass a conflict.

After a task is merged, start the next task from an updated main using section A. Avoid continuing new work on a branch that was already merged.

## 8. Reduce coordination and notebook conflicts

- Choose tasks and owners in the shared tracker; no extra Jira board is needed.
- Agree a small sample table and expected columns early so others can start without waiting for every file to be cleaned.
- Prefer small pull requests covering one useful output.
- Avoid two people editing the same notebook at the same time. Notebook conflicts are harder to review than ordinary Python files.
- Start in notebooks. If we later repeat the same code in several places, consider moving that part into a reusable .py file together.
- Keep shared helper or configuration edits small and tell the owner before changing them.
- Commit only relevant notebook outputs; do not accidentally include private data or huge outputs.

## 9. Common problems

| What you see | What to check |
| --- | --- |
| Repository not found / 404 | The repository is private. Accept the invitation and use the same GitHub account in VS Code. |
| Authentication failed | Use the GitHub browser sign-in flow. Your normal GitHub password is not a Git HTTPS password. If command-line authentication is not configured, use VS Code's Git clone/sign-in route or Git Credential Manager. |
| Git not found | Install Git and restart VS Code. |
| ModuleNotFoundError | Install requirements in .venv and select that environment as both interpreter and notebook kernel. |
| requirements.txt not found | Open the repository root, not another folder or just a single notebook. |
| code command not found | Use VS Code File > Open Folder; the code command is optional. |
| Branch already exists | To resume it, use git switch with its name, without -c. For a new task, choose a new branch name. |
| Push rejected | Check git status and fetch the latest changes. Ask your buddy before resolving diverged history. Do not force-push. |
| Pull would overwrite changes | Commit your work on its task branch before pulling or switching. |
| Large file rejected | Remove the file from the pending commit with help; deleting the working file alone does not remove it from commit history. Use a documented data download instead. |
| Merge conflict | Stop, ask your buddy, compare the conflicting changes, resolve them together and test. Keep your work; do not blindly accept all changes from one side. |

## 10. Check that your setup is complete

Please work through this checklist:

- Open this private repository while signed into your own GitHub account.
- Open the cloned project folder in VS Code.
- Run the environment check successfully.
- Create and publish a small task branch.
- Open a pull request for a useful first contribution, such as a sample-data check or a setup clarification.

Please use your first small project task to check that the connection works; you do not need to create a separate practice submission.

## Official help

- [Invite collaborators](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).
- [Clone and work with remotes in VS Code](https://code.visualstudio.com/docs/sourcecontrol/repos-remotes).
- [GitHub sign-in and pull requests in VS Code](https://code.visualstudio.com/docs/sourcecontrol/github).
- [Python environments in VS Code](https://code.visualstudio.com/docs/python/environments).
- [Jupyter notebooks in VS Code](https://code.visualstudio.com/docs/datascience/jupyter-notebooks).
- [Git Credential Manager](https://github.com/git-ecosystem/git-credential-manager).
- [How .gitignore works](https://git-scm.com/docs/gitignore).

I have set up the starting workspace. Let's use it to build our analysis and keep our source data, final notebook, report and presentation together.
