---
title: Portfolios under estimation error
mins: 95
sum: What to do when the inputs are guesses. Shrinkage, Black-Litterman, constraints, risk parity, and an honest out-of-sample contest.
pre: portfolio-theory, factor-models
out: Quantify how estimation error destroys optimal portfolios; Apply shrinkage to covariances and returns; Combine views with an equilibrium starting point
read: jagannathan ~ Why imposing the "wrong" constraint can help. | skfolio ~ To repeat these experiments with proper cross-validation tools. | palomar ~ A complete modern treatment, free online.
---
## Problem | The optimiser that lost to doing nothing

DeMiguel, Garlappi and Uppal compared fourteen optimised strategies with the simplest rule there is, equal weights, on seven datasets in 2009. None of the fourteen was consistently better out of sample. They calculated that for 25 assets the sample-based optimum would need about 3,000 *months* of data to beat equal weights. That is 250 years.

Optimisation is not wrong. It answers the question "what is best if these numbers are true?" when they are not. The remedy is to tell the optimiser how little we know. Every method in this lesson does that in its own way.

## Mathematics | Error in, error out

If $\mu$ is estimated from $T$ periods and $\Sigma$ is known, the plug-in portfolio for risk aversion $\gamma$ has expected utility loss

$$\text{loss}\approx\frac{n}{2\gamma T}\quad\text{per period},$$

for $n$ assets. It grows with the number of assets and does not depend on how good the assets are.

:::def Shrinkage
Replace an unbiased, noisy estimate by a weighted average with a simple target:
$$\hat\Sigma_{sh}=(1-\delta)S+\delta F,\qquad\hat\mu_{sh}=(1-\delta)\bar r+\delta\,\mu_0\mathbf 1.$$
A little bias buys a large reduction in variance. In three or more dimensions the sample mean is *always* beaten by a shrunk one in total squared error: Stein's paradox (1956).
:::

:::def Black-Litterman
Start from the returns implied by the market portfolio, $\Pi=\gamma\Sigma w_M$, with uncertainty $\tau\Sigma$. Add views $P\mu=Q+\eta$, $\eta\sim\N(0,\Omega)$. The combined estimate is a precision-weighted average:
$$\hat\mu=\big[(\tau\Sigma)^{-1}+P^\top\Omega^{-1}P\big]^{-1}\big[(\tau\Sigma)^{-1}\Pi+P^\top\Omega^{-1}Q\big].$$
:::

Without views you hold the market. A view changes only what it speaks about and what is correlated with it.

## Derivation | Why shrinking works, and what constraints do

:::derive The best amount of shrinkage for a mean
-- Set up the errors
True means $\mu_i$ scatter around $\mu_0$ with variance $\omega^2$. Each sample mean has error variance $s^2/T$. Estimate $\hat\mu_i=(1-\delta)\bar r_i+\delta\mu_0$.
-- Expected squared error
$$\E(\hat\mu_i-\mu_i)^2=(1-\delta)^2\frac{s^2}T+\delta^2\omega^2.$$
-- Minimise over $\delta$
$$\delta^*=\frac{s^2/T}{s^2/T+\omega^2}.$$
-- Put in market numbers
$s=16\%$ a year and $T=10$ years give an error of $0.16^2/10=0.00256$, or 5.1% as a standard deviation. True expected returns of industries differ by perhaps $\omega=1.5\%$. Then $\delta^*=0.00256/(0.00256+0.000225)=0.92$. The best use of ten years of average returns is to ignore 92% of what they say.
:::

:::derive A no-short constraint is shrinkage in disguise
-- Take minimum variance with $w\ge0$ and look at the KKT conditions
$\Sigma w=\nu\mathbf 1+\eta$ with $\eta\ge0$ and $\eta_iw_i=0$.
-- Define a modified matrix
$\tilde\Sigma=\Sigma-\eta\mathbf 1^\top-\mathbf 1\eta^\top$.
-- Check that $w$ solves the unconstrained problem for $\tilde\Sigma$
$\tilde\Sigma w=\Sigma w-\eta(\mathbf 1^\top w)-\mathbf 1(\eta^\top w)=\Sigma w-\eta=\nu\mathbf 1$. ✓
-- Interpret (Jagannathan and Ma, 2003)
The constraint lowers the covariances of exactly those assets that the optimiser wants to sell short, which are those with *high* estimated covariances. High estimates are more likely to be errors. The constraint helps even though it is "wrong".
:::

## Worked example | One view by hand

Two assets, both with volatility 20% and correlation 0.5. The market holds 50/50, $\gamma=2.5$, $\tau=0.05$.

