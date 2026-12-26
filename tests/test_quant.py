"""Validates app/py/filtration.py against independent implementations and known mathematical properties."""
import os, sys, warnings
import numpy as np, pytest, scipy.integrate as si
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "py"))
import filtration as f
import QuantLib as ql

GRID = [(S, K, T, r, s, q, k) for S in (80, 100, 125) for K in (90, 100, 110) for T in (0.1, 1, 3)
        for r in (0.0, 0.05) for s in (0.1, 0.35) for q in (0.0, 0.03) for k in ("call", "put")]


def ql_option(S, K, T, r, s, q, kind, engine="analytic", american=False, **kw):
    today = ql.Date(1, 1, 2026); ql.Settings.instance().evaluationDate = today
    dc = ql.Actual365Fixed(); mat = today + int(round(T * 365)); T = (mat - today) / 365
    flat = lambda x: ql.YieldTermStructureHandle(ql.FlatForward(today, x, dc))
    vol = ql.BlackVolTermStructureHandle(ql.BlackConstantVol(today, ql.NullCalendar(), s, dc))
    pr = ql.BlackScholesMertonProcess(ql.QuoteHandle(ql.SimpleQuote(S)), flat(q), flat(r), vol)
    ex = ql.AmericanExercise(today, mat) if american else ql.EuropeanExercise(mat)
    o = ql.VanillaOption(ql.PlainVanillaPayoff(ql.Option.Call if kind == "call" else ql.Option.Put, K), ex)
    o.setPricingEngine(ql.AnalyticEuropeanEngine(pr) if engine == "analytic" else
                       ql.BinomialVanillaEngine(pr, "crr", kw["n"]) if engine == "crr" else ql.FdBlackScholesVanillaEngine(pr, 800, 800))
    return o, T


# ---- Black-Scholes
@pytest.mark.parametrize("a", GRID)
def test_bs_price_and_greeks_match_quantlib(a):
    S, K, T, r, s, q, k = a; o, T = ql_option(*a)
    assert f.bs_price(S, K, T, r, s, k, q) == pytest.approx(o.NPV(), abs=1e-9)
    g = f.bs_greeks(S, K, T, r, s, k, q)
    for name in ("delta", "gamma", "vega", "theta", "rho"):
        assert g[name] == pytest.approx(getattr(o, name)(), abs=1e-7), name


def test_bs_published_value():  # Hull, Options, Futures and Other Derivatives: S=42 K=40 r=10% sigma=20% T=0.5
    assert round(f.bs_price(42, 40, .5, .1, .2), 2) == 4.76 and round(f.bs_price(42, 40, .5, .1, .2, "put"), 2) == 0.81


def test_put_call_parity_and_bounds():
    for S, K, T, r, s, q, _ in GRID:
        c, p = f.bs_price(S, K, T, r, s, "call", q), f.bs_price(S, K, T, r, s, "put", q)
        F, D = S * np.exp(-q * T), K * np.exp(-r * T)
        assert c - p == pytest.approx(F - D, abs=1e-10)
        assert max(F - D, 0) - 1e-12 <= c <= F and max(D - F, 0) - 1e-12 <= p <= D


def test_bs_limits():
    assert f.bs_price(100, 90, 1, .05, 0) == pytest.approx(100 - 90 * np.exp(-.05))
    assert f.bs_price(100, 90, 0, .05, .2) == pytest.approx(10)
    assert f.bs_price(100, 90, 1, .05, 50) == pytest.approx(100)
    assert f.bs_price(1e-8, 90, 1, .05, .2) == pytest.approx(0, abs=1e-12)


def test_bs_price_solves_the_pde():
    S, K, T, r, s = 105., 100., .75, .04, .22; g = f.bs_greeks(S, K, T, r, s)
    assert g["theta"] + .5 * s**2 * S**2 * g["gamma"] + r * S * g["delta"] - r * f.bs_price(S, K, T, r, s) == pytest.approx(0, abs=1e-11)


def test_bs_equals_numerical_expectation():
    S, K, T, r, s = 100., 105., .5, .03, .25
    pay = lambda z: max(S * np.exp((r - s * s / 2) * T + s * np.sqrt(T) * z) - K, 0) * np.exp(-z * z / 2) / np.sqrt(2 * np.pi)
    zk = (np.log(K / S) - (r - s * s / 2) * T) / (s * np.sqrt(T))
    assert np.exp(-r * T) * si.quad(pay, zk, 12, epsabs=1e-13)[0] == pytest.approx(f.bs_price(S, K, T, r, s), abs=1e-9)


