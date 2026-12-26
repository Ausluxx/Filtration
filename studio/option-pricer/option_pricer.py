"""option_pricer.py: Black-Scholes prices, Greeks and implied volatility. European options, continuous dividend yield q."""
import numpy as np
from scipy.stats import norm


def d1d2(S, K, T, r, v, q=0.0):
    """Return (d1, d2). Must work on numbers and on NumPy arrays."""
    raise NotImplementedError


def price(S, K, T, r, v, kind="call", q=0.0):
    """Price of a European call or put."""
    raise NotImplementedError


def greeks(S, K, T, r, v, kind="call", q=0.0):
    """Dictionary with delta, gamma, vega (per unit of volatility), theta (per year) and rho (per unit of rate)."""
    raise NotImplementedError


def implied_vol(p, S, K, T, r, kind="call", q=0.0):
    """Volatility at which price() returns p. Return nan if p violates the no-arbitrage bounds."""
    raise NotImplementedError
