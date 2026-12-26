"""filtration: the reference library behind the lessons, laboratories and case studies.

Conventions, used everywhere:
  rates and dividend yields are continuously compounded and annual
  volatility is annual, time is in years, 252 trading days a year
  vega is per 1.00 of volatility, theta is per year, rho is per 1.00 of rate
  VaR and ES are positive numbers: a loss of 2% is 0.02
Every public function is covered by tests/test_quant.py.
"""
from dataclasses import dataclass
import io, os
import numpy as np
from scipy import optimize, stats
from scipy.special import ndtr, ndtri

TRADING_DAYS = 252
DATA_DIR = os.environ.get("FILTRATION_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))


def load(name):
    """Read one of the bundled datasets as a DataFrame. See the Data page for provenance."""
    import pandas as pd
    path = os.path.join(DATA_DIR, name + ".csv")
    if not os.path.exists(path):
        have = sorted(f[:-4] for f in os.listdir(DATA_DIR) if f.endswith(".csv"))
        raise FileNotFoundError(f"The dataset {name!r} may not be redistributed, so it is not included in the published version. Import the data pack from your desktop copy on the Data page." if name in ("spx_vix", "equities", "treasury_par", "spy_options") else f"there is no dataset called {name!r}. Available: {', '.join(have)}. Add your own on the Data page.")
    df = pd.read_csv(path)
    if "date" in df.columns:
        df = df.set_index(pd.to_datetime(df.pop("date")))
    elif "month" in df.columns:
        df = df.set_index(pd.PeriodIndex(df.pop("month"), freq="M"))
    return df


# ---------------------------------------------------------------- Black-Scholes-Merton
def d1_d2(S, K, T, r, sigma, q=0.0):
    S, K, T, sigma = (np.asarray(x, float) for x in (S, K, T, sigma))
    vol = sigma * np.sqrt(T)
    with np.errstate(divide="ignore", invalid="ignore"):
        d1 = (np.log(S / K) + (r - q + 0.5 * sigma**2) * T) / vol
    return d1, d1 - vol


def bs_price(S, K, T, r, sigma, kind="call", q=0.0):
    """European option price. Returns the discounted forward intrinsic value when sigma*sqrt(T) is 0."""
    w = 1.0 if kind == "call" else -1.0
    S, K, T, sigma = np.broadcast_arrays(*(np.asarray(x, float) for x in (S, K, T, sigma)))
    d1, d2 = d1_d2(S, K, T, r, sigma, q)
    fwd, pv = S * np.exp(-q * T), K * np.exp(-r * T)
    price = w * (fwd * ndtr(w * d1) - pv * ndtr(w * d2))
    out = np.where(sigma * np.sqrt(T) > 0, price, np.maximum(w * (fwd - pv), 0.0))
    return float(out) if out.ndim == 0 else out


def bs_greeks(S, K, T, r, sigma, kind="call", q=0.0):
    w = 1.0 if kind == "call" else -1.0
    d1, d2 = d1_d2(S, K, T, r, sigma, q)
    phi = np.exp(-0.5 * d1**2) / np.sqrt(2 * np.pi)
    eq, er = np.exp(-q * T), np.exp(-r * T)
    return {
        "delta": w * eq * ndtr(w * d1),
        "gamma": eq * phi / (S * sigma * np.sqrt(T)),
        "vega": S * eq * phi * np.sqrt(T),
        "theta": -S * eq * phi * sigma / (2 * np.sqrt(T)) - w * r * K * er * ndtr(w * d2) + w * q * S * eq * ndtr(w * d1),
        "rho": w * K * T * er * ndtr(w * d2),
    }


def implied_vol(price, S, K, T, r, kind="call", q=0.0, lo=1e-6, hi=5.0):
    """Invert Black-Scholes by Brent's method. Returns nan when the price violates no-arbitrage bounds."""
    f = lambda s: bs_price(S, K, T, r, s, kind, q) - price
    if not np.isfinite(price) or f(lo) > 0 or f(hi) < 0:
        return np.nan
    return optimize.brentq(f, lo, hi, xtol=1e-12)


# ---------------------------------------------------------------- simulation
def brownian_paths(n_paths, n_steps, T, seed=0):
    rng = np.random.default_rng(seed)
    dW = rng.standard_normal((n_paths, n_steps)) * np.sqrt(T / n_steps)
    return np.hstack([np.zeros((n_paths, 1)), np.cumsum(dW, axis=1)])


def gbm_paths(S0, mu, sigma, T, n_steps, n_paths, seed=0):
    """Exact GBM sampling on a grid: no discretisation bias at any step size."""
    W = brownian_paths(n_paths, n_steps, T, seed)
    t = np.linspace(0, T, n_steps + 1)
    return S0 * np.exp((mu - 0.5 * sigma**2) * t + sigma * W)


@dataclass
class MCResult:
    price: float
    stderr: float
    n: int

    @property
    def ci95(self):
        return self.price - 1.96 * self.stderr, self.price + 1.96 * self.stderr


def mc_european(S, K, T, r, sigma, n=100_000, kind="call", q=0.0, method="plain", seed=0):
    """method: plain | antithetic | control. n counts terminal prices, so methods cost the same."""
    rng = np.random.default_rng(seed)
    w = 1.0 if kind == "call" else -1.0
    disc = np.exp(-r * T)
    term = lambda z: S * np.exp((r - q - 0.5 * sigma**2) * T + sigma * np.sqrt(T) * z)
    pay = lambda s: disc * np.maximum(w * (s - K), 0.0)
    if method == "antithetic":
        z = rng.standard_normal(n // 2)
        y = 0.5 * (pay(term(z)) + pay(term(-z)))
    else:
        s = term(rng.standard_normal(n))
        y = pay(s)
        if method == "control":
            c = disc * s
            beta = np.cov(y, c)[0, 1] / c.var(ddof=1)
            y = y - beta * (c - S * np.exp(-q * T))
    return MCResult(float(y.mean()), float(y.std(ddof=1) / np.sqrt(len(y))), n)


# ---------------------------------------------------------------- lattices and PDE
def crr_price(S, K, T, r, sigma, n, kind="call", american=False, q=0.0):
    """Cox-Ross-Rubinstein binomial tree."""
    w = 1.0 if kind == "call" else -1.0
    dt = T / n
    u = np.exp(sigma * np.sqrt(dt)); d = 1 / u
    p = (np.exp((r - q) * dt) - d) / (u - d)
    if not 0 < p < 1:
        raise ValueError(f"risk-neutral probability {p:.3f} is outside (0,1): use more steps")
    disc = np.exp(-r * dt)
    s = S * u ** np.arange(n, -n - 1, -2.0)
    v = np.maximum(w * (s - K), 0.0)
    for i in range(n - 1, -1, -1):
        v = disc * (p * v[:-1] + (1 - p) * v[1:])
        if american:
            s = S * u ** np.arange(i, -i - 1, -2.0)
            v = np.maximum(v, w * (s - K))
    return float(v[0])


def fd_price(S, K, T, r, sigma, kind="call", q=0.0, american=False, m=400, n=400, width=5.0):
    """Crank-Nicolson on log-price with two fully implicit start-up steps. American by projection each step."""
    from scipy.linalg import solve_banded
    w = 1.0 if kind == "call" else -1.0
    L = width * sigma * np.sqrt(T) + abs(np.log(S / K))
    x = np.linspace(np.log(S) - L, np.log(S) + L, 2 * (m // 2) + 1)
    dx, dt, s = x[1] - x[0], T / n, np.exp(x)
    payoff = np.maximum(w * (s - K), 0.0); v = payoff.copy()
    a = 0.5 * sigma**2 / dx**2; b = (r - q - 0.5 * sigma**2) / (2 * dx)
    lo, di, up = a - b, -2 * a - r, a + b
    for j in range(n):
        th = 1.0 if j < 2 else 0.5
        tau = (j + 1) * dt
        rhs = v.copy()
        rhs[1:-1] += (1 - th) * dt * (lo * v[:-2] + di * v[1:-1] + up * v[2:])
        edge = lambda sp: max(w * (sp * np.exp(-q * tau) - K * np.exp(-r * tau)), 0.0)
        rhs[0], rhs[-1] = edge(s[0]), edge(s[-1])
        ab = np.zeros((3, len(x))); ab[1] = 1 - th * dt * di
        ab[0, 2:], ab[2, :-2] = -th * dt * up, -th * dt * lo
        ab[1, 0] = ab[1, -1] = 1.0; ab[0, 1] = ab[2, -2] = 0.0
        v = solve_banded((1, 1), ab, rhs)
        if american:
            v = np.maximum(v, payoff)
    return float(np.interp(np.log(S), x, v))


# ---------------------------------------------------------------- stochastic volatility
def heston_cf(u, T, kappa, theta, xi, rho, v0):
    """Characteristic function of log(S_T/F), in the numerically stable 'little trap' form."""
    iu = 1j * u
    d = np.sqrt((rho * xi * iu - kappa) ** 2 + xi**2 * (iu + u**2))
    g = (kappa - rho * xi * iu - d) / (kappa - rho * xi * iu + d)
    e = np.exp(-d * T)
    C = kappa * theta / xi**2 * ((kappa - rho * xi * iu - d) * T - 2 * np.log((1 - g * e) / (1 - g)))
    D = (kappa - rho * xi * iu - d) / xi**2 * (1 - e) / (1 - g * e)
    return np.exp(C + D * v0)


def heston_call(S, K, T, r, kappa, theta, xi, rho, v0, q=0.0, umax=200.0, n=4000):
    """Lewis (2001) single-integral formula, Simpson's rule."""
    F = S * np.exp((r - q) * T)
    u = np.linspace(0, umax, n + 1)
    k = np.log(F / np.asarray(K, float))
    cf = heston_cf(u - 0.5j, T, kappa, theta, xi, rho, v0)
    f = np.real(np.exp(1j * np.multiply.outer(k, u)) * cf) / (u**2 + 0.25)
    wts = np.ones(n + 1); wts[1:-1:2] = 4; wts[2:-1:2] = 2
    integral = (f * wts).sum(-1) * (u[1] - u[0]) / 3
    return np.exp(-r * T) * (F - np.sqrt(F * np.asarray(K, float)) / np.pi * integral)


def sabr_vol(F, K, T, alpha, beta, rho, nu):
    """Hagan et al. (2002) lognormal implied-volatility expansion. An approximation, not an exact solution."""
    F, K = float(F), np.asarray(K, float)
    lk, fk = np.log(F / K), (F * K) ** ((1 - beta) / 2)
    z = nu / alpha * fk * lk
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.log((np.sqrt(1 - 2 * rho * z + z**2) + z - rho) / (1 - rho))
        zx = np.where(np.abs(z) < 1e-7, 1 - 0.5 * rho * z, z / x)
    den = fk * (1 + (1 - beta) ** 2 / 24 * lk**2 + (1 - beta) ** 4 / 1920 * lk**4)
    corr = 1 + ((1 - beta) ** 2 / 24 * alpha**2 / fk**2 + rho * beta * nu * alpha / (4 * fk) + (2 - 3 * rho**2) / 24 * nu**2) * T
    return alpha / den * zx * corr


# ---------------------------------------------------------------- volatility from returns
def ewma_var(r, lam=0.94):
    """One-step-ahead EWMA variance: h[t] uses returns up to t-1 only."""
    r = np.asarray(r, float); h = np.empty(len(r)); h[0] = r.var()
    for t in range(1, len(r)):
        h[t] = lam * h[t - 1] + (1 - lam) * r[t - 1] ** 2
    return h


def garch_filter(params, r):
    """h[t] is the variance of r[t] conditional on returns up to t-1. params = omega, alpha, beta."""
    w, a, b = params
    r = np.asarray(r, float); h = np.empty(len(r)); h[0] = r.var()
    for t in range(1, len(r)):
        h[t] = w + a * r[t - 1] ** 2 + b * h[t - 1]
    return h


def garch_fit(r):
    """Gaussian quasi-maximum likelihood for GARCH(1,1) on demeaned returns, with variance scaling for conditioning."""
    x = np.asarray(r, float); x = x - x.mean(); s = x.std(); y = x / s

    def nll(p):
        if p[0] <= 0 or p[1] < 0 or p[2] < 0 or p[1] + p[2] >= 0.9999:
            return 1e10
        h = garch_filter(p, y)
        return 0.5 * np.sum(np.log(2 * np.pi * h) + y**2 / h)

    best = min((optimize.minimize(nll, x0, method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-7, maxiter=2000))
                for x0 in ([0.05, 0.08, 0.87], [0.02, 0.12, 0.85])), key=lambda o: o.fun)
    w, a, b = best.x
    return {"omega": w * s**2, "alpha": a, "beta": b, "persistence": a + b,
            "long_run_vol": np.sqrt(w * s**2 / (1 - a - b) * TRADING_DAYS), "loglik": -best.fun - len(y) * np.log(s)}


# ---------------------------------------------------------------- portfolios and risk
def frontier_weights(mu, cov, target, long_only=False):
    """Minimum-variance weights for a target return, fully invested."""
    mu, cov = np.asarray(mu, float), np.asarray(cov, float); n = len(mu)
    if not long_only:
        A = np.block([[2 * cov, mu[:, None], np.ones((n, 1))], [mu[None], np.zeros((1, 2))], [np.ones((1, n)), np.zeros((1, 2))]])
        return np.linalg.solve(A, np.r_[np.zeros(n), target, 1.0])[:n]
    s = 1 / np.trace(cov) * n
    res = optimize.minimize(lambda w: s * w @ cov @ w, np.full(n, 1 / n), jac=lambda w: 2 * s * cov @ w, method="SLSQP", bounds=[(0, 1)] * n,
                            constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}, {"type": "eq", "fun": lambda w: w @ mu - target}],
                            options=dict(ftol=1e-12, maxiter=500))
    return res.x if res.success else np.full(n, np.nan)


def min_variance(cov):
    x = np.linalg.solve(cov, np.ones(len(cov))); return x / x.sum()


def tangency(mu, cov, rf):
    x = np.linalg.solve(cov, np.asarray(mu) - rf); return x / x.sum()


def risk_contributions(w, cov):
    """Euler decomposition: the contributions sum to portfolio volatility."""
    w = np.asarray(w, float); vol = np.sqrt(w @ cov @ w); return w * (cov @ w) / vol


def var_es(returns, alpha=0.99, method="historical", n=100_000, df=5, seed=0):
    """(VaR, ES) as positive losses. ES is the mean loss beyond the VaR quantile."""
    r = np.asarray(returns, float); m, s = r.mean(), r.std(ddof=1)
    if method == "normal":
        z = ndtri(alpha); return s * z - m, s * np.exp(-z**2 / 2) / np.sqrt(2 * np.pi) / (1 - alpha) - m
    if method == "student":
        r = m + s * np.sqrt((df - 2) / df) * np.random.default_rng(seed).standard_t(df, n)
    loss = -r; v = np.quantile(loss, alpha)
    return float(v), float(loss[loss >= v].mean())


def kupiec(breaches, n, alpha=0.99):
    """Likelihood-ratio test that the breach rate equals 1-alpha. Returns (LR, p-value)."""
    p, x = 1 - alpha, breaches
    ll = lambda q: (x * np.log(q) if x else 0) + ((n - x) * np.log(1 - q) if n - x else 0)
    lr = -2 * (ll(p) - ll(x / n)); return float(lr), float(stats.chi2.sf(lr, 1))


# ---------------------------------------------------------------- fixed income
def bond_price(face, coupon, y, T, freq=2):
    """Price from a yield compounded freq times a year. T*freq must be a whole number."""
    n = int(round(T * freq)); k = np.arange(1, n + 1)
    cf = np.full(n, face * coupon / freq); cf[-1] += face
    return float((cf * (1 + y / freq) ** -k).sum())


def bond_risk(face, coupon, y, T, freq=2):
    """Macaulay and modified duration, and convexity, in years."""
    n = int(round(T * freq)); k = np.arange(1, n + 1); t = k / freq
    cf = np.full(n, face * coupon / freq); cf[-1] += face
    pv = cf * (1 + y / freq) ** -k; P = pv.sum(); mac = (t * pv).sum() / P
    conv = (pv * k * (k + 1)).sum() / (P * freq**2 * (1 + y / freq) ** 2)
    return {"price": float(P), "macaulay": float(mac), "modified": float(mac / (1 + y / freq)), "convexity": float(conv)}


def bond_yield(price, face, coupon, T, freq=2):
    return optimize.brentq(lambda y: bond_price(face, coupon, y, T, freq) - price, -0.5, 2.0, xtol=1e-13)


def bootstrap_par(tenors, par, freq=2):
    """Zero curve from par yields (decimals), linearly interpolated to coupon dates.
    Returns (times, discount factors, continuously compounded zero rates)."""
    tmax = max(tenors); t = np.arange(1, int(round(tmax * freq)) + 1) / freq
    c = np.interp(t, tenors, par); df = np.empty(len(t))
    for i, ci in enumerate(c):
        df[i] = (1 - ci / freq * df[:i].sum()) / (1 + ci / freq)
    return t, df, -np.log(df) / t


def nelson_siegel(t, b0, b1, b2, tau):
    x = np.asarray(t, float) / tau; f = (1 - np.exp(-x)) / x
    return b0 + b1 * f + b2 * (f - np.exp(-x))


def vasicek_zcb(r0, a, b, sigma, T):
    """Zero-coupon bond price for dr = a(b - r)dt + sigma dW under the pricing measure."""
    B = (1 - np.exp(-a * T)) / a
    return np.exp((B - T) * (b - sigma**2 / (2 * a**2)) - sigma**2 * B**2 / (4 * a) - B * r0)


# ---------------------------------------------------------------- econometrics
def ols(y, X, lags=0, names=None):
    """OLS with an intercept. lags>0 gives Newey-West (Bartlett kernel, no small-sample correction)."""
    y = np.asarray(y, float); X = np.asarray(X, float); X = X[:, None] if X.ndim == 1 else X
    Z = np.column_stack([np.ones(len(y)), X]); n, k = Z.shape
    XtXi = np.linalg.inv(Z.T @ Z); b = XtXi @ Z.T @ y; e = y - Z @ b
    if lags:
        g = Z * e[:, None]; S = g.T @ g
        for L in range(1, lags + 1):
            G = g[L:].T @ g[:-L]; S += (1 - L / (lags + 1)) * (G + G.T)
        V = XtXi @ S @ XtXi
    else:
        V = XtXi * (e @ e) / (n - k)
    se = np.sqrt(np.diag(V))
    return {"names": ["const"] + list(names or [f"x{i+1}" for i in range(k - 1)]), "beta": b, "se": se, "t": b / se,
            "r2": 1 - e @ e / ((y - y.mean()) @ (y - y.mean())), "resid": e, "n": n}


def autocorr(x, nlags=20):
    x = np.asarray(x, float) - np.mean(x); d = x @ x
    return np.array([1.0] + [x[k:] @ x[:-k] / d for k in range(1, nlags + 1)])


def ljung_box(x, lags=10):
    n = len(x); rho = autocorr(x, lags)[1:]
    q = n * (n + 2) * np.sum(rho**2 / (n - np.arange(1, lags + 1)))
    return float(q), float(stats.chi2.sf(q, lags))
