"""Executes every notebook from top to bottom in Jupyter's own kernel, without changing the files.  python tools/run_notebooks.py [name-filter]"""
import glob, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import nbformat; from nbclient import NotebookClient
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); F = [f for f in sorted(glob.glob(root + "/notebooks/*.ipynb")) if (sys.argv[1] if len(sys.argv) > 1 else "") in f]
def go(f):
    t = time.time(); nb = nbformat.read(f, 4)
    try: NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata": {"path": root + "/notebooks"}}).execute(); e = ""
    except Exception as x: e = str(x)[-600:]
    print("FAILED" if e else "ok", os.path.basename(f), f"{time.time() - t:.0f}s", e, flush=True); return not e
with ThreadPoolExecutor(2) as p: R = list(p.map(go, F))
print(sum(R), "of", len(R), "notebooks ran"); sys.exit(sum(R) < len(R))
