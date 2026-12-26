---
title: Mean-variance portfolios and the efficient frontier
mins: 95
sum: How to combine risky assets. Two-fund separation, the tangency portfolio, and the arithmetic behind "diversification".
pre: optimisation, eigen, inference
out: Derive the frontier and the tangency portfolio; Decompose portfolio risk into contributions; Show how strongly the answer depends on expected returns
read: haugh-fe ~ The notes on mean-variance optimisation and the CAPM. | boyd ~ Section 4.4, for the portfolio problem as a quadratic program.
---
## Problem | More return with less risk

You hold a bond fund with an expected return of 6% and a volatility of 10%. Someone offers you a stock fund with 9% and 16%. You decline: too risky. But a portfolio of 80% bonds and 20% stocks, with a correlation of 0.3, has an expected return of 6.6% and a volatility of 9.5%. More return *and* less risk than bonds alone.

In 1952 Harry Markowitz turned this observation into a theory. Risk does not add up, because assets do not move together perfectly. What matters about an asset is therefore not its own volatility but what it does to the whole. The mathematics is beautiful. Whether you should follow it literally is another question, and the end of this lesson begins to answer it.

## Mathematics | The set of possible portfolios

For weights $w$ with $\mathbf 1^\top w=1$, expected returns $\mu$ and covariance $\Sigma$:
$$\mu_p=w^\top\mu,\qquad\sigma_p^2=w^\top\Sigma w.$$

With equal weights in $n$ assets of average variance $\bar v$ and average covariance $\bar c$,
$$\sigma_p^2=\frac{\bar v}n+\Big(1-\frac1n\Big)\bar c\;\longrightarrow\;\bar c.$$
Diversification removes the part that is specific to each asset and leaves the average covariance. Twenty to thirty stocks do most of the work. No number of stocks removes the market.

:::def Efficient frontier
The portfolios with the smallest variance for each expected return, from the minimum-variance portfolio upwards.
:::

:::def Sharpe ratio and tangency portfolio
$\text{SR}=(\mu_p-r_f)/\sigma_p$. With a riskless asset every investor's best choice lies on the straight line from $r_f$ through the portfolio with the highest Sharpe ratio, the **tangency portfolio**. Investors differ only in how much they hold of it.
:::

:::def Risk contribution
Because $\sigma_p$ is homogeneous of degree one, Euler's theorem gives an exact split:
$$\sigma_p=\sum_iw_i\frac{\partial\sigma_p}{\partial w_i}=\sum_i\frac{w_i(\Sigma w)_i}{\sigma_p}.$$
:::

## Derivation | The frontier, and the best mix

:::derive The frontier is a parabola
-- State the problem
$\min\tfrac12w^\top\Sigma w$ subject to $w^\top\mu=m$ and $w^\top\mathbf 1=1$.
-- Use two multipliers
$\Sigma w=\lambda\mu+\gamma\mathbf 1$, so $w=\lambda\Sigma^{-1}\mu+\gamma\Sigma^{-1}\mathbf 1$.
-- Notice two-fund separation
Every frontier portfolio is a mixture of the *same two* portfolios, $\Sigma^{-1}\mu$ and $\Sigma^{-1}\mathbf 1$ (rescaled). Two funds are enough for everyone.
-- Solve for the multipliers
With $A=\mathbf 1^\top\Sigma^{-1}\mathbf 1$, $B=\mathbf 1^\top\Sigma^{-1}\mu$, $C=\mu^\top\Sigma^{-1}\mu$, $\ D=AC-B^2$:
$$\sigma^2(m)=\frac{Am^2-2Bm+C}{D}.$$
A parabola in $(m,\sigma^2)$ and a hyperbola in $(m,\sigma)$. Its lowest point is $m=B/A$ with $\sigma^2=1/A$.
:::

