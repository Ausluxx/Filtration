# How Python runs, and the alternatives

The first version downloaded about 100 MB before the first cell ran. This page records what was measured and why the present design was chosen.

| Option | First use | Without internet | Graded exercises | Decision |
|---|---|---|---|---|
| Pyodide from the desktop folder | No download | Yes | Yes | **Desktop default** |
| Pyodide from a CDN, packages on demand | About 6 MB for the interpreter, then each package when imported | After first use | Yes | **Online default** |
| JupyterLite inside the site | 67 MB more on the server | After first use | No | Not included |
| JupyterLab on your computer | `pip install`, several hundred MB | Yes | Through `pytest` in `studio/` | **Supported as a second way** |
| A Python server online | None | No | Possible | Rejected: cost, and other people's code on your server |

**Where the size comes from.** Compressed sizes in MB: interpreter 6, NumPy 2.8, SciPy 16.4, pandas 4.5, matplotlib 6.7, statsmodels 8.1, scikit-learn 5.6, SymPy 4.1. Version 1 loaded most of them at the start. Now a package loads when a cell imports it. A lesson that needs only NumPy costs about 9 MB once, and the service worker keeps it.

**JupyterLite.** A default build was made and measured: 67 MB, of which 49.6 MB are source maps and 15.5 MB program code in 290 files. It uses the same Pyodide and the same packages, so it does not reduce the download. It adds a second interface that knows nothing of lessons, tests or progress. It is a good tool, so the Library links to it. Exported notebooks open there. Upload `app/py/filtration.py` and any data files beside them.

**JupyterLab.** Full speed, all packages (QuantLib and `arch` do not exist for the browser), a real debugger. Use it for research projects with long computations. `notebooks/` and `studio/` are made for it.

**Limits of browser Python.** Two to five times slower than native for loops as a rule of thumb, memory limited to 2 to 4 GB, no threads. A cell that runs too long can be stopped. Nothing in the app pretends to have run: without a working Python the cell shows the error.
