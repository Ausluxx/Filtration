"""Writes tests/fixtures.json from the tested Python library, for tests/test_js.mjs. Uses only simulated and open data."""
import json, os, sys
import numpy as np, scipy.stats as st, cvxpy as cp
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "..", "app", "py"))
import filtration as f
X = {}
x = np.r_[np.linspace(-9, 9, 73)]; X["Phi"] = [x.tolist(), st.norm.cdf(x).tolist()]
p = np.r_[1e-10, 1e-4, .01, .2, .5, .77, .999, 1 - 1e-8]; X["PhiInv"] = [p.tolist(), st.norm.ppf(p).tolist()]
G = [(100, K, T, r, v, k, q) for K in (70, 100, 140) for T in (.05, 1, 5) for r in (0, .07) for v in (.08, .6) for k in ("call", "put") for q in (0, .03)]
X["bs"] = [[*a, float(f.bs_price(a[0], a[1], a[2], a[3], a[4], a[5], a[6])), {k: float(v) for k, v in f.bs_greeks(*a[:5], a[5], a[6]).items()}] for a in G]
X["crr"] = [[K, n, k, am, f.crr_price(100, K, 1, .05, .25, n, k, am, .02)] for K in (90, 105) for n in (3, 150) for k in ("call", "put") for am in (False, True)]
hp = dict(kappa=1.5, theta=.04, xi=.5, rho=-.7, v0=.05); X["heston"] = [hp, [[T, [70, 90, 100, 115, 140], f.heston_call(100, np.array([70, 90, 100, 115, 140.]), T, .03, q=.01, **hp).tolist()] for T in (.25, 1, 3)]]
rng = np.random.default_rng(12); r = np.empty(1500); h = 1e-4
for i in range(1500): r[i] = np.sqrt(h) * rng.standard_normal(); h = 2.5e-6 + .12 * r[i] ** 2 + .855 * h
g = f.garch_fit(r); X["garch"] = [r.tolist(), {k: float(v) for k, v in g.items()}]
R = f.load("french_monthly")["1987-04":][["NoDur", "Manuf", "Enrgy", "BusEq", "Utils", "Shops", "Hlth", "Money"]]; mu, C = R.mean().values * 12, R.cov().values * 12; Q = []; m1, m2 = float(np.quantile(mu, .7)), float(np.quantile(mu, .5))
for lo, hi, t in [(0, 1, m1), (0, .25, m2), (-1, 1, m1 + .02), (0, 1, None), (0, .2, None)]:
    w = cp.Variable(8); cons = [cp.sum(w) == 1, w >= lo, w <= hi] + ([mu @ w == t] if t else []); cp.Problem(cp.Minimize(cp.quad_form(w, cp.psd_wrap(C))), cons).solve(solver=cp.CLARABEL); Q.append([lo, hi, t, w.value.tolist()])
X["qp"] = [mu.tolist(), C.tolist(), Q, f.tangency(mu, C, .04).tolist()]
X["var"] = [r.tolist()[:800], {m: f.var_es(r[:800], .99, m) for m in ("historical", "normal")}]
X["bond"] = [[c, y, T, f.bond_risk(100, c, y, T)] for c in (0, .06) for y in (.02, .09) for T in (2, 30)]
ten = [1/12, 1/6, .25, .5, 1, 2, 3, 5, 7, 10, 20, 30]; par = [.0372, .0374, .0371, .0365, .0359, .0362, .0369, .0384, .0401, .0425, .0482, .0478]; t, d, z = f.bootstrap_par(ten, par); X["curve"] = [ten, par, d.tolist(), z.tolist()]
X["vasicek"] = [[T, f.vasicek_zcb(.03, .4, .05, .02, T)] for T in (1, 10, 30)]; X["ns"] = [[T, float(f.nelson_siegel(T, .05, -.02, .01, 2))] for T in (.5, 5, 30)]
json.dump(X, open(os.path.join(here, "fixtures.json"), "w"), default=float)
