"""Compares your module with the library of the app:  python benchmark.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))
from option_pricer import *

import numpy as np, filtration as fl
rng = np.random.default_rng(1); n = 5000
S, K, T, r, v, q = rng.uniform(50, 150, n), rng.uniform(50, 150, n), rng.uniform(.05, 3, n), rng.uniform(0, .08, n), rng.uniform(.05, .8, n), rng.uniform(0, .05, n)
for k in ("call", "put"):
    print(k, "largest difference from the reference library:", np.abs(price(S, K, T, r, v, k, q) - fl.bs_price(S, K, T, r, v, k, q)).max())
g, h = greeks(S, K, T, r, v, "put", q), fl.bs_greeks(S, K, T, r, v, "put", q)
print({k: float(np.abs(g[k] - h[k]).max()) for k in g if k in h})
