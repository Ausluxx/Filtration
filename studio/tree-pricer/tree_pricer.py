"""tree_pricer.py: lattice prices for European and American options."""
import numpy as np


def binomial(S, K, T, r, v, n, kind="put", american=False, q=0.0):
    """Cox-Ross-Rubinstein tree with n steps. Loop over time only: use arrays across the nodes."""
    raise NotImplementedError


def trinomial(S, K, T, r, v, n, kind="put", american=False, q=0.0):
    """Trinomial tree with u = exp(v sqrt(2 dt)) and the standard Boyle probabilities."""
    raise NotImplementedError


def boundary(K, T, r, v, n, q=0.0):
    """Exercise boundary of an American put with S = K: array of n + 1 stock prices, the highest node at which
    exercise is optimal at each time step (nan where no node is exercised)."""
    raise NotImplementedError
