"""Compares your module with the library of the app:  python benchmark.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))
from vol_forecaster import *

import numpy as np, filtration as fl
rng = np.random.default_rng(5); x = np.zeros(3000); h = 1.
for t in range(3000): x[t] = np.sqrt(h)*rng.standard_normal(); h = .02 + .1*x[t]**2 + .88*h
w, a, b = fit_garch(x[:2000]); print(f"your estimates  {w:.4f} {a:.4f} {b:.4f}   planted 0.0200 0.1000 0.8800")
g = fl.garch_fit(x[:2000]); print("library:", g if not hasattr(g, "keys") else {k: (round(float(v), 4) if np.ndim(v) == 0 else "...") for k, v in g.items()})
v = x[:2000].var(); H = {"constant": np.full(1000, v), "EWMA": ewma(x, .94, v)[2000:], "GARCH": garch_filter(x, w, a, b, v)[2000:]}
for k, z in H.items(): print(f"{k:9s} out-of-sample QLIKE {qlike(z, x[2000:]):.4f}")
