"""risk_engine.py: tail risk of a portfolio. Losses are positive numbers."""
import numpy as np
from scipy.stats import norm, chi2


def historical(losses, alpha):
    """(VaR, ES): VaR is the smallest loss x with at least a share alpha of losses <= x, ES the mean of losses >= VaR."""
    raise NotImplementedError


def parametric(w, mu, S, alpha):
    """(VaR, ES) of the loss -w'r for normal returns r ~ N(mu, S)."""
    raise NotImplementedError


def component_var(w, S, alpha):
    """Contributions to the normal VaR with zero mean. They add up to the VaR."""
    raise NotImplementedError


def kupiec(breaches, n, alpha):
    """p-value of the likelihood-ratio test that the breach probability is 1 - alpha."""
    raise NotImplementedError