- Implied excess returns: $\Sigma w=0.04(0.5)+0.02(0.5)=0.03$ for each, times 2.5: 7.5% each.
- View: asset 1 will beat asset 2 by 4%, with standard error 3%: $P=(1,-1)$, $Q=0.04$, $\Omega=0.0009$.
- Prior uncertainty of the difference: $\tau P\Sigma P^\top=0.05(0.04)=0.002$.
- Weight on the view: $0.002/(0.002+0.0009)=0.69$. New difference: $0.69\times4\%=2.76\%$.
- By symmetry, returns become 8.88% and 6.12%.
- Best weights $\frac1\gamma\Sigma^{-1}\hat\mu$: the sum stays 1, and the difference is $\frac{0.0276}{2.5\times0.02}=0.55$, giving 77.5% and 22.5%.

A strong opinion leads to a clear tilt and not to 400% long and 300% short.

## Experiment | How much data would you need?

:::fig error-sharpe

Set the number of assets to 25. Then find the history at which the optimised portfolio overtakes equal weights.

## Python | A contest without peeking

```python Shrinkage, constraints and rules, out of sample
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
f = fl.load("french_monthly"); X = f.loc[:, "NoDur":"Other"].values; rf = f.RF.values; n = 12
def ledoit_wolf(R):
    """Shrink the sample covariance towards a multiple of the identity (Ledoit and Wolf, 2004)."""
    Z = R - R.mean(0); T = len(Z); S = Z.T@Z/T; m = np.trace(S)/n; d2 = ((S - m*np.eye(n))**2).sum()
    b2 = min(sum(((np.outer(z, z) - S)**2).sum() for z in Z)/T**2, d2); return (1-b2/d2)*S + b2/d2*m*np.eye(n)
def long_only(S):
    a = np.ones(n, bool)
    while True:
        w = np.zeros(n); w[a] = fl.min_variance(S[np.ix_(a, a)])
        if w.min() >= -1e-12: return w
        a &= w > 0
rules = {"equal weight": lambda R, r: np.full(n, 1/n), "max Sharpe": lambda R, r: fl.tangency(R.mean(0), np.cov(R.T), r),
         "max Sharpe, means shrunk 90%": lambda R, r: fl.tangency(.1*R.mean(0) + .9*R.mean(), np.cov(R.T), r), "min variance": lambda R, r: fl.min_variance(np.cov(R.T)),
         "min variance, shrunk": lambda R, r: fl.min_variance(ledoit_wolf(R)), "min variance, long only": lambda R, r: long_only(np.cov(R.T)),
         "inverse volatility": lambda R, r: (1/R.std(0))/(1/R.std(0)).sum()}
W, est = {k: [] for k in rules}, 120
for t in range(est, len(X), 3):                                          # quarterly, using the past ten years only
    for k, g in rules.items(): W[k].append(g(X[t-est:t], rf[t-est:t].mean()))
rows, port = {}, {}
for k, w in W.items():
    w = np.repeat(np.array(w), 3, 0)[:len(X)-est]; r = (w*X[est:]).sum(1) - rf[est:]; turn = np.abs(np.diff(w, axis=0)).sum(1).mean()*12; port[k] = r
    net = r - .001*np.r_[0, np.abs(np.diff(w, axis=0)).sum(1)]; rows[k] = [r.mean()*12, r.std()*12**.5, r.mean()/r.std()*12**.5, net.mean()/net.std()*12**.5, turn, np.abs(w).max()]
pd.DataFrame(rows, index=["excess", "vol", "Sharpe", "net Sharpe", "turnover/yr", "largest weight"]).T.round(2)
```

(The long-only routine is a shortcut that drops negative weights step by step. The exercise in [[lesson-optimisation|the optimisation lesson]] does it exactly.)

```python Is any difference larger than luck?
base = port["equal weight"]; rng = np.random.default_rng(0); T = len(base); sr = lambda x: x.mean()/x.std()*12**.5
for k in ("max Sharpe", "min variance, shrunk", "min variance, long only", "inverse volatility"):
    d = sr(port[k]) - sr(base); bs = []
    for _ in range(2000):                                                # bootstrap in blocks of 12 months keeps dependence
        i = (rng.integers(0, T-12, T//12+1)[:, None] + np.arange(12)).ravel()[:T]; bs.append(sr(port[k][i]) - sr(base[i]))
    print(f"{k:26s} Sharpe difference {d:6.2f}   95% interval {np.quantile(bs, .025):6.2f} to {np.quantile(bs, .975):5.2f}")
```

