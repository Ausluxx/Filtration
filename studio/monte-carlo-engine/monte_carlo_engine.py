"""mc_engine.py: Monte Carlo pricing under geometric Brownian motion."""
import numpy as np


def paths(S0, r, v, T, steps, n, rng, q=0.0):
    """Array of shape (n, steps + 1) with exact GBM paths. The first column is S0."""
    raise NotImplementedError


def estimate(payoffs, r, T):
    """Return (price, standard error) from undiscounted payoffs."""
    raise NotImplementedError


def control_variate(y, x, x_mean):
    """Return y minus the best multiple of (x - x_mean), sample by sample."""
    raise NotImplementedError


def asian_call(S0, K, r, v, T, steps, n, rng):
    """Arithmetic Asian call on the average of the monitoring dates 1..steps, with the geometric Asian call as control.
    Return (price, standard error)."""
    raise NotImplementedError
