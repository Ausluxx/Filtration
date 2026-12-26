"""Compares your module with the library of the app:  python benchmark.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))
from monte_carlo_engine import *

import numpy as np, filtration as fl
rng = np.random.default_rng(3)
p, se = estimate(np.maximum(paths(100, .05, .2, 1, 1, 200_000, rng)[:, -1] - 100, 0), .05, 1); print(f"European call {p:.4f} +- {1.96*se:.4f}, formula {fl.bs_price(100, 100, 1, .05, .2):.4f}")
X = paths(100, .05, .2, 1, 12, 100_000, rng)[:, 1:]; a = estimate(np.maximum(X.mean(1) - 100, 0), .05, 1); b = asian_call(100, 100, .05, .2, 1, 12, 100_000, rng)
print(f"Asian call: plain {a[0]:.4f} (se {a[1]:.5f}), with control {b[0]:.4f} (se {b[1]:.5f}): {(a[1]/b[1])**2:,.0f} times fewer paths for the same precision")
