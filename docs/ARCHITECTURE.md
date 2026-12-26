# Architecture

## Decisions

**No build step.** The app is plain ES modules served as files. You can read, edit and reload any part of it. The cost is no type checking, which the test suites partly replace.

**No runtime dependence on anyone.** The desktop version contains Python, the packages, fonts and formula renderer. No page contacts a server other than its own. The online version contacts one public CDN for Python and can be pointed elsewhere by placing a Pyodide folder in `app/vendor/pyodide`.

**Two numerical cores.** Laboratories must respond while a slider is moving, and Pyodide needs seconds to start, so their engine is JavaScript (`quant.js`). Lessons and exercises use Python (`filtration.py`). Two independent implementations check each other in `tests/test_js.mjs`, and `tests/test_quant.py` checks Python against QuantLib, `arch`, `statsmodels` and CVXPY.

**Python in the browser, not on a server.** Pyodide runs in a Web Worker, so a runaway loop can be stopped. Packages load when a cell imports them. `docs/PYTHON_OPTIONS.md` has the measurements.

**Your work is a set of small documents.** Each record is `{t, v}` with a timestamp. IndexedDB holds the working copy. On the desktop each document is also written to `userdata/docs/<key>.json`, so all browsers share one state. When copies differ the newer one wins, per document. A backup is all documents in one file. The format is the same as in version 1.

**A local server that trusts nobody.** It listens on localhost, checks the `Host` header, and accepts writes only with the header `X-Filtration`, which another website cannot send. `serve.py` and `server/server.ps1` pass the same tests.

## Files

| Module | Task |
|---|---|
| `app.js` | views and routing |
| `course.js` | what is complete, what is missing, what comes next |
| `study.js` | study mode, highlights, prerequisite checks, testing out |
| `assess.js` | grading, attempts, spaced revision, recall tasks, retests |
| `projects.js` | research workspace, case design, reports |
| `labs.js`, `quant.js` | laboratories and their numerical engine |
| `figures.js`, `figures2.js`, `plot.js` | lesson figures, mastheads, SVG charts |
| `md.js` | Markdown and LaTeX |
| `py.js`, `pyworker.js`, `notebook.js` | Python kernel, notebooks |
| `store.js` | saving, backup |
| `content/curriculum.js` | courses, order, goals, laboratories, cases, briefs |
| `content/library.js` | resources and datasets |

## Grading

- *Algebra* is parsed into a function and compared with the reference at twelve points, so any equivalent form is accepted.
- *Code* runs in a fresh namespace followed by its tests. `tests/test_exercises.py` guarantees that every model solution passes and every starting file fails.
- *Arguments* are marked by the student against criteria shown only after an answer is written.

A lesson is complete when all concept questions, two thirds of the mathematics, the programs and the written argument are solved. A retest follows after 14 days, then at intervals that grow by a factor of 2.5.

Cards and recall tasks follow SM-2 with four grades. A forgotten card returns in ten minutes and its ease drops by 0.2 (minimum 1.3). A missed question becomes a card and retires after three successful reviews.

## Add a lesson

1. Copy a file in `app/content/lessons/`, for example `bonds.md`. The header has the title, minutes, prerequisites, objectives and resources. The text follows, then `=== questions` with questions and cards. Headings are `## Short name | Full title`.
2. Add its id to a course, and to `PATH` after its prerequisites, in `content/curriculum.js`.
3. Add a recall task in `content/recall.md`.
4. `python tools/build_content.py` checks the format and writes `content/bank.js`. Reload the app.
5. `python tools/run_content.py <id> -v` runs its Python cells. Compare the output with your text.
6. `python tools/export_notebooks.py`, then `python tools/run_all_tests.py`.

Blocks in the Markdown: `:::def`, `:::thm`, `:::warn`, `:::side` (margin note), `:::derive` with steps starting `-- `, `:::fig name`, `:::quiz id`, and fenced `python` cells, which are runnable. Link inside the app with `[[lesson-gbm|text]]`.

Ten lessons from version 1 keep their questions in `questions.js` and `cards.js`. New ones should use the single file.

## Add other things

- **Build project:** `content/builds.txt`, then `python tools/build_content.py` and `python tools/export_studio.py`.
- **Resource:** one line in `content/library.js`, with the date on which you checked it.
- **Dataset:** a CSV file in `app/data`, its name in `app/data/index.json`, one line in `DATASETS`. If it may not be redistributed, set the last field to `true` and add it to `RESTRICTED` in `tools/build_public.py` and `tools/export_repo.py`.

## Update Pyodide or a library

`python tools/vendor_pyodide.py <unpacked Pyodide release>` fills `app/vendor/pyodide`. Change the version in `py.js` as well. Run all tests: a new SciPy can move the last digits.
