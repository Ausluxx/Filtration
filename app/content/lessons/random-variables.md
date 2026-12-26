## Problem | What is a claim on part of a distribution worth?

An option to buy a share at 110 in one year pays nothing if the share finishes below 110, and $S-110$ if it finishes above. The average share price next year does not tell you what this is worth. If the average is 105, the option looks worthless, yet nobody will give it to you for free, because the share *might* finish at 130.

The payoff depends on a **region** of the distribution, so we need the entire shape: where the mass is, how wide it is, and what the tail looks like. This lesson builds that machinery and ends by computing the exact expected payoff of the option above when the share is lognormal. The Black-Scholes formula is that calculation with one parameter changed.

## Mathematics | From outcomes to numbers

A **random variable** is a function $X:\Omega\to\R$ that attaches a number to each outcome, such that events like $\{X\le x\}$ belong to $\F$. We usually work with its distribution and forget the underlying outcomes.

- The **distribution function** is $F(x)=\P(X\le x)$. It always exists, rises from 0 to 1, and is the safest object to reason with.
- If $F$ is differentiable, $f=F'$ is the **density**, and $\P(a<X\le b)=\int_a^b f(x)\,\dd x$. A density is a probability *per unit of $x$*. It can exceed 1.

:::def Expectation, variance, covariance
$$\E[g(X)]=\int g(x)f(x)\,\dd x,\qquad \Var(X)=\E\big[(X-\E X)^2\big]=\E[X^2]-(\E X)^2,$$
$$\Cov(X,Y)=\E[XY]-\E X\,\E Y,\qquad \rho=\frac{\Cov(X,Y)}{\sqrt{\Var X\,\Var Y}}.$$
:::

Expectation is **linear** whether or not variables are independent: $\E[aX+bY]=a\E X+b\E Y$. Variance is not: $\Var(aX+bY)=a^2\Var X+b^2\Var Y+2ab\Cov(X,Y)$. The cross term is the reason diversification exists.

Expectation also does not pass through curved functions. For convex $g$, **Jensen's inequality** says $\E[g(X)]\ge g(\E X)$. An option payoff $\max(S-K,0)$ is convex in $S$, so its average is at least the payoff at the average. That gap is what you pay for when you buy an option.

**The normal distribution.** $Z\sim\N(0,1)$ has density $\varphi(z)=\frac{1}{\sqrt{2\pi}}e^{-z^2/2}$ and distribution function $\Phi(z)$. We write $X=\mu+\sigma Z\sim\N(\mu,\sigma^2)$. Sums of independent normals are normal, with means and variances adding.

:::thm Central limit theorem
If $X_1,X_2,\dots$ are independent and identically distributed with mean $\mu$ and finite variance $\sigma^2$, then
$$\frac{X_1+\dots+X_n-n\mu}{\sigma\sqrt n}\ \xrightarrow{\ d\ }\ \N(0,1).$$
:::

This is why the normal appears in models of *log* returns. A year's log return is a sum of many small ones. It is also why it fails for daily data: the theorem describes the limit and is slowest to take hold in the tails.

**The lognormal distribution.** If $\ln X\sim\N(m,s^2)$ then $X=e^{m+sZ}$ is lognormal. It is positive and right-skewed, which suits prices. Its median is $e^m$.

## Derivation | The mean of a lognormal, and of part of one

Both results use one algebraic move, completing the square. Learn it here and Black-Scholes will hold no surprises.

:::derive The lognormal mean is $e^{m+s^2/2}$
-- Write the expectation as an integral over $Z$
$$\E[e^{m+sZ}]=\int_{-\infty}^{\infty}e^{m+sz}\,\frac{1}{\sqrt{2\pi}}e^{-z^2/2}\,\dd z.$$
-- Collect the exponent and complete the square
$$sz-\tfrac12z^2=-\tfrac12(z-s)^2+\tfrac12s^2.$$
Expand the right-hand side to verify it. The $s^2/2$ term does not depend on $z$.
-- Pull out the constant
$$\E[X]=e^{m+s^2/2}\int_{-\infty}^{\infty}\frac{1}{\sqrt{2\pi}}e^{-(z-s)^2/2}\,\dd z=e^{m+s^2/2}.$$
The integral is the total mass of a normal density centred at $s$, which is 1. Multiplying a normal density by $e^{sz}$ shifts its centre by $s$. Remember that sentence: it reappears as the change of measure.
:::

:::derive The expected payoff $\E[(X-K)^+]$
-- Split the payoff into two pieces
$$(X-K)^+=X\,\mathbf 1_{\{X>K\}}-K\,\mathbf 1_{\{X>K\}}.$$
Receive the asset if it finishes above $K$, and pay $K$ if it finishes above $K$.
-- Translate the event into a condition on $Z$
$$X>K\iff m+sZ>\ln K\iff Z>-d_2,\qquad d_2=\frac{m-\ln K}{s}.$$
-- Second piece: a probability
By symmetry of the normal, $\P(Z>-d_2)=\Phi(d_2)$. So the expected payment is $K\,\Phi(d_2)$.
-- First piece: complete the square over a half-line
$$\E[X\mathbf 1_{\{X>K\}}]=e^{m+s^2/2}\int_{-d_2}^{\infty}\frac{1}{\sqrt{2\pi}}e^{-(z-s)^2/2}\,\dd z=e^{m+s^2/2}\,\Phi(d_2+s).$$
Substitute $y=z-s$: the lower limit becomes $-d_2-s$.
-- Combine
$$\boxed{\ \E[(X-K)^+]=\E[X]\,\Phi(d_1)-K\,\Phi(d_2),\qquad d_1=d_2+s\ }$$
$\Phi(d_2)$ is the probability of finishing above $K$. $\Phi(d_1)$ is larger because it is weighted by the size of $X$: the outcomes above $K$ are exactly the ones where $X$ is large.
:::