## Validation | Check the machinery on a world you control

```python Known truth: how far is each rule from the best possible?
mu0, S0 = X.mean(0)*.3 + X.mean()*.7, np.cov(X.T); L = np.linalg.cholesky(S0); r0 = rf.mean(); score = lambda w: (w@mu0 - r0)/(w@S0@w)**.5*12**.5
print(f"best possible {score(fl.tangency(mu0, S0, r0)):.3f}   equal weight {score(np.full(n, 1/n)):.3f}")
for T in (60, 120, 600, 3000):
    a = []
    for _ in range(200):
        R = mu0 + rng.standard_normal((T, n))@L.T; a.append([score(rules[k](R, r0)) for k in ("max Sharpe", "max Sharpe, means shrunk 90%", "min variance, shrunk")])
    print(f"T={T:5d} months: max Sharpe {np.mean(a, 0)[0]:6.3f}   shrunk means {np.mean(a, 0)[1]:.3f}   shrunk min variance {np.mean(a, 0)[2]:.3f}")
def bl(Pi, tS, P, Q, Om): return np.linalg.solve(np.linalg.inv(tS) + P.T@np.linalg.solve(Om, P), np.linalg.solve(tS, Pi) + P.T@np.linalg.solve(Om, Q))
S2 = np.array([[.04, .02], [.02, .04]]); m = bl(np.array([.075, .075]), .05*S2, np.array([[1., -1]]), np.array([.04]), np.array([[.0009]])); print("Black-Litterman by hand 8.88%, 6.12%:", (100*m).round(2), " weights", np.linalg.solve(2.5*S2, m).round(3))
```

## Interpretation | Practical rules

- **Trust in this order:** volatilities, then correlations, then means.
- **Every sensible rule shrinks.** Equal weighting shrinks everything. Long-only and weight limits shrink the extremes. Black-Litterman shrinks towards the market.
- **Turnover is a second test.** An optimiser that trades five times a year must be very right.

## Limits | No free robustness

- **The target is a view.** Shrinking to equal means says that you know nothing. That is a claim, too.
- **Equal weight is not neutral.** It tilts to small assets and depends on how you divide the list.
- **The past contest is also a sample.** The intervals above are wide.

## Assessment

:::quiz robust-portfolios

