# Verification report

26 December 2026. "Tested" means that a program ran and the result was compared with something. `tools/run_all_tests.py` repeats the main suites. `tests/package.py` and `tests/upgrade.py` repeat the last two rows of the table.

## 1. What version 1 claimed, and what was found

| Claim | Finding |
|---|---|
| 10 lessons, 8 laboratories, 6 cases, 96 questions, 20 coding tasks, 39 resources | Confirmed by counting the source |
| Python runs in the browser | Confirmed. The hosted copy downloaded about 100 MB first |
| Black-Scholes, trees, Monte Carlo and the rest are correct | Confirmed against independent libraries (462 checks) |
| Works on its own | Partly. The hosted copy relied on claude.ai for storage and downloads. The local copy needed Python installed and an internet connection for the first cell |
| Curriculum in stages | Incomplete. Most topics were links to outside reading, labelled as such |
| Tutor | Depended on Claude. **Removed** |
| Tested in browsers | Chromium only |
| Data may be published | No. Four of the seven datasets have restrictive or unclear terms |

The original was backed up before any change and its tag `v1.0` is in the working history.

## 2. Test results

| Suite | Result | Compared with |
|---|---|---|
| Python library | 462 of 462 | QuantLib, `arch`, `statsmodels`, CVXPY, published values, limits |
| Laboratory engine (JavaScript) | 1,658 of 1,658 | the Python library |
| Exercises and build projects | 187 of 187 | 90 model solutions pass, 90 starting files fail, 7 benchmarks |
| Python cells in the text | 203 of 203 | run without error |
| Local servers (Python and PowerShell 7) | 28 of 28 | includes attempts to write from another website, to read outside the folder, and an unread download that must not block others |
| App in Chromium | 716 of 716, twice | every page, every slider at both ends, every cell and exercise. Once with each local server |
| App in Firefox 153 | 177 of 177 | every page, study functions, Python, switching browser |
| Online build on a local web server | 124 of 124 | in a subfolder, with security headers, and offline after the first visit |
| Jupyter notebooks | 66 of 66 | run from top to bottom |
| Move from version 1 | 11 of 11 | a backup made by the real version 1 |
| Desktop package | 12 of 12 | unpacked to a folder with spaces, all outside addresses blocked, both servers |

## 3. The brief, part by part

| Part | Status | Note |
|---|---|---|
| Independence from Claude | **Implemented, tested** | The package test blocks every outside address and still runs all packages |
| Windows package | **Implemented, partly tested** | The server passes its 14 tests with PowerShell 7 on a real Windows machine at GitHub, on every push. A double-click on `Start Filtration.bat` and Windows PowerShell 5.1 are not tested |
| Firefox, Chromium | **Tested** | On Linux |
| Chrome on Windows | **Tested on the live site** | All 81 pages and all 8 laboratories without an error, saving, reload, Python from the CDN |
| Edge, Safari | **Unverified** | Edge shares Chromium's engine. Safari does not |
| Online deployment | **Live** | https://ausluxx.github.io/Filtration/ since 26 December 2026. Restricted files checked absent. Work without a connection was tested on the same files locally, not on the live address |
| Curriculum, 9 courses, 51 lessons | **Implemented** | Code and numbers tested. The prose has had no second reader |
| Study mode, highlights, notes, bookmarks, revision, recall, retests | **Implemented, tested** | |
| Recommendation from progress | **Implemented, tested** | Follows prerequisites, weak lessons and your goal by rules. It is not a model of learning |
| Laboratories | **Implemented, tested** | |
| Coding studio | **Implemented, tested** | |
| Research workspace | **Implemented, tested** | The app cannot judge an argument. You mark it against criteria |
| Backup, recovery | **Implemented, tested** | Export, restore, daily copies |
| Library, 56 resources | **Implemented** | Repositories, licences and DOIs checked on 26 December 2026. Contents of paid books were not read |
| Phone layout | **Tested** | In a 390-pixel window, not on a phone |
| Screen readers | **Unverified** | Labels and keyboard use exist. No screen reader was run |

## 4. Known limits

- Online, 4 of 7 datasets are missing. Cells that need them say so. The data pack restores them for you alone.
- Work saved online lives in one browser. If that browser is cleared without an export, the work is gone.
- Market data end on 24 December 2026.
- Reading times (82 hours in total) are estimates from text length.
- Statistical results in the cases are teaching examples on small samples, with their weaknesses stated beside them.