:::derive The tangency portfolio
-- Maximise the Sharpe ratio
$\dfrac{w^\top(\mu-r_f\mathbf 1)}{\sqrt{w^\top\Sigma w}}$ does not change if $w$ is scaled, so ignore the budget for now.
-- First-order condition
$\mu-r_f\mathbf 1=\dfrac{w^\top(\mu-r_f\mathbf 1)}{w^\top\Sigma w}\,\Sigma w$: excess return must be proportional to the covariance with the portfolio, with the *same* constant for all assets.
-- Solve and rescale
$$w^*=\frac{\Sigma^{-1}(\mu-r_f\mathbf 1)}{\mathbf 1^\top\Sigma^{-1}(\mu-r_f\mathbf 1)},\qquad\text{SR}_{max}^2=(\mu-r_f\mathbf 1)^\top\Sigma^{-1}(\mu-r_f\mathbf 1).$$
-- Read the condition backwards
If you *hold* a portfolio $w$ and consider it optimal, you act as if $\mu-r_f\mathbf 1\propto\Sigma w$. These **implied returns** are often the best way to see whether a portfolio makes sense, and they are the starting point of the CAPM and of Black-Litterman.
:::

## Worked example | Three assets

Expected returns 6%, 9%, 12%. Volatilities 10%, 16%, 25%. Correlations 0.3 (1,2), 0.2 (1,3), 0.5 (2,3). $r_f=3\%$.

| Portfolio | $w_1$ | $w_2$ | $w_3$ | Return | Volatility | Sharpe |
|---|---|---|---|---|---|---|
| Minimum variance | 79.5% | 18.4% | 2.1% | 6.68% | 9.46% | 0.39 |
| Tangency | 47.2% | 31.7% | 21.1% | 8.22% | 11.27% | 0.46 |

**Now raise one input.** Let the second asset's expected return be 10%, one point higher. The tangency weights become 40.7%, 42.9%, 16.4%. An error of one percentage point, far smaller than anything we can measure, moves 11% of the portfolio.

**Where is the risk?** Hold 40%, 40%, 20%. The volatility is 11.72%, with contributions of 2.36, 5.52 and 3.84 points. The first asset has 40% of the money and 20% of the risk.

## Experiment | Bend the frontier

:::fig frontier-three

Move the correlation from 1 to −0.5 and watch the straight line bend. Then change one expected return by a single point.

## Python | Frontier, risk and a question

```python The frontier for twelve industries
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
f = fl.load("french_monthly")["1987-04":"2017-03"]                     # thirty years
X = f.loc[:, "NoDur":"Other"]; mu, S, rf = X.mean().values*12, X.cov().values*12, f.RF.mean()*12
i = np.linalg.inv(S); o = np.ones(12); A, B, C = o@i@o, o@i@mu, mu@i@mu; D = A*C - B*B
m = np.linspace(.06, .22, 100); sig = np.sqrt((A*m*m - 2*B*m + C)/D)
t, g = fl.tangency(mu, S, rf), fl.min_variance(S)
lo = np.array([fl.frontier_weights(mu, S, x, long_only=True) for x in np.linspace(mu.min()+1e-4, mu.max()-1e-4, 25)])
plt.plot(100*sig, 100*m, label="any weights"); plt.plot(100*np.sqrt(np.einsum("ij,jk,ik->i", lo, S, lo)), 100*lo@mu, label="no short positions")
plt.plot(100*X.std()*12**.5, 100*mu, "k.", label="industries"); plt.plot(100*(t@S@t)**.5, 100*t@mu, "o", label="tangency"); plt.xlabel("volatility, %"); plt.title("Expected return, %, estimated 1987 to 2017"); plt.legend()
print(pd.DataFrame({"tangency": t, "min variance": g}, index=X.columns).round(2).T.to_string())
print("in-sample Sharpe: tangency %.2f, minimum variance %.2f, equal weight %.2f" % tuple((w@mu - rf)/(w@S@w)**.5 for w in (t, g, o/12)))
```

Look at the weights. The tangency portfolio holds positions far beyond 100% in some industries and large short positions in others. No committee would approve it, and they would be right.

```python Risk contributions and implied returns
w = np.full(12, 1/12); rc = fl.risk_contributions(w, S); beta = S@w/(w@S@w)
implied = rf + beta*.05                                                 # returns that would justify equal weights, premium 5%
tab = pd.DataFrame({"weight": w, "risk share": rc/rc.sum(), "historical return": mu, "implied return": implied}, index=X.columns)
print((100*tab).round(1).to_string())
```

## Validation | Is the answer optimal?

