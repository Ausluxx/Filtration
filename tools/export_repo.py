"""Writes a copy of the project that may be put on GitHub:  python tools/export_repo.py [folder]     (default: dist/repository)

It leaves out the four datasets that may not be redistributed, your own work (userdata), the bundled Python and the git history of
this folder, because earlier versions contain the restricted files. Never push this project folder itself."""
import os, re, shutil, sys
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "dist", "repository"))
RESTRICTED = {f"app/data/{n}.csv" for n in ("spx_vix", "equities", "treasury_par", "spy_options")}; SKIP = {".git", "dist", "userdata", "__pycache__", ".pytest_cache", ".venv", "node_modules", ".ipynb_checkpoints", ".DS_Store"}
if os.path.exists(out):
    if not os.path.exists(os.path.join(out, "tools", "export_repo.py")) and os.listdir(out): sys.exit("The output folder is not empty and was not made by this script: " + out)
    for f in os.listdir(out):                       # keep .git, so that a second export becomes an ordinary update
        if f != ".git": p = os.path.join(out, f); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
n = size = 0
for d, ds, fs in os.walk(root):
    ds[:] = [x for x in ds if x not in SKIP and os.path.relpath(os.path.join(d, x), root).replace(os.sep, "/") != "app/vendor/pyodide"]
    for f in fs:
        r = os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
        if r in RESTRICTED or f in SKIP or f.endswith(".pyc") or r in ("tests/exercises.json", "tests/fixtures.json"): continue
        if not f.endswith((".woff2", ".woff", ".ttf")) and not r.startswith("app/vendor/") and re.search(r"ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|api[_-]?key\s*[=:]\s*['\"][A-Za-z0-9]{16,}", open(os.path.join(d, f), encoding="utf-8").read(), re.I): sys.exit("possible credential in " + r)
        os.makedirs(os.path.dirname(os.path.join(out, r)), exist_ok=True); shutil.copy2(os.path.join(d, f), os.path.join(out, r)); n += 1; size += os.path.getsize(os.path.join(out, r))
open(os.path.join(out, "app", "data", "index.json"), "w").write('["french_monthly", "fundamentals", "shiller"]')
print(f"{n} files, {size / 1e6:.1f} MB: {out}")
