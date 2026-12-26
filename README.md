# Filtration

A personal university, laboratory and research workspace for quantitative finance. Nine courses with 51 lessons lead from vectors and Python to exotic options, stochastic volatility and statistical research. Around them are eight laboratories, seven programs to build from scratch, six case studies on data, nine research briefs, 419 graded questions and spaced revision.

It runs in your browser, on your computer. It needs no account, no internet connection and no AI service.

The name comes from probability theory: a filtration 𝓕ₜ is the record of everything known at time *t*, and it only grows.

## Start

**Windows**

1. Right-click the ZIP file and choose *Extract All*. Do not start the program from inside the ZIP file.
2. Open the extracted folder and double-click **Start Filtration.bat**.
3. Your default browser opens http://localhost:8765. Firefox, Chrome and Edge all work: copy the address into the one you prefer.
4. Keep the small black window open while you study. Close it to stop.

Nothing has to be installed. The start file uses PowerShell, which is part of Windows. If your organisation blocks PowerShell, it tries Python instead. Windows may warn about a file from the internet. Choose *More info* and then *Run anyway*, or right-click the ZIP file before extracting it, choose *Properties* and tick *Unblock*.

**macOS and Linux:** run `python3 serve.py` in the folder. Python 3.8 or later is needed.

| Problem | What to do |
|---|---|
| "The app folder was not found" | You started it inside the ZIP file. Extract it first. |
| A blank page | Do not open `index.html` by double-click. Browsers block modules on `file://`. Use the start file. |
| The address does not open | Read the address in the black window. If port 8765 is taken, the program uses the next free one, up to 8774. |
| Python says it is loading for long | The first start takes 5 to 15 seconds. SciPy, pandas and the others load when you import them. |
| My work is missing | See *Backup* below. Most often the address changed: storage belongs to one address, but the `userdata` folder has everything. |

## Use

*How to use this* in the app explains the study method. In short: choose a goal on the curriculum page, open the lesson that the desk recommends, press *Study mode*, answer the questions, and begin each session with *Revision*.

The folder also has a second way to work, in ordinary Python:

```
python -m venv .venv
.venv\Scripts\activate             (macOS and Linux: source .venv/bin/activate)
pip install -r requirements.txt
jupyter lab notebooks
```

- `notebooks/` holds every lesson, case study and laboratory as a Jupyter notebook.
- `studio/` holds the seven build projects as folders with a starting file, `pytest` tests, a benchmark and a reference solution.

## Backup

Your work is in the `userdata` folder, as plain JSON files: `docs` is the current state, `backups` has one copy for each of the last 14 days on which you worked. Copying that folder is a complete backup. *Backup and settings* in the app exports the same thing as one file and restores it anywhere, including the online version and backups of version 1.

To go back to an earlier day: close Filtration, copy the files of that day from `userdata/backups` to `userdata/docs`, start it again.

## Update

1. Close Filtration and extract the new version to a new folder.
2. Copy the `userdata` folder from the old folder to the new one.
3. Start the new version and check your notes. Then delete the old folder.

## Put it online

`docs/HOSTING.md` compares the services and lists every step. The short version: `python tools/export_repo.py` writes a copy without restricted data, you push it to GitHub, and GitHub Pages publishes it. **Never publish this folder itself.** It contains market data that you may use but not redistribute.

## Maintain

```
app/        the app: index.html, css, js, py (Python library), content (lessons, questions, projects), data, vendor
server/     PowerShell server for Windows. serve.py is the same in Python
notebooks/  studio/      generated from app/content
tests/      tools/       see below
docs/       architecture, hosting, Python options, licences, development log, verification report
```

There is no build step for the app: edit a file and reload. After a change to a lesson run `python tools/build_content.py`. To check everything:

```
pip install -r requirements-dev.txt && playwright install chromium
python tools/run_all_tests.py
```

The suites take about 15 minutes and rewrite the table on the Validation page. `python -m pytest tests/test_quant.py` checks the mathematics alone in seconds. `docs/ARCHITECTURE.md` explains how to add a lesson, a question, a resource or a dataset.

## Status

`docs/VERIFICATION_REPORT.md` says what is tested, partly tested and untested. `docs/DEVELOPMENT_LOG.md` says what was done, what is left, and why. Nothing here is investment advice.
