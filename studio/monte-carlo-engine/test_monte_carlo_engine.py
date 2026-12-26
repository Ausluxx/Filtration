"""Run in this folder:  pytest -x     (add  -k paths  for the first stage only)"""
from monte_carlo_engine import *


# ---- Paths: Exact simulation, vectorised. The tests check shape, mean, variance and independence.
import numpy as np
def test_paths_shape():
    "Shape and start"
    X = paths(100, .05, .2, 1, 12, 50, np.random.default_rng(0)); assert X.shape == (50, 13) and (X[:, 0] == 100).all() and (X > 0).all()
def test_paths_moments():
    "Forward and variance of the logarithm"
    X = paths(100, .05, .2, 2, 4, 200_000, np.random.default_rng(0), .02); l = np.log(X[:, -1]/100); assert abs(X[:, -1].mean()/(100*np.exp(.06)) - 1) < .003 and abs(l.std() - .2*2**.5) < .002
def test_paths_increments():
    "Increments are independent"
    d = np.diff(np.log(paths(100, .05, .2, 1, 5, 100_000, np.random.default_rng(1))), axis=1); assert np.abs(np.corrcoef(d.T) - np.eye(5)).max() < .015


# ---- Error bars: A price without a standard error is not a result. The test repeats your estimate 400 times and counts how often the interval contains the truth.
import numpy as np
def test_error_bars_value():
    "Discounting and the sample standard deviation"
    p, s = estimate([0., 10.], .1, 2.); assert abs(p - 5*np.exp(-.2)) < 1e-12 and abs(s - np.exp(-.2)*5) < 1e-12, (p, s)
def test_error_bars_coverage():
    "95% intervals contain the true price about 95% of the time"
    rng = np.random.default_rng(0); hit = 0
    for _ in range(400): p, s = estimate(np.maximum(paths(100, .05, .2, 1, 1, 2000, rng)[:, -1] - 100, 0), .05, 1); hit += abs(p - 10.450584) < 1.96*s
    assert .915 < hit/400 < .98, hit/400


# ---- Control variate: Use what you know exactly to reduce the noise in what you do not.
import numpy as np
def test_control_variate_mean_and_variance():
    "Keeps the mean, removes the correlated part"
    rng = np.random.default_rng(0); x = rng.normal(2, 1, 100_000); y = 3 + 2*(x-2) + rng.normal(0, .5, 100_000); w = control_variate(y, x, 2.); assert abs(w.mean()-3) < .01 and abs(w.std()-.5) < .01
def test_control_variate_uncorrelated():
    "Does no harm when the control is useless"
    rng = np.random.default_rng(0); y, x = rng.normal(size=(2, 50_000)); assert abs(control_variate(y, x, 0.).std()/y.std() - 1) < .001


# ---- Asian option: Put the pieces together. The control should cut the standard error by a factor above ten.
import numpy as np
def test_asian_option_reference():
    "Within four standard errors of a long plain simulation"
    p, s = asian_call(100, 100, .05, .2, 1, 12, 50_000, np.random.default_rng(0)); rng = np.random.default_rng(9); q, t = estimate(np.maximum(paths(100, .05, .2, 1, 12, 400_000, rng)[:, 1:].mean(1) - 100, 0), .05, 1); assert abs(p-q) < 4*np.hypot(s, t), (p, q, t)
def test_asian_option_reduction():
    "Large variance reduction"
    s = asian_call(100, 100, .05, .2, 1, 12, 50_000, np.random.default_rng(0))[1]; assert s < .035/10, f"standard error {s:.4f}"