def test_implied_vol_round_trip_and_rejection():
    for s in (.05, .2, .8):
        for K in (80, 100, 130):
            for k in ("call", "put"):
                p = f.bs_price(100, K, .5, .03, s, k)
                if p - max((1 if k == "call" else -1) * (100 - K * np.exp(-.015)), 0) > 1e-6:
                    assert f.implied_vol(p, 100, K, .5, .03, k) == pytest.approx(s, abs=1e-6)
    assert np.isnan(f.implied_vol(1.0, 100, 80, .5, .03)) and np.isnan(f.implied_vol(101, 100, 80, .5, .03))


# ---- simulation
def test_brownian_moments_and_quadratic_variation():
    W = f.brownian_paths(40000, 50, 2.0, 1); t = np.linspace(0, 2, 51)
    assert np.abs(W.mean(0)).max() < 4 * np.sqrt(2 / 40000)
    assert np.allclose(W.var(0)[1:], t[1:], rtol=.04)
    assert np.cov(W[:, 10], W[:, 40])[0, 1] == pytest.approx(t[10], rel=.05)
    fine = f.brownian_paths(20, 100000, 2.0, 2); assert np.allclose((np.diff(fine) ** 2).sum(1), 2.0, atol=.04)


def test_gbm_is_a_martingale_after_discounting():
    X = f.gbm_paths(100, .05, .3, 1, 12, 200000, 3); disc = np.exp(-.05 * np.linspace(0, 1, 13))
    se = (X * disc).std(0) / np.sqrt(len(X)); assert np.all(np.abs((X * disc).mean(0) - 100)[1:] < 4 * se[1:])


@pytest.mark.parametrize("m", ["plain", "antithetic", "control"])
def test_mc_unbiased_and_honest_stderr(m):
    true = f.bs_price(100, 105, 1, .05, .2); z = []
    for seed in range(200):
        e = f.mc_european(100, 105, 1, .05, .2, 4000, method=m, seed=seed); z.append((e.price - true) / e.stderr)
    assert abs(np.mean(z)) < 4 / np.sqrt(200) and .85 < np.std(z) < 1.15 and .90 <= np.mean(np.abs(z) < 1.96) <= .99


def test_mc_convergence_rate():
    n = np.array([1000, 4000, 16000, 64000]); true = f.bs_price(100, 105, 1, .05, .2)
    rmse = [np.sqrt(np.mean([(f.mc_european(100, 105, 1, .05, .2, k, seed=s).price - true) ** 2 for s in range(150)])) for k in n]
    assert np.polyfit(np.log(n), np.log(rmse), 1)[0] == pytest.approx(-.5, abs=.08)


# ---- trees and PDE
def crr_linearised(S, K, T, r, s, n, kind, am, q):
    """Tree with the first-order probability p = 1/2 + (r-q-s^2/2) sqrt(dt) / (2s), which is what QuantLib's 'crr' engine uses."""
    w = 1 if kind == "call" else -1; dt = T / n; dx = s * np.sqrt(dt); p = .5 + .5 * (r - q - s * s / 2) * dt / dx
    v = np.maximum(w * (S * np.exp(dx * np.arange(n, -n - 1, -2.)) - K), 0)
    for i in range(n - 1, -1, -1):
        v = np.exp(-r * dt) * (p * v[:-1] + (1 - p) * v[1:])
        if am: v = np.maximum(v, w * (S * np.exp(dx * np.arange(i, -i - 1, -2.)) - K))
    return v[0]


@pytest.mark.parametrize("kind,am", [("call", 0), ("put", 0), ("put", 1), ("call", 1)])
def test_crr_against_quantlib(kind, am):
    """QuantLib linearises p, we use the exact one-step martingale p. The two trees differ at O(1/n):
    we reproduce QuantLib exactly with its p, then check that our gap to it is small and shrinks like 1/n."""
    a = (100, 105, 1, .05, .25, .02, kind); gap = []
    for n in (200, 800):
        o, T = ql_option(*a, engine="crr", american=am, n=n); args = (100, 105, T, .05, .25, n, kind, am, .02)
        assert crr_linearised(*args) == pytest.approx(o.NPV(), abs=1e-8)
        gap.append(abs(f.crr_price(*args) - o.NPV()))
    assert gap[0] < 2e-4 and gap[1] < gap[0] / 2.5


