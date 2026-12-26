"""option_pricer.py: Black-Scholes prices, Greeks and implied volatility. European options, continuous dividend yield q."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq


def d1d2(S, K, T, r, v, q=0.0):
    s = v * np.sqrt(T)
    d1 = (np.log(np.asarray(S) / K) + (r - q + v**2 / 2) * T) / s
    return d1, d1 - s


def price(S, K, T, r, v, kind="call", q=0.0):
    e = 1 if kind == "call" else -1
    d1, d2 = d1d2(S, K, T, r, v, q)
    return e * (S * np.exp(-q * T) * norm.cdf(e * d1) - K * np.exp(-r * T) * norm.cdf(e * d2))


def greeks(S, K, T, r, v, kind="call", q=0.0):
    e = 1 if kind == "call" else -1
    d1, d2 = d1d2(S, K, T, r, v, q)
    dq, dr = np.exp(-q * T), np.exp(-r * T)
    return dict(delta=e * dq * norm.cdf(e * d1), gamma=dq * norm.pdf(d1) / (S * v * np.sqrt(T)), vega=S * dq * norm.pdf(d1) * np.sqrt(T),
                theta=-S * dq * norm.pdf(d1) * v / (2 * np.sqrt(T)) - e * r * K * dr * norm.cdf(e * d2) + e * q * S * dq * norm.cdf(e * d1), rho=e * K * T * dr * norm.cdf(e * d2))


def implied_vol(p, S, K, T, r, kind="call", q=0.0):
    F, D = S * np.exp(-q * T), K * np.exp(-r * T)
    lo, hi = (max(F - D, 0), F) if kind == "call" else (max(D - F, 0), D)
    if not lo < p < hi:
        return float("nan")
    return brentq(lambda v: price(S, K, T, r, v, kind, q) - p, 1e-6, 10, xtol=1e-12)
