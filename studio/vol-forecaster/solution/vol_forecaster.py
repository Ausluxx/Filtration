"""vol_forecaster.py: conditional variance models. Returns are in percent with mean zero."""
import numpy as np
from scipy.optimize import minimize


def ewma(x, lam, h0):
    return garch_filter(x, 0.0, 1 - lam, lam, h0)


def garch_filter(x, omega, alpha, beta, h0):
    h = np.empty(len(x)); h[0] = h0
    for t in range(1, len(x)):
        h[t] = omega + alpha * x[t-1]**2 + beta * h[t-1]
    return h


def fit_garch(x):
    x = np.asarray(x, float); v = x.var()
    def nll(p):
        w, a, b = p
        if w <= 0 or a < 0 or b < 0 or a + b >= .9999: return 1e10
        h = garch_filter(x, w, a, b, v)
        return 0.5 * np.sum(np.log(h) + x**2 / h)
    best = min((minimize(nll, [v * (1 - a - b), a, b], method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-6, maxiter=4000)) for a, b in ((.05, .9), (.12, .8))), key=lambda o: o.fun)
    return tuple(best.x)


def qlike(h, x):
    return float(np.mean(np.log(h) + np.asarray(x)**2 / h))


def forecast(omega, alpha, beta, h_next, H):
    s = alpha + beta; m = omega / (1 - s)
    return m + s ** np.arange(H) * (h_next - m)