def test_crr_converges_and_no_early_exercise_of_calls():
    bs = f.bs_price(100, 100, 1, .05, .2)
    assert abs(f.crr_price(100, 100, 1, .05, .2, 2000) - bs) < 1.2e-3
    assert f.crr_price(100, 100, 1, .05, .2, 300, american=True) == pytest.approx(f.crr_price(100, 100, 1, .05, .2, 300), abs=1e-12)
    assert f.crr_price(100, 100, 1, .05, .2, 300, "put", True) > f.crr_price(100, 100, 1, .05, .2, 300, "put")


@pytest.mark.parametrize("kind,am", [("call", 0), ("put", 0), ("put", 1)])
def test_fd_matches_quantlib(kind, am):
    a = (100, 105, 1, .05, .25, .0, kind); o, T = ql_option(*a, engine="fd" if am else "analytic", american=am)
    assert f.fd_price(100, 105, T, .05, .25, kind, american=am, m=800, n=800) == pytest.approx(o.NPV(), abs=3e-3)


# ---- stochastic volatility
def test_heston_matches_quantlib_and_degenerates():
    p = dict(kappa=1.5, theta=.04, xi=.5, rho=-.7, v0=.05)
    today = ql.Date(1, 1, 2026); ql.Settings.instance().evaluationDate = today; dc = ql.Actual365Fixed()
    fl = lambda x: ql.YieldTermStructureHandle(ql.FlatForward(today, x, dc))
    pr = ql.HestonProcess(fl(.03), fl(.01), ql.QuoteHandle(ql.SimpleQuote(100.)), p["v0"], p["kappa"], p["theta"], p["xi"], p["rho"])
    eng = ql.AnalyticHestonEngine(ql.HestonModel(pr), 192)
    for K in (70, 90, 100, 115, 140):
        for days in (91, 365, 1095):
            o = ql.VanillaOption(ql.PlainVanillaPayoff(ql.Option.Call, K), ql.EuropeanExercise(today + days)); o.setPricingEngine(eng)
            assert f.heston_call(100, K, days / 365, .03, q=.01, **p) == pytest.approx(o.NPV(), abs=2e-5)
    assert f.heston_call(100, 110, 1, .03, 2, .04, 1e-4, 0, .04) == pytest.approx(f.bs_price(100, 110, 1, .03, .2), abs=1e-5)


def test_sabr_matches_quantlib():
    for K in (.02, .03, .0400001, .06):
        assert f.sabr_vol(.04, K, 2., .06, .5, -.3, .4) == pytest.approx(ql.sabrVolatility(K, .04, 2., .06, .5, .4, -.3), abs=1e-9)
    assert f.sabr_vol(100, 100, 1, .2, 1, 0, 1e-9) == pytest.approx(.2, abs=1e-9)


# ---- volatility
@pytest.mark.skipif(not os.path.exists(os.path.join(f.DATA_DIR, "spx_vix.csv")), reason="needs the S&P 500 file, which the published repository leaves out")
def test_garch_matches_arch_package():
    from arch import arch_model
    r = np.log(f.load("spx_vix").spx).diff().dropna().values[-2500:]; r = r - r.mean()
    ours = f.garch_fit(r)
    ref = arch_model(r * 100, mean="Zero", vol="GARCH", p=1, q=1, rescale=False).fit(disp="off", backcast=(r * 100).var()).params
    assert ours["alpha"] == pytest.approx(ref["alpha[1]"], abs=.01) and ours["beta"] == pytest.approx(ref["beta[1]"], abs=.01)
    assert ours["omega"] * 1e4 == pytest.approx(ref["omega"], rel=.08)


def test_garch_recovers_simulated_parameters():
    rng = np.random.default_rng(5); w, a, b = 2e-6, .09, .89; n = 12000; r = np.empty(n); h = w / (1 - a - b)
    for t in range(n): r[t] = np.sqrt(h) * rng.standard_normal(); h = w + a * r[t] ** 2 + b * h
    g = f.garch_fit(r); assert g["alpha"] == pytest.approx(a, abs=.02) and g["beta"] == pytest.approx(b, abs=.025)


# ---- portfolios and risk
def test_frontier_properties():
    rng = np.random.default_rng(0); A = rng.normal(size=(6, 6)); cov = A @ A.T / 100 + np.eye(6) * .01; mu = rng.uniform(.03, .12, 6)
    w = f.frontier_weights(mu, cov, .08); assert w.sum() == pytest.approx(1) and w @ mu == pytest.approx(.08)
    t = f.tangency(mu, cov, .02); sr = lambda w: (w @ mu - .02) / np.sqrt(w @ cov @ w)
    if t.sum() > 0 and t @ mu > .02: assert all(sr(x / x.sum()) <= sr(t) + 1e-12 for x in rng.uniform(0, 1, (500, 6)))
    m = f.min_variance(cov); assert all(m @ cov @ m <= x @ cov @ x + 1e-14 for x in rng.dirichlet(np.ones(6), 500))
    import cvxpy as cp
    x = cp.Variable(6); cp.Problem(cp.Minimize(cp.quad_form(x, cp.psd_wrap(cov))), [cp.sum(x) == 1, x >= 0, mu @ x == .08]).solve()
    lo = f.frontier_weights(mu, cov, .08, True); assert lo.min() > -1e-9 and lo @ cov @ lo == pytest.approx(x.value @ cov @ x.value, rel=1e-5)
    assert f.risk_contributions(w, cov).sum() == pytest.approx(np.sqrt(w @ cov @ w))


