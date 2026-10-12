# CFG final project: UK gender pay gaps

**Research question:** Is the gender pay gap closing equally across UK industries?

**Team:** Kate, Priya, Samira, Momoko, Anjana, Dila and Angel.

This private repository is our shared home for code, notebooks, SQL, figures and the final project files. Use the [shared tracker](https://docs.google.com/spreadsheets/d/1xGSxr4x75BDDbw83uYm72ZaaEZluWAcEe3N_gSla79Y/edit) for tasks and CFG activity logs. Record activities there once.

## Start here

1. Kate invites the other six members to this repository.
2. Each person accepts their invitation and installs Git, Python and VS Code.
3. Each person clones this repository once and sets up their own Python environment.
4. Work on a branch for your task, push it, and ask your buddy to review a pull request.

You do not need to work at the same time or use VS Code Live Share. Everyone has a local copy on their laptop; GitHub holds the shared version.

## 1. Repository access: Kate does this once

The repository is **private**. Sending the URL alone does not grant access.

1. Ask Priya, Samira, Momoko, Anjana, Dila and Angel for their GitHub usernames. Each person uses her own GitHub account.
2. Open this repository in GitHub, then **Settings > Collaborators** (sometimes under **Collaborators and teams**).
3. Choose **Add people**, search for the exact username, check that it is the right account, and send the invitation.
4. Each person accepts the invitation while signed into that account. Check GitHub notifications or the invitation email.
5. Open the repository link again. Seeing README.md means access is working.
6. Add the instructor account specified by CFG before submission. The guidebook names **CFGer**; confirm this is still the account your instructor wants.

Collaborator invitations have not been sent yet: the six GitHub usernames are still needed. Do not share passwords or access tokens.

Repository: https://github.com/Kate-Maksimcuka/CFG-Final-Project

## 2. Install the tools: everyone does this once

| Tool | Purpose | Official download |
| --- | --- | --- |
| Git | Tracks changes and connects your laptop to GitHub | https://git-scm.com/downloads |
| Python | Runs the project code | https://www.python.org/downloads/ |
| Visual Studio Code | Editor for Python, SQL and notebooks | https://code.visualstudio.com/download |

Agree one Python minor version for the group before analysis starts; Python 3.12 is a sensible starting proposal. An existing compatible installation can be used. On Windows, select the installer option to add Python to PATH if offered. Restart VS Code after installing Git or Python.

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

## 3. Clone the repository: everyone does this once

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

**Do not create another GitHub repository or fork for routine team work.** Everyone clones this same repository. Clone once; use Pull to get later updates.

## 4. Set your Git identity: everyone does this once

In the VS Code terminal, inside CFG-Final-Project, replace the example name and email with your own details:

```bash
git config user.name "Your Name"
git config user.email "your-github-email@example.com"
git config --get user.name
git config --get user.email
```

Use an email associated with your GitHub account, or copy your GitHub-provided no-reply address from **GitHub Settings > Emails**. These commands configure this repository only. They label commits; they do not grant access or sign you in.

## 5. Create your Python environment

A virtual environment is this project's own package folder. Each laptop creates its own **.venv**; it is ignored by Git and must not be uploaded.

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

The initial packages are deliberately unpinned. Once the team has verified a working shared setup, record the agreed Python version and freeze tested package versions for reproducibility before final submission. Avoid adding packages without a clear project need.

## 6. How we organise the project

At creation, the repository contains README.md, requirements.txt and a Python .gitignore. Create the following folders when you first need them; Git tracks files, not empty folders.

```text
data/
  raw/          Original source files; keep them unchanged
  processed/    Clean tables created by code
notebooks/      Exploration and analysis notebooks
src/            Reusable Python preparation and analysis code
sql/            Database creation and SQL queries
figures/        Checked charts for the report and presentation
reports/        Final report and presentation
```

Use descriptive filenames, for example `notebooks/industry_trends.ipynb` or `src/prepare_pay_gap.py`. A single person should own edits to a particular notebook at a time. Develop separate notebooks/scripts, then agree how to assemble the final submission notebook.

Keep source URLs, downloaded editions and setup instructions with the project. Use relative file paths rather than laptop-specific paths such as C:\Users\YourName or /Users/yourname. Large data files can be supplied through documented download/access instructions instead of Git; agree this with the team and instructor. Do not commit credentials, .env files, personal environments or temporary database files.

Suggested sources already discussed:

- [ONS ASHE gender pay-gap tables](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/annualsurveyofhoursandearningsashegenderpaygaptables).
- [ONS JOBS03 employee jobs by industry and sex](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/employeejobsbyindustryjobs03), for women's share of jobs.
- [ONS JOBS02 workforce jobs by industry](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/workforcejobsbyindustryjobs02), alternative for the job-growth question using employee-job figures.

Confirm the selected questions and second source in the tracker. These are starting proposals, not completed research findings.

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

Replace `kate/database-design` with your own lowercase name and task, for example `priya/pay-data-sample` or `anjana/industry-chart`. These examples do not assign anyone a role. Use a fresh branch name for each new task.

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
git add src/prepare_pay_gap.py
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
6. The buddy reviews the changed code and outputs. Make requested fixes on the same branch, commit and push again; the pull request updates.
7. Once reviewed and conflict-free, an agreed team member merges it. Do not merge your own unreviewed work by habit.
8. Update the task status and output link in the tracker, then record your contribution in your CFG log.

These are team working agreements; GitHub branch protection has not been configured to enforce them.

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
- Save reusable logic in .py files and use notebooks to explain results.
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

## 10. Setup is complete when each person can...

- Open this private repository while signed into her own GitHub account.
- Open the cloned project folder in VS Code.
- Run the environment check successfully.
- Create and publish a small task branch.
- Open a pull request for a useful first contribution, such as a sample-data check or a setup clarification.

No separate practice submission is required. The first real small task can double as the connection check.

## Official help

- [Invite collaborators](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).
- [Clone and work with remotes in VS Code](https://code.visualstudio.com/docs/sourcecontrol/repos-remotes).
- [GitHub sign-in and pull requests in VS Code](https://code.visualstudio.com/docs/sourcecontrol/github).
- [Python environments in VS Code](https://code.visualstudio.com/docs/python/environments).
- [Jupyter notebooks in VS Code](https://code.visualstudio.com/docs/datascience/jupyter-notebooks).
- [Git Credential Manager](https://github.com/git-ecosystem/git-credential-manager).

This repository is a starting workspace. Analysis, source data, final notebook, report and presentation still need to be produced by the team.