## Worked example | A one-year option on a lognormal share

Let $S_1=100\,e^{0.03+0.2Z}$ and $K=110$. Then $m=\ln100+0.03$ and $s=0.2$.

| Quantity | Formula | Value |
|---|---|---|
| Median of $S_1$ | $e^m$ | 103.05 |
| Mean of $S_1$ | $e^{m+s^2/2}$ | 105.13 |
| $d_2$ | $(m-\ln K)/s$ | −0.3266 |
| Probability of finishing above 110 | $\Phi(d_2)$ | 0.3720 |
| $\Phi(d_1)$ | $\Phi(d_2+0.2)$ | 0.4496 |
| Expected asset received | $105.13\times0.4496$ | 47.27 |
| Expected strike paid | $110\times0.3720$ | 40.92 |
| **Expected payoff** | | **6.35** |

The payoff evaluated at the mean is $\max(105.13-110,0)=0$. The true expected payoff is 6.35. That whole amount is Jensen's inequality at work.

## Experiment | Shape the distribution, then look at the payoff

:::fig lognormal

Raise $s$ with $m$ fixed. The probability of finishing above the strike changes slowly, but the expected payoff climbs quickly, because the outcomes above the strike move further away. Then set $s$ close to zero and watch the expected payoff collapse to the intrinsic value.

:::fig clt

## Python | The formula and a simulation of it

```python Expected payoff in closed form
import numpy as np
from scipy.stats import norm

def lognormal_call(m, s, K):
    """E[(X-K)+] for ln X ~ N(m, s^2)."""
    d2 = (m - np.log(K)) / s
    d1 = d2 + s
    return np.exp(m + s**2 / 2) * norm.cdf(d1) - K * norm.cdf(d2)

m, s, K = np.log(100) + 0.03, 0.20, 110
print("closed form", round(lognormal_call(m, s, K), 4))

rng = np.random.default_rng(42)          # a seeded generator makes the run repeatable
X = np.exp(m + s * rng.standard_normal(1_000_000))
payoff = np.maximum(X - K, 0)
print("simulation ", round(payoff.mean(), 4), "+/-", round(1.96 * payoff.std(ddof=1) / 1000, 4))
```

`np.maximum` compares element by element. `np.max(X - K, 0)` would take the maximum along an axis and return a single wrong number without any error message.

```python Are S&P 500 daily log returns normal?
import matplotlib.pyplot as plt
import filtration as fl
r = np.log(fl.load("spx_vix")["spx"]).diff().dropna()
z = (r - r.mean()) / r.std()
print(f"{len(z)} days, excess kurtosis {z.kurt():.1f}, skewness {z.skew():.2f}")
for k in (3, 4, 5):
    print(f"moves beyond {k} sd: observed {(z.abs() > k).sum():3d}, a normal predicts {len(z) * 2 * norm.sf(k):.3f}")
q = norm.ppf((np.arange(1, len(z) + 1) - 0.5) / len(z))
plt.plot(q, np.sort(z), ".", ms=3); plt.plot([-4, 4], [-4, 4], lw=1)
plt.xlabel("normal quantile"); plt.ylabel("observed quantile"); plt.title("S&P 500 daily returns against a normal, 2007 to 2026")
```

## Validation | Test the formula at its edges

```python Limits, an independent integral, and monotonicity
from scipy.integrate import quad
f = lambda x: max(x - K, 0) * norm.pdf((np.log(x) - m) / s) / (x * s)
print("numerical integral", round(quad(f, K, 1000, epsabs=1e-12)[0], 6), " formula", round(lognormal_call(m, s, K), 6))
print("s -> 0 gives intrinsic value:", round(lognormal_call(np.log(120), 1e-8, 110), 6))
print("K -> 0 gives the mean:", round(lognormal_call(m, s, 1e-9), 4), round(np.exp(m + s**2/2), 4))
grid = [lognormal_call(m, s, k) for k in range(60, 180, 5)]
print("decreasing in K:", bool(np.all(np.diff(grid) < 0)), " convex in K:", bool(np.all(np.diff(grid, 2) > 0)))
```

The integral knows nothing about completing the square, so agreement to six decimals is strong evidence. The last line checks properties that any set of call prices must have. They return in [[lesson-implied-volatility|the lesson on implied volatility]] as tests of real quotes.

## Interpretation | Reading a distribution like a risk manager

**Mean and median answer different questions.** Half of the outcomes lie below 103.05, although the average is 105.13. A few very good outcomes pull the mean up. A fund that advertises an average simulated outcome is quoting the number most investors will not reach.

**Variance is the raw material of option value.** The buyer keeps the upside and has the downside cut off at zero, so spreading the distribution at a constant mean always helps the buyer.

**Tails carry the risk.** In nearly twenty years of S&P 500 data there are 37 daily moves beyond four standard deviations. A normal distribution predicts about a third of one. A risk system calibrated to the normal is not slightly off in the tail. It is wrong by a factor of a hundred.

## Limits | What the lognormal leaves out

- **Fat tails.** Daily returns have excess kurtosis near 12, against 0 for a normal. Aggregating to longer horizons helps only eventually: in this sample even monthly returns are far from normal.
- **Changing variance.** The central limit theorem above assumes identical distributions. Real volatility clusters, which is the subject of the [[lab-volatility|volatility laboratory]].
- **Correlation is not dependence.** $\rho$ measures linear association. Two assets can be uncorrelated in ordinary weeks and fall together in a crisis.
- **Estimated moments are themselves random.** Sample kurtosis is dominated by a handful of days. Delete October 2008 and March 2020 and it falls sharply.

## Assessment

:::quiz random-variables
