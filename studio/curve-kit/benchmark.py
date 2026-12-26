"""Compares your module with the library of the app:  python benchmark.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))
from curve_kit import *

import numpy as np
par = np.array([.030, .032, .035, .037, .039]); D = bootstrap(par); z, f = zeros_and_forwards(D)
print("year  par    zero   forward"); [print(f"{i+1:4d} {par[i]:6.2%} {z[i]:6.2%} {f[i]:7.2%}") for i in range(5)]
p = bond_price(.05, D); y = yield_to_maturity(p, .05, 5); d, c = risk(.05, 5, y)
for dy in (.0001, .01, .03):
    true = bond_price(.05, (1+y+dy)**-np.arange(1, 6.)) - p; print(f"yield +{dy:.2%}: true change {true:9.4f}, duration only {-d*dy*p:9.4f}, with convexity {(-d*dy + c*dy*dy/2)*p:9.4f}")
