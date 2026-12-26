"""portfolio_builder.py: long-only minimum-variance portfolios with shrinkage, and a walk-forward test."""
import numpy as np


def shrink(R, delta):
    """Covariance of the rows of R (T, n), shrunk by delta towards a diagonal matrix with the same variances."""
    raise NotImplementedError


def min_variance_long_only(S):
    """Fully invested weights >= 0 with the smallest variance."""
    raise NotImplementedError


def risk_shares(w, S):
    """Share of portfolio variance contributed by each asset. Sums to 1."""
    raise NotImplementedError


def walk_forward(R, window, rule, cost):
    """At each t >= window call rule(R[t-window:t]) for weights, hold them during period t, rebalance every period.
    Cost is charged per unit of turnover against the weights after drift. The first purchase is free.
    Return the array of net portfolio returns."""
    raise NotImplementedError
