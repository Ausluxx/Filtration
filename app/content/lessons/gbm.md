## Problem | A model for a price that compounds and cannot go negative

Bachelier's model adds random amounts to a price. That has two defects. It allows negative prices, and it says a 1-rupee move is equally likely for a 10-rupee share and a 10,000-rupee share. Investors think in *percentages*. A model of proportional changes fixes both problems, and Itô's lemma lets us solve it exactly.

The result is geometric Brownian motion (GBM). It is wrong in ways we can measure, and it is still the reference model for equities because everything more realistic is described by how it departs from GBM.

## Mathematics | Proportional change, and two kinds of return

Suppose that over a short interval the percentage change has a predictable part $\mu\,\dd t$ and a random part $\sigma\,\dd W$:

$$\frac{\dd S_t}{S_t}=\mu\,\dd t+\sigma\,\dd W_t.$$

$\mu$ is the **drift**, the expected growth rate per year. $\sigma$ is the **volatility**, the standard deviation of returns per square root of a year.

There are two ways to measure a return over $\Delta t$:

$$R=\frac{S_{t+\Delta t}}{S_t}-1\ \ (\text{simple}),\qquad r=\ln\frac{S_{t+\Delta t}}{S_t}\ \ (\text{log}).$$

Log returns add through time: a year's log return is the sum of the daily ones. Simple returns add across a portfolio: a portfolio's simple return is the weighted average of its holdings' simple returns. Use log returns for time-series modelling and simple returns for portfolio arithmetic. For small moves they nearly agree, since $r\approx R-\tfrac12R^2$. That second-order term is about to matter.

## Derivation | Solving the equation

:::derive Geometric Brownian motion
-- Choose a transformation
$S$ multiplies, so logarithms should turn it into something that adds. Let $f(S)=\ln S$, with $f_S=1/S$ and $f_{SS}=-1/S^2$.
-- Apply Itô's lemma
The process has drift coefficient $\mu S$ and diffusion coefficient $\sigma S$:
$$\dd\ln S=\Big(\mu S\cdot\frac1S-\frac12\sigma^2S^2\cdot\frac1{S^2}\Big)\dd t+\sigma S\cdot\frac1S\,\dd W=\Big(\mu-\tfrac12\sigma^2\Big)\dd t+\sigma\,\dd W.$$
Every $S$ cancels. The right-hand side has constant coefficients.
-- Integrate
$$\ln S_t=\ln S_0+\Big(\mu-\tfrac12\sigma^2\Big)t+\sigma W_t.$$
-- Exponentiate
$$\boxed{\ S_t=S_0\,\exp\!\Big[\Big(\mu-\tfrac12\sigma^2\Big)t+\sigma W_t\Big]\ }$$
An exponential is never negative. $\ln S_t$ is normal, so $S_t$ is lognormal, and everything in [[lesson-random-variables|the lesson on random variables]] applies with $m=\ln S_0+(\mu-\tfrac12\sigma^2)t$ and $s=\sigma\sqrt t$.
-- Check the mean
From the lognormal mean, $\E[S_t]=e^{m+s^2/2}=S_0e^{\mu t}$. The $-\tfrac12\sigma^2$ in the exponent is exactly cancelled on average, which confirms that $\mu$ really is the expected growth rate.
:::

So the *average* price grows at $\mu$, while the *median* price grows at $\mu-\tfrac12\sigma^2$. The difference is called **volatility drag**. The average is held up by a small number of spectacular paths.

## Worked example | Long horizons, and how little the past tells you about $\mu$

**Is time a friend?** Take $\mu=8\%$, $\sigma=20\%$. The log drift is $0.08-0.02=6\%$. The probability of being below the starting price after $T$ years is $\Phi(-0.06\sqrt T/0.20)$.

| Years | Mean of $S_T/S_0$ | Median of $S_T/S_0$ | P(below start) |
|---|---|---|---|
| 1 | 1.083 | 1.062 | 38.2% |
| 5 | 1.492 | 1.350 | 25.1% |
| 10 | 2.226 | 1.822 | 17.1% |
| 20 | 4.953 | 3.320 | 9.0% |

**Estimating the drift.** From 16 March 2007 to 24 December 2026 the S&P 500 index went from 1386.95 to 7430.93, over 19.8 years. The mean log return is $\ln(7430.93/1386.95)/19.78=8.49\%$ a year and the volatility is 19.8%.

The estimator of the mean log return is $\ln(S_T/S_0)/T$. It uses only the first and last prices, so sampling more often does not help. Its standard error is $\sigma/\sqrt T=0.198/\sqrt{19.78}=4.4\%$, and the 95% interval runs from **−0.2% to 17.2%**. Nearly twenty years of one of the world's best-measured price series cannot, on its own, rule out zero growth. Volatility, estimated from 4,976 daily returns, is known to within about 0.2 percentage points under the same model.

