"""Compares your module with the library of the app:  python benchmark.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))
from risk_engine import *

import numpy as np, filtration as fl
f = fl.load("french_monthly"); X = f.loc[:, "NoDur":"Other"]; w = np.full(12, 1/12); L = -(X.values@w); S = X.cov().values
print("99%% historical VaR %.2f%%, ES %.2f%%" % tuple(100*np.array(historical(L, .99)))); print("99%% normal     VaR %.2f%%, ES %.2f%%" % tuple(100*np.array(parametric(w, X.mean().values, S, .99))))
v = np.array([parametric(w, X.values[t-60:t].mean(0), np.cov(X.values[t-60:t].T), .99)[0] for t in range(60, len(X))]); k = int((L[60:] > v).sum()); print(f"rolling normal VaR: {k} breaches in {len(v)} months, expected {len(v)*.01:.1f}, p-value {kupiec(k, len(v), .99):.1e}   (library: {fl.kupiec(k, len(v), .99)[1]:.1e})")
