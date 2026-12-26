"""risk_engine.py: tail risk of a portfolio. Losses are positive numbers."""
import numpy as np
from scipy.stats import norm, chi2


def historical(losses, alpha):
    x = np.sort(np.asarray(losses, float)); k = int(np.ceil(alpha * len(x) - 1e-9)) - 1
    return float(x[k]), float(x[x >= x[k]].mean())


def parametric(w, mu, S, alpha):
    m, s, z = -w @ mu, np.sqrt(w @ S @ w), norm.ppf(alpha)
    return float(m + s * z), float(m + s * norm.pdf(z) / (1 - alpha))


def component_var(w, S, alpha):
    return norm.ppf(alpha) * w * (S @ w) / np.sqrt(w @ S @ w)


def kupiec(breaches, n, alpha):
    p, k = 1 - alpha, breaches; f = k / n
    ll = lambda q: (k * np.log(q) if k else 0) + ((n - k) * np.log(1 - q) if k < n else 0)
    return float(chi2.sf(2 * (ll(f) - ll(p)), 1))
