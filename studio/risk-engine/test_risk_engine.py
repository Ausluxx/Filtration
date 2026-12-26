"""Run in this folder:  pytest -x     (add  -k historical  for the first stage only)"""
from risk_engine import *


# ---- Historical: Definitions matter when data are few.
import numpy as np
def test_historical_small():
    "Ten losses, 90%"
    v, e = historical([3, 1, 2, 10, 5, 4, 7, 6, 9, 8], .9); assert v == 9 and e == 9.5, (v, e)
def test_historical_large():
    "Approaches the normal values"
    v, e = historical(np.random.default_rng(0).standard_normal(400_000), .99); assert abs(v-2.326) < .02 and abs(e-2.665) < .025


# ---- Parametric: Mind the sign of the mean.
import numpy as np
def test_parametric_values():
    "One asset"
    v, e = parametric(np.array([1.]), np.array([.01]), np.array([[.04]]), .99); assert abs(v - (2.326348*.2-.01)) < 1e-6 and abs(e - (2.665214*.2-.01)) < 1e-5
def test_parametric_hedged():
    "A perfect hedge has no risk"
    v, e = parametric(np.array([1., -1]), np.zeros(2), np.full((2, 2), .04) + 1e-18*np.eye(2), .99); assert abs(v) < 1e-7


# ---- Components: Euler's theorem in one line.
import numpy as np
S = np.array([[.04, .01], [.01, .09]]); w = np.array([.6, .4])
def test_components_adds():
    "Components add up"
    assert abs(component_var(w, S, .99).sum() - 2.3263479*np.sqrt(w@S@w)) < 1e-6
def test_components_marginal():
    "Each component is weight times marginal VaR"
    f = lambda a: 2.3263479*np.sqrt(a@S@a); h = 1e-6; d = (f(w + [h, 0]) - f(w - [h, 0]))/(2*h); assert abs(component_var(w, S, .99)[0] - .6*d) < 1e-6


# ---- Backtest: Too many and too few breaches are both evidence against a model.
import numpy as np
def test_backtest_exact():
    "The expected number gives p = 1"
    assert abs(kupiec(10, 1000, .99) - 1) < 1e-9
def test_backtest_rejects():
    "Too many, too few, and none"
    assert kupiec(25, 1000, .99) < .001 and kupiec(1, 1000, .99) < .01 and 0 < kupiec(0, 250, .99) < .05
def test_backtest_size():
    "Rejects a true model about 5% of the time"
    k = np.random.default_rng(0).binomial(2000, .01, 3000); r = np.mean([kupiec(int(i), 2000, .99) < .05 for i in k]); assert .03 < r < .08, r
