"""Run in this folder:  pytest -x     (add  -k binomial_european  for the first stage only)"""
from tree_pricer import *


# ---- Binomial, European: Test against the formula and against parity, which must hold exactly on any tree.
import numpy as np
def test_binomial_european_converges():
    "Close to Black-Scholes with 1,000 steps"
    assert abs(binomial(100, 100, 1, .05, .2, 1000, "call") - 10.450584) < 3e-3
def test_binomial_european_parity():
    "Put-call parity to rounding error"
    c, p = binomial(100, 95, .5, .04, .3, 37, "call", q=.01), binomial(100, 95, .5, .04, .3, 37, "put", q=.01); assert abs(c - p - 100*np.exp(-.005) + 95*np.exp(-.02)) < 1e-10
def test_binomial_european_one_step():
    "One step by hand"
    u = np.exp(.2); p = (np.exp(.05)-1/u)/(u-1/u); assert abs(binomial(100, 100, 1, .05, .2, 1, "call") - np.exp(-.05)*p*(100*u-100)) < 1e-10


# ---- Early exercise: Compare holding with exercising at every node.
def test_early_exercise_put():
    "American put, reference 9.870 (20,000-step value)"
    assert abs(binomial(100, 100, 1, .05, .3, 1000, "put", True) - 9.870) < 5e-3, binomial(100, 100, 1, .05, .3, 1000, "put", True)
def test_early_exercise_call():
    "Without dividends early exercise of a call is worthless"
    assert abs(binomial(100, 90, 1, .05, .3, 200, "call", True) - binomial(100, 90, 1, .05, .3, 200, "call")) < 1e-10
def test_early_exercise_floor():
    "Never worth less than immediate exercise"
    assert binomial(60, 100, 1, .05, .3, 100, "put", True) >= 40


# ---- Trinomial: A second lattice, a second opinion.
import numpy as np
def test_trinomial_european():
    "Close to Black-Scholes with 500 steps"
    assert abs(trinomial(100, 100, 1, .05, .2, 500, "call") - 10.450584) < 3e-3
def test_trinomial_agrees():
    "American put agrees with the binomial tree"
    assert abs(trinomial(100, 100, 1, .05, .3, 500, "put", True) - binomial(100, 100, 1, .05, .3, 1000, "put", True)) < 5e-3
def test_trinomial_forward():
    "Prices the forward exactly: call minus put"
    c, p = trinomial(100, 95, .5, .04, .3, 23, "call", q=.01), trinomial(100, 95, .5, .04, .3, 23, "put", q=.01); assert abs(c - p - 100*np.exp(-.005) + 95*np.exp(-.02)) < 1e-9


# ---- Exercise boundary: The answer to "when should I exercise?" is a curve.
import numpy as np
def test_exercise_boundary_shape():
    "Length, end point and range"
    b = boundary(100, 1, .05, .3, 200); assert len(b) == 201 and 95 < b[-1] < 100 and np.nanmax(b) < 100
def test_exercise_boundary_rises():
    "Rises towards expiry"
    b = boundary(100, 1, .05, .3, 400); assert np.nanmean(b[40:80]) < np.nanmean(b[200:240]) < np.nanmean(b[360:400])
def test_exercise_boundary_rate():
    "A higher interest rate raises the boundary"
    assert np.nanmean(boundary(100, 1, .08, .3, 200)[100:]) > np.nanmean(boundary(100, 1, .03, .3, 200)[100:]) + 2