def test_var_es():
    r = np.random.default_rng(1).normal(.0005, .01, 400000); v, e = f.var_es(r, .99); vn, en = f.var_es(r, .99, "normal")
    assert v == pytest.approx(.01 * 2.32635 - .0005, abs=2e-4) and vn == pytest.approx(v, abs=2e-4) and en == pytest.approx(e, abs=3e-4) and e > v
    lr, p = f.kupiec(10, 1000, .99); assert lr == pytest.approx(0, abs=1e-12) and f.kupiec(25, 1000, .99)[1] < .001
    assert np.isfinite(f.kupiec(0, 250, .99)[0])


# ---- fixed income
def test_bond_against_quantlib():
    r = f.bond_risk(100, .06, .05, 10); ir = ql.InterestRate(.05, ql.Thirty360(ql.Thirty360.BondBasis), ql.Compounded, ql.Semiannual)
    d = ql.Date(1, 1, 2026); ql.Settings.instance().evaluationDate = d
    b = ql.FixedRateBond(0, 100., ql.Schedule(d, ql.Date(1, 1, 2036), ql.Period(6, ql.Months), ql.NullCalendar(), ql.Unadjusted, ql.Unadjusted, ql.DateGeneration.Backward, False), [.06], ql.Thirty360(ql.Thirty360.BondBasis))
    assert r["price"] == pytest.approx(ql.BondFunctions.cleanPrice(b, ir, d), abs=1e-9)
    assert r["modified"] == pytest.approx(ql.BondFunctions.duration(b, ir, ql.Duration.Modified, d), abs=1e-9)
    assert r["convexity"] == pytest.approx(ql.BondFunctions.convexity(b, ir, d), abs=1e-8)
    assert f.bond_yield(r["price"], 100, .06, 10) == pytest.approx(.05, abs=1e-11) and f.bond_price(100, .05, .05, 7) == pytest.approx(100)


def test_bootstrap_reprices_par_bonds():
    ten = [.5, 1, 2, 5, 10, 30]; par = [.0466, .0477, .0485, .0486, .0504, .0543]; t, df, z = f.bootstrap_par(ten, par)
    for m in (2, 10, 30):
        n = int(m * 2); c = np.interp(m, ten, par); assert c / 2 * df[:n].sum() + df[n - 1] == pytest.approx(1, abs=1e-12)
    assert np.all(np.diff(df) < 0)


def test_vasicek_against_simulation():
    r0, a, b, s, T = .04, .5, .05, .015, 5.; rng = np.random.default_rng(2); n, m = 500, 40000; dt = T / n; r = np.full(m, r0); I = np.zeros(m)
    for _ in range(n):
        new = r * np.exp(-a * dt) + b * (1 - np.exp(-a * dt)) + s * np.sqrt((1 - np.exp(-2 * a * dt)) / (2 * a)) * rng.standard_normal(m); I += (r + new) / 2 * dt; r = new
    x = np.exp(-I); assert abs(x.mean() - f.vasicek_zcb(r0, a, b, s, T)) < 4 * x.std() / np.sqrt(m)


# ---- econometrics
def test_ols_matches_statsmodels():
    import statsmodels.api as sm; from statsmodels.stats.diagnostic import acorr_ljungbox
    d = f.load("french_monthly"); X = d[["MktRF", "SMB", "HML"]].values; y = (d.S1V5 - d.RF).values
    for L in (0, 6):
        o = f.ols(y, X, L); m = sm.OLS(y, sm.add_constant(X)).fit(**(dict(cov_type="HAC", cov_kwds=dict(maxlags=L)) if L else {}))
        assert np.allclose(o["beta"], m.params) and np.allclose(o["se"], m.bse) and o["r2"] == pytest.approx(m.rsquared)
    lb = acorr_ljungbox(y, lags=[10]); assert f.ljung_box(y, 10)[0] == pytest.approx(lb.lb_stat.iloc[0])
