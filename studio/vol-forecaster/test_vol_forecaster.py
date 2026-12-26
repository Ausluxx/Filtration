"""Run in this folder:  pytest -x     (add  -k ewma  for the first stage only)"""
from vol_forecaster import *


# ---- EWMA: The most common volatility error is using today's return in today's forecast.
import numpy as np
def test_ewma_values():
    "Three steps by hand"
    assert np.allclose(ewma(np.array([1., 2., 3.]), .9, 1.), [1., 1., 1.3])
def test_ewma_no_peek():
    "Today's forecast ignores today's return"
    x = np.ones(10); y = x.copy(); y[5] = 50; a, b = ewma(x, .9, 1.), ewma(y, .9, 1.); assert np.allclose(a[:6], b[:6]) and b[6] > a[6]


# ---- GARCH filter and loss: The recursion and the measure by which it will be judged.
import numpy as np
def test_garch_filter_and_loss_values():
    "Recursion by hand"
    assert np.allclose(garch_filter(np.array([2., 0, 1]), .1, .2, .7, 1.), [1., 1.6, 1.22])
def test_garch_filter_and_loss_long_run():
    "Without news the variance decays to omega / (1 - beta)"
    assert abs(garch_filter(np.zeros(500), .1, .2, .7, 5.)[-1] - 1/3) < 1e-9
def test_garch_filter_and_loss_qlike():
    "QLIKE is smallest at the true variance"
    x = 2*np.random.default_rng(0).standard_normal(50_000); L = [qlike(np.full(len(x), v), x) for v in (3., 4., 5.)]; assert L[1] == min(L)


# ---- Likelihood: Recover parameters that you planted.
import numpy as np
def test_likelihood_recovers():
    "Planted parameters from 6,000 observations"
    rng = np.random.default_rng(1); x = np.zeros(6000); h = 1.
    for t in range(6000): x[t] = np.sqrt(h)*rng.standard_normal(); h = .05 + .1*x[t]**2 + .85*h
    w, a, b = fit_garch(x); assert abs(a-.1) < .03 and abs(b-.85) < .05 and abs(w/(1-a-b) - 1) < .15, (w, a, b)
def test_likelihood_scale():
    "Measuring returns in other units changes omega only"
    rng = np.random.default_rng(2); x = np.zeros(1500); h = 1.
    for t in range(1500): x[t] = np.sqrt(h)*rng.standard_normal(); h = .05 + .1*x[t]**2 + .85*h
    p, q = fit_garch(x), fit_garch(3*x); assert abs(p[1]-q[1]) < .005 and abs(p[2]-q[2]) < .01 and abs(q[0]/p[0] - 9) < .5, (p, q)


# ---- Forecast: From tomorrow to next month.
import numpy as np
def test_forecast_first_and_limit():
    "Starts at tomorrow and ends at the long-run level"
    f = forecast(.02, .1, .88, 3., 2000); assert abs(f[0]-3) < 1e-12 and abs(f[-1]-1) < 1e-9 and (np.diff(f) <= 1e-12).all()
def test_forecast_recursion():
    "Each day follows from the day before"
    f = forecast(.02, .1, .88, 3., 10); assert np.allclose(f[1:], .02 + .98*f[:-1])
