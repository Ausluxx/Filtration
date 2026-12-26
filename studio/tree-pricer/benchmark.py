"""Compares your module with the library of the app:  python benchmark.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))
from tree_pricer import *

import numpy as np, filtration as fl
ref = fl.crr_price(100, 100, 1, .05, .3, 20_000, "put", american=True) if "american" in fl.crr_price.__code__.co_varnames else binomial(100, 100, 1, .05, .3, 8000, "put", True)
print("  steps   binomial error   trinomial error")
for n in (25, 50, 100, 200, 400): print(f"{n:7d} {binomial(100, 100, 1, .05, .3, n, 'put', True) - ref:16.5f} {trinomial(100, 100, 1, .05, .3, n, 'put', True) - ref:17.5f}")
