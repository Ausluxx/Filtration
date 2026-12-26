"""mc_engine.py: Monte Carlo pricing under geometric Brownian motion."""
import numpy as np
from scipy.stats import norm


def paths(S0, r, v, T, steps, n, rng, q=0.0):
    dt = T / steps
    z = rng.standard_normal((n, steps))
    x = np.cumsum((r - q - v**2 / 2) * dt + v * np.sqrt(dt) * z, axis=1)
    return S0 * np.exp(np.hstack([np.zeros((n, 1)), x]))


def estimate(payoffs, r, T):
    y = np.exp(-r * T) * np.asarray(payoffs, float)
    return float(y.mean()), float(y.std(ddof=1) / np.sqrt(len(y)))


def control_variate(y, x, x_mean):
    c = np.cov(y, x)
    return y - c[0, 1] / c[1, 1] * (x - x_mean)


def _geometric_mean(S0, K, r, v, T, steps):
    """undiscounted expected payoff of the geometric Asian call: the average is lognormal"""
    t = T * np.arange(1, steps + 1) / steps
    m = np.log(S0) + (r - v**2 / 2) * t.mean()
    s = v * np.sqrt(np.minimum.outer(t, t).mean())
    d2 = (m - np.log(K)) / s
    return np.exp(m + s**2 / 2) * norm.cdf(d2 + s) - K * norm.cdf(d2)


def asian_call(S0, K, r, v, T, steps, n, rng):
    X = paths(S0, r, v, T, steps, n, rng)[:, 1:]
    y = np.maximum(X.mean(1) - K, 0)
    g = np.maximum(np.exp(np.log(X).mean(1)) - K, 0)
    return estimate(control_variate(y, g, _geometric_mean(S0, K, r, v, T, steps)), r, T)
