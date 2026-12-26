"""Runs every suite and writes app/content/validation.json, which the Validation page displays.
  python tools/run_all_tests.py
  Optional environment: FIREFOX=path of the browser (also needs selenium and geckodriver), FILTRATION_PWSH=path of PowerShell,
  FILTRATION_CDN=unpacked Pyodide folder that stands in for the CDN. A suite that cannot run is recorded as not run."""
import datetime, json, os, platform, re, subprocess, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(root); S = []
def run(name, what, cmd, pat):
    print("running", name, flush=True); r = subprocess.run(cmd, capture_output=True, text=True); o = r.stdout + r.stderr; m = re.search(pat, o)
    if not m: print(o[-1500:]); S.append(dict(name=name, passed=0, total=1, what="This suite did not run.")); return
    g = {k: int(v or 0) for k, v in m.groupdict().items()}; S.append(dict(name=name, passed=g["p"], total=g.get("t") or g["p"] + g.get("f", 0), what=what)); print("  ", S[-1]["passed"], "of", S[-1]["total"])
py = sys.executable; pt = r"(?:(?P<f>\d+) failed, )?(?P<p>\d+) passed"
run("Python library", "Prices, Greeks, trees, PDE, Monte Carlo, Heston, SABR, GARCH, portfolios, risk, bonds and regressions, against QuantLib, arch, statsmodels, CVXPY, published values and known properties.", [py, "-m", "pytest", "-q", "tests/test_quant.py"], pt)
subprocess.run([py, "-W", "ignore", "tests/make_fixtures.py"], check=True)
run("Laboratory engine", "The JavaScript used by the laboratories, against the Python library, plus coverage tests of its random numbers and Monte Carlo.", ["node", "tests/test_js.mjs"], r"(?P<p>\d+) passed, (?P<f>\d+) failed")
subprocess.run(["node", "tests/test_exercises.mjs"], check=True, stdout=subprocess.DEVNULL)
run("Coding exercises", "Each of the 90 model solutions for exercises and build stages passes its tests, each starting file fails at least one, and the build projects agree with their benchmarks.", [py, "-m", "pytest", "-q", "tests/test_exercises.py"], pt)
run("Code in the text", "Every Python cell in the lessons, case studies and laboratories runs without error in standard Python.", [py, "tools/run_content.py"], r"(?P<p>\d+) of (?P<t>\d+) cells")
cdn = os.environ.get("FILTRATION_CDN"); extra = ["--pyodide", cdn] if cdn else []
run("Local servers", "The start programs for Windows, macOS and Linux serve the app, save work, and refuse requests from other websites and paths outside the app.", [py, "-m", "pytest", "-q", "tests/test_server.py"], pt)
run("The app in Chromium", "Every page renders, every laboratory slider is pushed to both ends, every Python cell and exercise runs in the browser kernel, and saving, backup, revision and phone layout work.", [py, "tests/e2e.py"], r"(?P<p>\d+) passed, (?P<f>\d+) failed")
run("The app in Firefox", "Every page, study mode, highlights, answers, Python, and moving between browsers with the same saved work.", [py, "tests/firefox.py"], r"(?P<p>\d+) passed, (?P<f>\d+) failed")
subprocess.run([py, "tools/build_public.py"], check=True)
run("The online version", "The published files in a subfolder with their security headers: restricted data absent, laboratories on open data, import of the data pack, Python from the CDN, and work without a connection. Run on a local server.", [py, "tests/public.py", *extra], r"(?P<p>\d+) passed, (?P<f>\d+) failed")
run("Jupyter notebooks", "Every exported notebook runs from top to bottom in Jupyter's own kernel.", [py, "tools/run_notebooks.py"], r"(?P<p>\d+) of (?P<t>\d+) notebooks")
import numpy, scipy, QuantLib
json.dump(dict(date=datetime.date.today().strftime("%-d %B %Y"), env=f"Python {platform.python_version()}, NumPy {numpy.__version__}, SciPy {scipy.__version__}, QuantLib {QuantLib.__version__}. Browser kernel: Pyodide 0.29.5. Browsers: Chromium and Firefox on Linux.", suites=S), open("app/content/validation.json", "w"), indent=1)
sys.exit(any(s["passed"] < s["total"] for s in S))
