"""Copies Python for the browser into the app, so that the desktop package works without internet.

  python tools/vendor_pyodide.py <folder with an unpacked pyodide-0.29.5.tar.bz2>

Only the files that the app can load are copied: the interpreter and the packages below with everything they need."""
import json, os, shutil, sys
WANT = ["numpy", "scipy", "pandas", "matplotlib", "statsmodels", "scikit-learn", "sympy", "cvxpy-base"]
CORE = ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]
src = sys.argv[1]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "vendor", "pyodide")
lock = json.load(open(os.path.join(src, "pyodide-lock.json"))); P = lock["packages"]; need, todo = set(), [w for w in WANT]
while todo:
    k = todo.pop()
    if k in need: continue
    need.add(k); todo += P[k]["depends"]
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for f in CORE + [P[k]["file_name"] for k in need]: shutil.copy(os.path.join(src, f), out)
size = lambda fs: sum(os.path.getsize(os.path.join(out, f)) for f in fs) / 1e6
print(f"interpreter {size(CORE):.1f} MB"); [print(f"  {k:18s} {size([P[k]['file_name']]):5.1f} MB") for k in sorted(need, key=lambda k: -size([P[k]['file_name']]))]
print(f"total {size(os.listdir(out)):.1f} MB in {len(os.listdir(out))} files")