=== questions
?mc rp1 1 shrinkage
Shrinking estimated means towards a common value improves portfolios because
* it reduces the variance of the estimates by more than the bias it adds
- the true means are all equal
- it increases expected returns
- it makes the covariance matrix invertible
> Bias and variance trade off. The errors in sample means are far larger than the true differences.
?mc rp2 1 constraints
Forbidding short positions often improves the out-of-sample risk of minimum-variance portfolios, although it can only raise *in-sample* risk, because
* it reduces the effect of covariances that were estimated too high or too low
- short positions are always more volatile
- it forces equal weights
- it removes estimation error from the means
> Jagannathan and Ma show that it is equivalent to shrinking the covariance matrix.
?mc rp3 1 Black-Litterman
You enter no views. Which portfolio does Black-Litterman recommend?
* The market portfolio, scaled by risk aversion
- Equal weights
- The minimum-variance portfolio
- Cash
> The prior mean $\Pi=\gamma\Sigma w_M$ is defined so that $w_M$ is optimal.
?num rp4 shrinkage | (0.2**2/5)/(0.2**2/5+0.02**2) | 0.005
Volatility is 20%, five years of data, and true means differ with a standard deviation of 2%. What is the best shrinkage intensity $\delta^*$?
> $0.008/(0.008+0.0004)=0.952$.
?num rp5 combining views | 0.03*(0.0004/(0.0004+0.0004)) | 0.0005
The prior difference between two assets is 0 with variance 0.0004. A view says 3% with variance 0.0004. What is the posterior difference?
> Equal precision, so half: 1.5%.
?expr rp6 shrinkage | a,b | a/(a+b)
Give $\delta^*$ if the sampling variance is $a$ and the variance of the true values around the target is $b$.
> Minimise $(1-\delta)^2a+\delta^2b$.
?code rp7 3 Bayesian updating | Black-Litterman
Write `black_litterman(S, w_mkt, gamma, tau, P, Q, omega)` that returns `(mu, w)`: posterior expected excess returns and the unconstrained weights $\frac1\gamma\Sigma^{-1}\hat\mu$. `omega` is a 1-D array of view variances. Avoid explicit inverses of $\Omega$ when a view has variance zero: use the form $\hat\mu=\Pi+\tau\Sigma P^\top(P\tau\Sigma P^\top+\Omega)^{-1}(Q-P\Pi)$.
```starter
import numpy as np

def black_litterman(S, w_mkt, gamma, tau, P, Q, omega):
    # your code here
    ...
```
```tests
import numpy as np
S = np.array([[.04,.02],[.02,.04]]); M = np.array([.5,.5])
def test_no_info():
    "A worthless view leaves the market portfolio"
    mu, w = black_litterman(S, M, 2.5, .05, np.array([[1.,-1]]), np.array([.04]), np.array([1e9])); assert np.allclose(w, M, atol=1e-5), w
def test_example():
    "Reproduces the worked example"
    mu, w = black_litterman(S, M, 2.5, .05, np.array([[1.,-1]]), np.array([.04]), np.array([.0009])); assert np.allclose(mu, [.0888, .0612], atol=1e-4), mu; assert np.allclose(w, [.776, .224], atol=2e-3), w
def test_certain():
    "A certain view is met exactly"
    mu, w = black_litterman(S, M, 2.5, .05, np.array([[1.,-1]]), np.array([.04]), np.array([0.])); assert abs(mu[0]-mu[1]-.04) < 1e-10
def test_spill():
    "A view on one asset moves a correlated asset"
    C = np.array([[.04,.03,0],[.03,.04,0],[0,0,.04]]); mu, w = black_litterman(C, np.ones(3)/3, 2., .05, np.array([[1.,0,0]]), np.array([.2]), np.array([.001])); base = 2*C@np.ones(3)/3; assert mu[1] > base[1] and abs(mu[2]-base[2]) < 1e-12
```
```sol
import numpy as np

def black_litterman(S, w_mkt, gamma, tau, P, Q, omega):
    S, P, Q = np.asarray(S, float), np.atleast_2d(P).astype(float), np.atleast_1d(Q).astype(float)
    Pi = gamma * S @ w_mkt
    tS = tau * S
    K = tS @ P.T @ np.linalg.inv(P @ tS @ P.T + np.diag(np.atleast_1d(omega)))
    mu = Pi + K @ (Q - P @ Pi)
    return mu, np.linalg.solve(gamma * S, mu)
```
! $K=\tau\Sigma P^\top(P\tau\Sigma P^\top+\Omega)^{-1}$ says how strongly a surprise in each view moves each asset.
?open rp8 design
Propose a portfolio process for a small endowment that invests in ten asset classes. State what you estimate, what you refuse to estimate, constraints, rebalancing, and how you would know after five years whether the process works.
* Uses robust inputs: covariances with shrinkage, returns from equilibrium or valuation with strong shrinkage
* States constraints with reasons
* Sets a rebalancing rule that takes costs into account
* Compares with a simple benchmark fixed in advance
* Admits that five years cannot prove skill, and evaluates process measures such as risk forecasts
> Estimate volatilities and correlations with several years of data, shrunk to a constant-correlation target. Do not estimate means from past returns. Start from implied returns of a global market portfolio and adjust at most two or three with documented reasons and explicit uncertainty. Long only, at most 25% per class, liquidity for three years of spending. Rebalance when a weight leaves a band of a fifth of its target, which costs less than a calendar. Benchmark: a 60/40 index mix. After five years the standard error of the difference in returns will be around 2% a year, so performance alone decides nothing. Judge whether realised volatility matched the forecast, whether losses stayed within the stated limits, whether costs were as planned, and whether the rules were followed.
?card
Best shrinkage intensity for a mean.
> $\delta^*=\frac{s^2/T}{s^2/T+\omega^2}$: sampling noise over total variance.
?card
What does Jagannathan and Ma's result say?
> A no-short constraint is equivalent to shrinking the covariances of the assets on which it binds.
?card
Black-Litterman in one sentence.
> A precision-weighted average of the returns implied by the market portfolio and your views.
?recall Optimal shrinkage
From memory: derive the optimal shrinkage of a sample mean towards a common value and evaluate it with realistic numbers.
* Writes the expected squared error as variance plus squared bias
* Minimises over $\delta$
* Gives the formula and its limits for much and little data
* Inserts realistic numbers and draws the conclusion for portfolio choice
> $\E(\hat\mu-\mu)^2=(1-\delta)^2s^2/T+\delta^2\omega^2$, so $\delta^*=\frac{s^2/T}{s^2/T+\omega^2}$. With endless data $\delta^*\to0$, with little data $\to1$. For $s=16\%$, $T=10$ years, $\omega=1.5\%$, $\delta^*=0.92$: past average returns deserve about 8% of the weight.
