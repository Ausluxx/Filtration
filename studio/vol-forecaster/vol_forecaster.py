"""vol_forecaster.py: conditional variance models. Returns are in percent with mean zero."""
import numpy as np
from scipy.optimize import minimize


def ewma(x, lam, h0):
    """h[t] uses returns up to t-1 only. h[0] = h0. Same length as x."""
    raise NotImplementedError


def garch_filter(x, omega, alpha, beta, h0):
    """Conditional variances of GARCH(1,1), with h[0] = h0. Same length as x."""
    raise NotImplementedError


def fit_garch(x):
    """Maximum likelihood estimates (omega, alpha, beta), starting the recursion at the sample variance."""
    raise NotImplementedError


def qlike(h, x):
    """Average QLIKE loss: log(h) + x^2 / h."""
    raise NotImplementedError


def forecast(omega, alpha, beta, h_next, H):
    """Expected variances for days 1..H, given tomorrow's variance h_next."""
    raise NotImplementedError
