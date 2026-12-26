# Third-party material

## Software included

| Component | Version | Licence | Where |
|---|---|---|---|
| KaTeX | 0.16.22 | MIT | both versions |
| CodeMirror | 5.65.18 | MIT | both |
| STIX Two Text, Instrument Sans, JetBrains Mono | via Fontsource | SIL Open Font License 1.1 | both |
| Pyodide (CPython in WebAssembly) | 0.29.5 | MPL-2.0, CPython under the PSF licence | in the desktop package. Online from cdn.jsdelivr.net |
| NumPy, SciPy, pandas, statsmodels, scikit-learn, SymPy, mpmath, patsy, joblib, threadpoolctl, contourpy, kiwisolver, cycler | as built for Pyodide 0.29.5 | BSD | as above |
| matplotlib, Pillow, fontTools, pyparsing, packaging, python-dateutil, pytz, six | same | matplotlib licence, MIT-CMU, MIT, MIT, Apache/BSD, Apache/BSD, MIT, MIT | as above |
| CVXPY, Clarabel | same | Apache-2.0 | as above |

Each package file (`.whl`) contains its own licence text.

## Data

| File | Source | Terms | Online version |
|---|---|---|---|
| spx_vix, equities, treasury_par | Financial Modeling Prep, 26 December 2026 | Personal use under the subscriber's plan. Do not redistribute | left out |
| spy_options | github.com/cantaro86/Financial-Models-Numerical-Methods, `data/` | AGPL-3.0 repository, original source of the quotes not stated. Two files merged, columns renamed | left out |
| french_monthly | Kenneth R. French Data Library, via `linearmodels` | No formal licence. Widely redistributed for teaching with credit. Copyright Fama and French | included with credit |
| fundamentals | github.com/datasets/s-and-p-500-companies-financials | Open data repository, derived from SEC filings | included |
| shiller | github.com/datasets/s-and-p-500 | Open data repository. Data by Robert Shiller | included |

If you want to be strict about the French data, ask the library or remove `french_monthly.csv`. The laboratories for portfolios, risk and volatility then need another file.

## Text and code

The lessons, questions, laboratories and `filtration.py` were written for this project, with the help of an AI assistant. No code or text was copied from the repositories in the Library. They informed the curriculum and are credited there.
