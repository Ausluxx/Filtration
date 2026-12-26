"""tree_pricer.py: lattice prices for European and American options."""
import numpy as np


def _payoff(s, K, kind):
    return np.maximum(s - K, 0) if kind == "call" else np.maximum(K - s, 0)


def binomial(S, K, T, r, v, n, kind="put", american=False, q=0.0):
    dt = T / n; u = np.exp(v * np.sqrt(dt)); p = (np.exp((r - q) * dt) - 1 / u) / (u - 1 / u); D = np.exp(-r * dt)
    s = S * u ** np.arange(-n, n + 1, 2.0)
    V = _payoff(s, K, kind)
    for i in range(n - 1, -1, -1):
        V = D * (p * V[1:] + (1 - p) * V[:-1])
        if american:
            V = np.maximum(V, _payoff(S * u ** np.arange(-i, i + 1, 2.0), K, kind))
    return float(V[0])


def trinomial(S, K, T, r, v, n, kind="put", american=False, q=0.0):
    dt = T / n; u = np.exp(v * np.sqrt(2 * dt)); D = np.exp(-r * dt)
    a, b, c = np.exp((r - q) * dt / 2), np.exp(-v * np.sqrt(dt / 2)), np.exp(v * np.sqrt(dt / 2))
    pu, pd = ((a - b) / (c - b))**2, ((c - a) / (c - b))**2; pm = 1 - pu - pd
    V = _payoff(S * u ** np.arange(-n, n + 1.0), K, kind)
    for i in range(n - 1, -1, -1):
        V = D * (pu * V[2:] + pm * V[1:-1] + pd * V[:-2])
        if american:
            V = np.maximum(V, _payoff(S * u ** np.arange(-i, i + 1.0), K, kind))
    return float(V[0])


def boundary(K, T, r, v, n, q=0.0):
    dt = T / n; u = np.exp(v * np.sqrt(dt)); p = (np.exp((r - q) * dt) - 1 / u) / (u - 1 / u); D = np.exp(-r * dt)
    s = K * u ** np.arange(-n, n + 1, 2.0)
    V = np.maximum(K - s, 0); out = np.full(n + 1, np.nan)
    if (s < K).any(): out[n] = s[s < K].max()
    for i in range(n - 1, -1, -1):
        s = K * u ** np.arange(-i, i + 1, 2.0)
        hold = D * (p * V[1:] + (1 - p) * V[:-1]); ex = K - s
        e = ex > np.maximum(hold, 0)
        if e.any(): out[i] = s[e].max()
        V = np.maximum(hold, ex)
    return out