```python First-order conditions, dominance and the parabola
print("equal reward per unit of covariance:", np.ptp((mu - rf)/(S@t)).round(10))
rng = np.random.default_rng(0); W = rng.dirichlet(np.ones(12), 20000); sr = (W@mu - rf)/np.sqrt(np.einsum("ij,jk,ik->i", W, S, W))
print("best of 20,000 random long-only portfolios", sr.max().round(3), " tangency", ((t@mu-rf)/(t@S@t)**.5).round(3))
x = .12; w1 = fl.frontier_weights(mu, S, x); print("closed form against solver:", abs(w1@S@w1 - (A*x*x-2*B*x+C)/D))
print("two funds span the frontier:", np.abs(np.linalg.lstsq(np.c_[t, g], w1, rcond=None)[1]).max() < 1e-20)
```

```python How much do we know about the best weights?
T = len(X); L = np.linalg.cholesky(S/12); tw = []
for k in range(500):
    r = mu/12 + rng.standard_normal((T, 12))@L.T                        # a world in which our estimates are the truth
    tw.append(fl.tangency(r.mean(0)*12, np.cov(r.T)*12, rf))
q = np.quantile(tw, [.1, .5, .9], axis=0)
print(pd.DataFrame(q, index=["10%", "median", "90%"], columns=X.columns).round(1).to_string())
```

Even if the estimates *were* the truth, another thirty years of data would give completely different weights. The next two lessons deal with this.

## Interpretation | What survives

- **Diversification is real** and does not need expected returns. It follows from covariances, which we can estimate.
- **The tangency portfolio is a definition and not a recipe.** Its inputs are unknown.
- **Implied returns** turn the optimiser around. Ask what you must believe for a portfolio to be right, and whether you believe it.

## Limits | Assumptions

- **Variance as risk.** It treats gains and losses alike and ignores fat tails.
- **One period.** Real investors rebalance, save and spend.
- **Known inputs.** The largest problem in practice, by a wide margin.

## Assessment

:::quiz portfolio-theory

