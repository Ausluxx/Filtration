"""Compares your module with the library of the app:  python benchmark.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))
from portfolio_builder import *

import numpy as np, filtration as fl
f = fl.load("french_monthly"); R = f.loc[:, "NoDur":"Other"].values; rf = f.RF.values[120:]
for name, rule in {"equal weight": lambda X: np.full(X.shape[1], 1/X.shape[1]), "minimum variance": lambda X: min_variance_long_only(shrink(X, 0)), "with shrinkage 0.3": lambda X: min_variance_long_only(shrink(X, .3))}.items():
    r = walk_forward(R[::1], 120, rule, .001) - rf; print(f"{name:20s} excess {r.mean()*12:.2%}  volatility {r.std()*12**.5:.2%}  Sharpe {r.mean()/r.std()*12**.5:.2f}")
