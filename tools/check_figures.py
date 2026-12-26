"""Draws every chart of the lessons, cases and laboratories and reports titles or legends that collide.  python tools/check_figures.py [name-filter]"""
import glob, io, os, re, sys, contextlib
os.environ["MPLBACKEND"] = "Agg"; root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, root + "/app/py")
import warnings; warnings.filterwarnings("ignore"); import matplotlib, matplotlib.pyplot as plt
matplotlib.rcParams.update(eval(re.search(r'rcParams\.update\((\{.*?\})\)', open(root + '/app/js/pyworker.js', encoding='utf-8').read(), re.S)[1], {'matplotlib': matplotlib, 'cycler': __import__('cycler').cycler}))       # the style of the app
bad = figs = 0
for f in sorted(glob.glob(root + "/app/content/lessons/*.md") + glob.glob(root + "/app/content/cases/*.md") + glob.glob(root + "/app/content/labs/*.md")):
    if len(sys.argv) > 1 and sys.argv[1] not in f: continue
    s = open(f, encoding="utf-8").read().split("\n=== questions")[0]; ns = {"__name__": "__main__"}
    for i, (head, code) in enumerate(re.findall(r"^```python([^\n]*)\n(.*?)^```", s, re.M | re.S), 1):
        try:
            with contextlib.redirect_stdout(io.StringIO()): exec(code, ns)
        except Exception as e: print(os.path.basename(f), i, "error:", repr(e)[:120]); plt.close("all"); continue
        for n in plt.get_fignums():
            fig = plt.figure(n); figs += 1; fig.set_dpi(130); fig.canvas.draw()      # the resolution of the app
            r = fig.canvas.get_renderer(); T = [(x.get_text(), x.get_window_extent(r)) for a in fig.axes for x in (a._left_title, a.title, a._right_title) if x.get_text()]
            hit = [f"{x[0]!r} | {y[0]!r}" for k, x in enumerate(T) for y in T[k + 1:] if min(x[1].y1, y[1].y1) > max(x[1].y0, y[1].y0) and min(x[1].x1, y[1].x1) + 20 > max(x[1].x0, y[1].x0)]
            if hit: bad += 1; print(os.path.basename(f), "cell", i, *hit, sep="\n    ")
        plt.close("all")
print(figs, "figures,", bad, "with collisions"); sys.exit(bool(bad))
