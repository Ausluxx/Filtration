"""Executes every Python cell in the lessons and case studies, in page order, exactly as the browser does.
Usage: python tools/run_content.py [name-filter] [-v]"""
import ast, glob, io, os, re, sys, time, warnings, contextlib, traceback
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(root, "app", "py")); warnings.simplefilter("ignore")
flt = next((a for a in sys.argv[1:] if a != "-v"), ""); verbose = "-v" in sys.argv; bad = 0; total = 0
for path in sorted(glob.glob(root + "/app/content/lessons/*.md") + glob.glob(root + "/app/content/cases/*.md") + glob.glob(root + "/app/content/labs/*.md")):
    if flt not in path: continue
    ns = {"__name__": "__main__"}; name = os.path.basename(path)
    for title, code in re.findall(r"^```python *(.*?)\n(.*?)^```", open(path).read(), re.S | re.M):
        total += 1; out = io.StringIO(); t0 = time.time()
        try:
            tree = ast.parse(code); last = tree.body.pop() if isinstance(tree.body[-1], ast.Expr) else None
            with contextlib.redirect_stdout(out):
                exec(compile(tree, title, "exec"), ns)
                v = eval(compile(ast.Expression(last.value), title, "eval"), ns) if last else None
                if v is not None and "matplotlib" not in type(v).__module__ and not isinstance(v, list): print(v)
        except Exception: bad += 1; print("FAILED", name, title); traceback.print_exc(limit=2)
        plt.close("all")
        if verbose: print(f"--- {name} | {title} ({time.time()-t0:.1f}s)\n{out.getvalue()}")
print(total - bad, "of", total, "cells ran"); sys.exit(bool(bad))
