"""Run in this folder:  pytest -x     (add  -k covariance  for the first stage only)"""
from portfolio_builder import *


# ---- Covariance: Keep the variances, shrink the correlations.
import numpy as np
R = np.random.default_rng(0).normal(size=(200, 4)) @ np.linalg.cholesky(.5*np.eye(4) + .5).T
def test_covariance_limits():
    "No shrinkage is the sample covariance, full shrinkage is diagonal"
    assert np.allclose(shrink(R, 0), np.cov(R.T)) and np.allclose(shrink(R, 1), np.diag(R.var(0, ddof=1)))
def test_covariance_invertible():
    "Repairs a singular matrix"
    X = np.random.default_rng(1).normal(size=(5, 10)); assert np.linalg.matrix_rank(shrink(X, 0)) < 10 and np.linalg.eigvalsh(shrink(X, .3)).min() > 1e-6


# ---- Optimiser: The solution must satisfy the KKT conditions, not only look sensible.
import numpy as np
def kkt(S):
    w = min_variance_long_only(S); g = S@w; m = w@g; assert abs(w.sum()-1) < 1e-9 and w.min() >= -1e-12; assert (g >= m - 1e-7*m).all() and np.allclose(g[w > 1e-6], m, rtol=1e-5), "an asset with a lower marginal risk was left out"
def test_optimiser_interior():
    "Uncorrelated assets: weights proportional to 1/variance"
    assert np.allclose(min_variance_long_only(np.diag([.01, .04, .04])), [2/3, 1/6, 1/6], atol=1e-6)
def test_optimiser_corner():
    "Leaves out an asset that does not help"
    S = np.array([[.01, .018], [.018, .04]]); assert np.allclose(min_variance_long_only(S), [1, 0], atol=1e-8)
def test_optimiser_kkt():
    "Optimality on random matrices"
    rng = np.random.default_rng(0)
    for _ in range(5): A = rng.normal(size=(30, 12)); kkt(A.T@A/30)


# ---- Risk shares: Where does the risk sit?
import numpy as np
def test_risk_shares_sum():
    "Shares sum to one, equal for equal assets"
    S = .01*(.5*np.eye(3) + .5); assert np.allclose(risk_shares(np.full(3, 1/3), S), 1/3)
def test_risk_shares_hedge():
    "A hedge has a negative share"
    S = np.array([[.04, -.03], [-.03, .04]]); s = risk_shares(np.array([.8, .2]), S); assert abs(s.sum()-1) < 1e-12 and s[1] < 0


# ---- Walk forward: No look-ahead, drift and costs.
import numpy as np
def test_walk_forward_no_peek():
    "The rule sees only the past"
    seen = []; R = np.arange(12.).reshape(6, 2)/100; walk_forward(R, 3, lambda X: seen.append(X[-1, 0]) or np.array([.5, .5]), 0); assert np.allclose(seen, [.04, .06, .08]), seen
def test_walk_forward_drift_cost():
    "Turnover is measured against drifted weights"
    R = np.array([[0, 0], [.1, -.1], [0, 0]]); r = walk_forward(R, 1, lambda X: np.array([.5, .5]), .01); assert np.allclose(r, [0, -.01*.1]), r
def test_walk_forward_buy_and_hold():
    "A single asset needs no trading"
    R = np.array([[.1], [.2], [.3]]); assert np.allclose(walk_forward(R, 1, lambda X: np.array([1.]), .05), [.2, .3])
