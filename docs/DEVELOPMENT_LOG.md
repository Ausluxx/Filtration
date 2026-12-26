# Development log

Read this first when you, or a future session with an assistant, continue the work. Newest phase at the top.

## State

Version 2, 26 December 2026. The app is complete enough to study with for a year. Open items are listed under *Next phases*.

## Phase 2b: published

The site is at https://ausluxx.github.io/Filtration/. The workflow tests and publishes on every push. The local servers have their own job on Linux and Windows, which does not hold back the website. The Python server now also answers on the IPv6 form of localhost and refuses backslash paths. `tools/check_figures.py` finds colliding chart titles.

## Phase 2: independence, full curriculum, research workspace (version 2)

**Independence.** Removed the tutor and everything specific to claude.ai. Added a PowerShell server and start file for Windows, a stricter `serve.py`, work saved as files with daily copies, Python bundled with the desktop package and loaded package by package. Added a public build without restricted data, a service worker, a repository export and a GitHub workflow.

**Curriculum.** From 10 lessons and external reading lists to 51 lessons in nine courses. The ten original lessons are kept, with corrections. New lessons use one file each. 419 questions, 164 cards, 51 recall tasks, 41 new figures.

**Study.** Study mode, highlights, notes, bookmarks, prerequisite checks, testing out, goals, recall tasks beside cards, retests of finished lessons. Completion rests on solved questions.

**Laboratories.** Black-Scholes gained views across strikes, towards expiry, and in a world with stochastic volatility. Binomial gained trinomial trees and a comparison of convergence. Monte Carlo gained Euler and Milstein schemes. Four laboratories gained open data for the online version.

**Studio and research.** Seven build projects in 27 stages. Cases have a ten-part design. Nine briefs at three levels. Independent projects with question, hypothesis, data, method, results, limits, and a report export.

**Corrections to version 1 or to drafts, found by tests**

- Factor alphas were about 5% too high because returns were not in excess of the risk-free rate.
- The stress lesson, the VaR clustering measure and the market-making example had numbers that their own code did not support. Texts were rewritten from the output.
- Two exercises failed at the edge of their tolerance. The method was improved, not the tolerance.
- The Windows server could freeze: one download that the browser had not finished reading blocked every other request. It now sends without waiting. A regression test covers both servers.
- A failed read of a dataset was remembered, so an imported file was ignored until the next reload.

## Phase 1: first version

Ten lessons, eight laboratories, six cases, 96 questions, a hosted copy as a private claude.ai artifact. That copy still exists, unchanged. Its work moves here with *Export* and *Restore* (tested in `tests/upgrade.py`).

## Decisions worth remembering

- **Never push this folder's git history.** Old commits contain the licensed market data. Use `tools/export_repo.py`.
- Tolerances are fixed by numerical analysis and are not loosened to make a test pass.
- Text in lessons quotes numbers printed by the cell beside it. After changing a cell or dataset run `tools/run_content.py <lesson> -v` and compare.
- Resources carry the date on which they were checked. Links were checked on 26 December 2026.
- `mlfinlab` was left out because it is no longer open source.

## Next phases

| Phase | Work | Why it is open |
|---|---|---|
| 3. Real Windows | Double-click the start file on Windows 10 and 11, in Edge, Firefox and Chrome | The server is tested on Windows, the double-click is not |
| 4. Read with fresh eyes | Study the lessons in order and note every unclear step. Each lesson was checked by its code and tests, and not by a second reader | Needs a reader |
| 5. Depth | Case studies for rates and credit, a lesson on XVA, multi-curve bootstrapping, more application questions (the smallest group) | Beyond the brief's list |
| 6. Upkeep | Every six months: check links, update Pyodide, refresh your own market data | Routine |