=== questions
?mc pt1 1 diversification
Equal weights are spread over more and more stocks. The portfolio variance approaches
* the average covariance between the stocks
- zero
- the average variance divided by the number of stocks
- the variance of the least risky stock
> $\sigma_p^2=\bar v/n+(1-1/n)\bar c$.
?mc pt2 1 separation
Two investors agree on all inputs but have different risk aversion. According to the theory they hold
* the same mix of risky assets, with different amounts of cash or borrowing
- different mixes of risky assets
- the minimum-variance portfolio and the tangency portfolio
- the same portfolio in every respect
> The best risky mix does not depend on preferences.
?mc pt3 1 risk contributions
An asset has 10% of the capital and contributes 25% of the risk. If you move a little capital from it to a riskless asset,
* portfolio volatility falls
- portfolio volatility rises
- volatility is unchanged, but return falls
- its risk contribution rises
> Its marginal contribution $(\Sigma w)_i/\sigma_p$ is positive, so reducing $w_i$ reduces $\sigma_p$.
?num pt4 diversification | sqrt(0.09/25+(1-1/25)*0.03) | 0.0008
Twenty-five stocks have average variance 0.09 and average covariance 0.03. What is the volatility of the equal-weighted portfolio?
> $\sqrt{0.0036+0.0288}=18.0\%$. The limit is $\sqrt{0.03}=17.3\%$.
?num pt5 capital allocation | (0.08-0.03)/(4*0.16**2) | 0.002
The tangency portfolio has expected return 8% and volatility 16%, and $r_f=3\%$. What share does an investor with risk aversion 4 hold in it? (Maximise $\mu-\frac\gamma2\sigma^2$.)
> $w=\frac{0.05}{4\times0.0256}=48.8\%$.
?expr pt6 two assets | s,p | s*(p*(1+0)/2+1/2)^0.5
Two assets have the same volatility $s$ and correlation $p$. What is the volatility of the 50/50 portfolio?
> $\sigma_p^2=\tfrac14(2s^2+2ps^2)=s^2\frac{1+p}2$.
?code pt7 3 optimisation under constraints | Risk parity
Write `risk_parity(S)`: fully invested positive weights for which every asset contributes the *same* share of risk.
```starter
import numpy as np

def risk_parity(S):
    # your code here
    ...
```
```tests
import numpy as np
S = np.outer([.1,.16,.25],[.1,.16,.25])*np.array([[1,.3,.2],[.3,1,.5],[.2,.5,1]])
def rc(w, S): return w*(S@w)/(w@S@w)
def test_equal():
    "Equal contributions"
    w = risk_parity(S); assert abs(w.sum()-1) < 1e-8 and w.min() > 0; assert np.allclose(rc(w, S), 1/3, atol=1e-5), f"contributions {rc(w, S).round(4)}"
def test_uncorrelated():
    "Uncorrelated assets: weights proportional to 1/volatility"
    s = np.array([.1, .2, .4]); w = risk_parity(np.diag(s**2)); assert np.allclose(w, (1/s)/(1/s).sum(), atol=1e-6)
def test_larger():
    "Ten assets"
    rng = np.random.default_rng(0); B = rng.uniform(.5, 1.5, (10, 2)); C = .02*B@B.T + np.diag(rng.uniform(.01, .08, 10)); assert np.allclose(rc(risk_parity(C), C), .1, atol=1e-5)
```
```sol
import numpy as np

def risk_parity(S):
    n = len(S); x = 1 / np.sqrt(np.diag(S))
    for _ in range(500):                                   # cyclical coordinate descent on x'Sx/2 - sum(log x)/n
        old = x.copy()
        for i in range(n):
            b = S[i] @ x - S[i, i] * x[i]
            x[i] = (-b + np.sqrt(b * b + 4 * S[i, i] / n)) / (2 * S[i, i])
        if np.abs(x / old - 1).max() < 1e-12: break
    return x / x.sum()
```
! Minimise $\tfrac12x^\top\Sigma x-\tfrac1n\sum\ln x_i$. Its first-order condition is $x_i(\Sigma x)_i=\tfrac1n$. Then rescale.
?open pt8 advice
A client shows you an optimiser's output: 60% in one emerging market, −35% in long bonds, "the highest Sharpe ratio". Explain in plain language what is wrong and offer a better process.
* Explains that expected returns are estimated with large errors
* Explains that the optimiser magnifies these errors
* Uses implied returns or a sensitivity test to demonstrate it
* Proposes shrinkage, constraints or a diversified starting portfolio
* Mentions costs, leverage and the client's own objectives
> The program assumes that it knows next year's average returns exactly. We do not: even with thirty years of data they are uncertain by several percentage points. It then bets heavily on small differences between assets that look alike. To see this, lower the emerging-market return by one point and run it again. Better: begin with a broadly diversified portfolio, ask what returns it implies, change these only where you have a reason and only in proportion to your confidence, forbid short positions and limit single holdings. Compare the result over past decades, after costs, with the simple starting point. If it does not clearly win, keep the simple one.
?card
Weights and squared Sharpe ratio of the tangency portfolio.
> $w\propto\Sigma^{-1}(\mu-r_f\mathbf 1)$, and $\text{SR}^2=(\mu-r_f\mathbf 1)^\top\Sigma^{-1}(\mu-r_f\mathbf 1)$.
?card
What does two-fund separation say?
> Every frontier portfolio is a mixture of two fixed portfolios. With a riskless asset: cash and the tangency portfolio.
?card
How is portfolio volatility split among holdings?
> $\text{RC}_i=w_i(\Sigma w)_i/\sigma_p$, which add up to $\sigma_p$.
?recall Derive the tangency portfolio
From memory: maximise the Sharpe ratio, interpret the first-order condition, and explain "implied returns".
* Uses scale invariance to drop the budget constraint
* Derives $\mu-r_f\mathbf 1\propto\Sigma w$
* Solves and rescales the weights
* Interprets: equal reward per unit of covariance, and reads it backwards for implied returns
> The ratio does not change when $w$ is scaled. Its gradient is zero when $\mu-r_f\mathbf 1=c\,\Sigma w$ with $c=(w^\top(\mu-r_f\mathbf 1))/\sigma_p^2$. So $w\propto\Sigma^{-1}(\mu-r_f\mathbf 1)$. If one asset offered more excess return per unit of covariance, adding it would raise the ratio. Reading the equation from right to left, a given portfolio reveals the returns that would make it optimal.