:::side Remember this
Expected returns are very hard to estimate and volatilities are comparatively easy. This explains why option pricing, which needs only volatility, is a more successful science than stock picking, and why [[lab-portfolio|portfolio optimisers]] misbehave.
:::

## Experiment | Mean, median and the paths between them

:::fig gbm-fan

Push volatility to 60% with drift at 8%. The mean still rises, but the median falls: most investors in this simulated asset lose money while the average grows. The [[lab-stochastic|stochastic process laboratory]] has the full version.

## Python | Exact simulation, and the approximation people use instead

```python Exact GBM on a grid
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

def gbm(S0, mu, sigma, T, n, paths, rng):
    """Exact at every grid date: the solution is sampled, not approximated."""
    dt = T / n
    z = rng.standard_normal((paths, n))
    log_steps = (mu - 0.5*sigma**2)*dt + sigma*np.sqrt(dt)*z
    return S0 * np.exp(np.hstack([np.zeros((paths, 1)), log_steps.cumsum(axis=1)]))

rng = np.random.default_rng(3)
S = gbm(100, 0.08, 0.20, 10, 120, 100_000, rng)
print(f"mean   {S[:, -1].mean():8.2f}   theory {100*np.exp(0.8):.2f}")
print(f"median {np.median(S[:, -1]):8.2f}   theory {100*np.exp(0.6):.2f}")
print(f"P(S_10 < 100) = {(S[:, -1] < 100).mean():.4f}   theory 0.1714")
```

```python Estimating parameters from real data
import filtration as fl
px = fl.load("spx_vix")["spx"]
r = np.log(px).diff().dropna()
years = (px.index[-1] - px.index[0]).days / 365.25
sigma = r.std() * np.sqrt(252)
growth = np.log(px.iloc[-1] / px.iloc[0]) / years
se = sigma / np.sqrt(years)
print(f"volatility            {sigma:.3f}")
print(f"mean log return       {growth:.4f}  (se {se:.4f}, 95% {growth-1.96*se:.4f} to {growth+1.96*se:.4f})")
print(f"implied drift mu      {growth + sigma**2/2:.4f}")

ann = r.groupby(r.index.year).std() * np.sqrt(252)
ann.plot.bar(title="S&P 500 realised volatility by year: a constant sigma is not what we see")
```

## Validation | Tests that can fail

```python Martingale test, distribution test, and step-size independence
from scipy import stats
T, n = 2.0, 24
S = gbm(100, 0.05, 0.3, T, n, 200_000, rng)
t = np.linspace(0, T, n + 1)
D = S * np.exp(-0.05*t)                       # remove the drift: this must be a martingale
z = (D.mean(axis=0) - 100)[1:] / (D.std(axis=0)[1:] / np.sqrt(len(S)))
print("largest |z| across dates:", np.abs(z).max().round(2), " (above 4 would indicate a bug)")

std = (np.log(S[:, -1]/100) - (0.05 - 0.045)*T) / (0.3*np.sqrt(T))
print("Kolmogorov-Smirnov p-value vs normal:", stats.kstest(std[:20000], "norm").pvalue.round(3))

for m in (1, 12, 252):                        # an exact scheme has no step-size bias
    x = gbm(100, 0.05, 0.3, T, m, 50_000, rng)[:, -1]
    print(f"{m:4d} steps: mean {x.mean():.2f} +/- {1.96*x.std()/np.sqrt(len(x)):.2f}   (theory {100*np.exp(0.1):.2f})")
```

Now break it on purpose. Delete `- 0.5*sigma**2` in `gbm` above, run that cell again, then this one. The martingale test fails immediately while the plots still look perfectly convincing. A plausible chart is not evidence.

## Interpretation | Where GBM is used, and which $\mu$ goes in

- **Risk and planning** use the real-world drift $\mu$. The table above is a statement about how often investors lose.
- **Derivatives pricing** replaces $\mu$ with the risk-free rate, for reasons [[lesson-no-arbitrage|the next lesson]] derives. The volatility is unchanged.
- **Volatility drag is real money.** A fund that loses 50% and then gains 50% has an average simple return of zero and is down 25%. Leveraged products held for long periods suffer this most.

## Limits | How the data disagree

- **Volatility is not constant.** Run the estimation cell: calm years sit near 10% while 2008 and 2020 are several times higher.
- **Returns have fat tails** and slight negative skew, as [[lesson-random-variables|the lesson on random variables]] measured. GBM makes a crash like March 2020 essentially impossible.
- **Volatility rises when prices fall.** GBM has no link between the two. Equity option markets price that link, and it appears as the skew in [[lesson-implied-volatility|the lesson on implied volatility]].
- **The drift is a guess.** Any long-run projection inherits the enormous uncertainty in $\mu$. Report a range, never a single path.

## Assessment

:::quiz gbm
