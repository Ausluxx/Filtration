"""portfolio_builder.py: long-only minimum-variance portfolios with shrinkage, and a walk-forward test."""
import numpy as np


def shrink(R, delta):
    S = np.cov(np.asarray(R).T)
    return (1 - delta) * S + delta * np.diag(np.diag(S))


def min_variance_long_only(S):
    """projected gradient on the simplex, with acceleration"""
    n = len(S); w = z = np.full(n, 1 / n); L = np.linalg.eigvalsh(S)[-1]; t = 1.0
    def proj(v):
        u = np.sort(v)[::-1]; c = (np.cumsum(u) - 1) / np.arange(1, n + 1); return np.maximum(v - c[np.where(u > c)[0][-1]], 0)
    for _ in range(20000):
        new = proj(z - S @ z / L); t2 = (1 + np.sqrt(1 + 4 * t * t)) / 2; z = new + (t - 1) / t2 * (new - w)
        done = np.abs(new - w).max() < 1e-13; w, t = new, t2
        if done: break
    return w


def risk_shares(w, S):
    return w * (S @ w) / (w @ S @ w)


def walk_forward(R, window, rule, cost):
    R = np.asarray(R, float); out, held = [], None
    for t in range(window, len(R)):
        w = np.asarray(rule(R[t - window:t]), float)
        turn = 0.0 if held is None else np.abs(w - held).sum()
        g = w @ R[t]
        out.append(g - cost * turn)
        held = w * (1 + R[t]) / (1 + g)
    return np.array(out)
