---
title: Measuring volatility from prices
mins: 85
sum: Volatility is never observed, only estimated. How precise an estimate is, what highs and lows add, and why the last month rarely equals the next.
pre: gbm, inference
out: Attach a confidence interval to a volatility estimate; Use range-based estimators and know their assumptions; Weigh noise against staleness when choosing a window
read: arch ~ The documentation on realised volatility and univariate models. | mit18642 ~ The lecture on volatility modelling.
---
## Problem | A number that everyone quotes and no one has seen

"The volatility of this stock is 23%." You can look up a price. You cannot look up a volatility. Someone took past returns, chose a window, applied a formula and reported one number without an error bar.

With one month of daily data the honest statement would be "somewhere between 18% and 33%". An option desk trades differences of one point. So how is that possible? By using more of the data than closing prices, by combining long and short windows, and by knowing exactly how uncertain each number is.

## Mathematics | Estimators and their precision

For daily log returns $r_i$ with variance $\sigma^2\Delta t$, the usual estimator over $n$ days is

$$\hat\sigma^2=\frac{252}{n-1}\sum_{i=1}^n(r_i-\bar r)^2.$$

Over short windows it is better *not* to subtract the mean. The true daily mean is tiny, and estimating it adds noise.

:::thm Precision of the close-to-close estimator
For independent normal returns, $\dfrac{(n-1)\hat\sigma^2}{\sigma^2}\sim\chi^2_{n-1}$, and for large $n$
$$\operatorname{se}(\hat\sigma)\approx\frac{\sigma}{\sqrt{2n}}.$$
With fat tails of excess kurtosis $\kappa$, multiply by $\sqrt{1+\kappa/2}$.
:::

:::def Range-based estimators
With open, high, low and close of each day, for a driftless diffusion:
$$\text{Parkinson: }\ \hat\sigma^2_P=\frac{252}{n}\sum\frac{(\ln H_i/L_i)^2}{4\ln2},\qquad\text{Garman-Klass: }\ \hat\sigma^2_{GK}=\frac{252}{n}\sum\Big[\tfrac12\Big(\ln\frac{H_i}{L_i}\Big)^2-(2\ln2-1)\Big(\ln\frac{C_i}{O_i}\Big)^2\Big].$$
:::

The high-low range remembers the whole day, while a close-to-close return forgets everything in between. Parkinson's estimator is about 5 times and Garman-Klass about 7.4 times as efficient, *if* prices are continuous and there are no overnight gaps.

:::def Realised variance
$RV=\sum_jr_j^2$ over intraday returns. By [[lesson-brownian-motion|quadratic variation]] it converges to the day's integrated variance as the interval shrinks. In practice bid-ask bounce spoils intervals below about five minutes.
:::

## Derivation | Precision, and the best window

:::derive The standard error of a volatility
-- Variance of a squared normal
For $r\sim\N(0,s^2)$, $\E r^2=s^2$ and $\E r^4=3s^4$, so $\Var(r^2)=2s^4$.
-- Average $n$ of them
$\Var(\hat s^2)=2s^4/n$, so $\operatorname{se}(\hat s^2)=s^2\sqrt{2/n}$.
-- Pass to the square root by the delta method
$\hat s=g(\hat s^2)$ with $g'=1/(2s)$:
$$\operatorname{se}(\hat s)=\frac{1}{2s}\,s^2\sqrt{\frac2n}=\frac{s}{\sqrt{2n}}.$$
-- Compare with the mean
The relative error of volatility after one year of daily data is $1/\sqrt{504}=4.5\%$. The standard error of the *mean* return after one year equals the volatility itself. Volatility is easy to estimate and drift is hopeless.
:::

:::derive Noise against staleness
-- Let variance drift slowly
Suppose variance follows a random walk with daily innovation variance $\eta^2$. The average age of data in a window of $n$ days is about $n/2$.
-- Write the two errors
Noise: $2s^4/n$. Staleness: about $\tfrac13n\eta^2$.
-- Minimise the sum
$$n^*=\sqrt{\frac{6s^4}{\eta^2}}.$$
-- Read it
Calm, stable markets justify long windows, and turbulent ones short windows. No single window is right. Exponential weights, which let old data fade gradually, are the natural compromise, and GARCH estimates how fast they should fade.
:::

## Worked example | Five days with highs and lows

| Day | Open | High | Low | Close | $\ln(H/L)$ | $\ln(C/O)$ |
|---|---|---|---|---|---|---|
| 1 | 100.0 | 101.8 | 99.4 | 101.2 | 0.02386 | 0.01193 |
| 2 | 101.2 | 102.0 | 100.1 | 100.4 | 0.01880 | −0.00794 |
| 3 | 100.4 | 100.9 | 98.0 | 98.6 | 0.02916 | −0.01809 |
| 4 | 98.6 | 99.9 | 98.3 | 99.7 | 0.01615 | 0.01109 |
| 5 | 99.7 | 100.6 | 99.1 | 99.9 | 0.01502 | 0.00200 |

**Close-to-close** (no mean): $\sum r^2=0.000660$, so $\hat\sigma=\sqrt{252\times0.000660/5}=18.2\%$, with a standard error of $18.2/\sqrt{10}=5.8$ points.

**Parkinson:** $\sum\ln^2(H/L)=0.002260$, so $\hat\sigma=\sqrt{252\times0.002260/(5\times2.7726)}=20.3\%$, with a standard error of about 2.9 points.

On day 5 the close-to-close method saw a quiet day, a return of 0.2%. The range shows that the price travelled 1.5%.

## Experiment | One window at a time

:::fig vol-window

The true volatility is drawn in black, because here we know it. Find the window that you like best. Then press "new data" and see whether you still like it.

## Python | Estimators compared

```python Efficiency of three estimators, with and without gaps
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
rng = np.random.default_rng(0)
def days(sig, n, paths, steps=390, gap=0.0):
    """Open, high, low, close in logs. gap: share of the daily variance that arrives overnight."""
    v = sig**2/252; on = np.sqrt(gap*v)*rng.standard_normal((paths, n))
    w = np.cumsum(np.sqrt((1-gap)*v/steps)*rng.standard_normal((paths, n, steps)), axis=2)
    return on, np.maximum(w.max(2), 0), np.minimum(w.min(2), 0), w[:, :, -1]
def estimates(on, h, l, c):
    k = 252; cc = np.sqrt(k*((on+c)**2).mean(1)); pk = np.sqrt(k*((h-l)**2).mean(1)/(4*np.log(2)))
    gk = np.sqrt(k*(.5*(h-l)**2 - (2*np.log(2)-1)*c**2).mean(1)); return cc, pk, gk, np.sqrt(k*(on**2).mean(1) + gk**2)
for gap in (0, .25):
    E = estimates(*days(.2, 21, 1500, gap=gap))
    print(f"overnight share {gap:.0%}")
    for name, e in zip(("close-to-close", "Parkinson", "Garman-Klass", "GK + overnight"), E):
        print(f"   {name:15s} mean {e.mean():.4f}  sd {e.std():.4f}  efficiency {E[0].var()/e.var():5.1f}")
```

With gaps, the range estimators are precise and *wrong*: they never see what happened overnight. Adding the squared overnight return repairs them. The small downward bias that remains comes from observing the price only once a minute: the true high lies between two observations.

```python Does last month's volatility predict next month's?
d = fl.load("spx_vix"); r = np.log(d.spx).diff().dropna()
past = lambda w: np.sqrt(252*(r**2).rolling(w).mean())
future = np.sqrt(252*(r**2).rolling(21).mean()).shift(-21)
rows = {}
for w in (5, 10, 21, 63, 252, 1000):
    z = pd.concat([past(w), future], axis=1).dropna().iloc[::21]; z = z[z.index >= "2011-04"]
    rows[w] = [((z.iloc[:, 0]-z.iloc[:, 1])**2).mean()**.5, z.corr().iloc[0, 1]]
pd.DataFrame(rows, index=["RMSE", "correlation"]).T.rename_axis("window").round(3)
```

## Validation | Do the error bars tell the truth?

```python Coverage of confidence intervals
from scipy.stats import chi2
def coverage(draw, n=63, reps=20000):
    x = draw((reps, n)); s2 = x.var(1, ddof=1)
    lo, hi = np.sqrt((n-1)*s2/chi2.ppf(.975, n-1)), np.sqrt((n-1)*s2/chi2.ppf(.025, n-1)); return ((lo < 1) & (1 < hi)).mean()
print("normal returns        ", coverage(rng.standard_normal))
print("Student t, 5 df       ", coverage(lambda s: rng.standard_t(5, s)*np.sqrt(3/5)))
for n in (21, 63, 252):
    s = rng.standard_normal((20000, n)).std(1, ddof=1); print(f"n={n:3d}: simulated se {s.std():.4f}   formula {1/np.sqrt(2*n):.4f}")
```

With fat tails a "95%" interval covers the truth only about 80% of the time. Use the bootstrap, or widen the interval by the kurtosis factor.

## Interpretation | Reading a volatility quote

- **Ask for window, method and error.** "23% (one month, close-to-close, ±3.5)" is a statement. "23%" is not.
- **Ghosts.** A 21-day window drops when an old shock leaves it, on a day when nothing happens.
- **Realised is not implied.** Implied volatility is a price for the future, including a premium. On average it exceeds realised volatility.

## Limits | Assumptions that fail daily

- **Constant volatility within the window** is false, which is why GARCH exists.
- **Stale prices and bounce.** Illiquid shares show too little volatility at daily frequency, and too much within the day.
- **Annualising with $\sqrt{252}$** assumes independent returns.

## Assessment

:::quiz historical-volatility

=== questions
?mc hv1 1 precision
You estimate volatility from 50 daily returns as 30%. The standard error is about
* 3 points
- 0.6 points
- 4.2 points
- 30 points
> $30/\sqrt{100}=3$.
?mc hv2 1 range estimators
Why is the high-low range more informative than the close-to-close return?
* It reflects movement throughout the day, even if the price ends where it began
- It is not affected by overnight gaps
- It corrects for the drift of the price
- It uses twice as many days
> A day that rises 3% and falls back has a return of zero and a large range.
?mc hv3 1 windows
A 21-day volatility falls sharply on a day without news. The usual reason is that
* a large return from 22 days ago left the window
- the market priced in lower risk
- option prices fell on that day
- the estimator divides by a larger number of days
> Equal weights inside and zero outside produce such "ghost" effects. Exponential weights avoid them.
?num hv4 estimation | sqrt(252*0.0030/20) | 0.001
The sum of 20 squared daily returns is 0.0030. What is the annualised volatility, without subtracting the mean?
> $\sqrt{252\times0.0030/20}=19.4\%$.
?num hv5 sample size | (1/0.05)**2/2 | 1
How many independent daily returns give a *relative* standard error of 5% for volatility?
> $1/\sqrt{2n}=0.05$ gives $n=200$.
?expr hv6 Parkinson | R | R/(4*ln(2))^0.5
One day has log range $R=\ln(H/L)$. What is Parkinson's estimate of the *daily* volatility?
> $\hat\sigma^2=R^2/(4\ln2)$, so $\hat\sigma=0.6006R$.
?code hv7 3 estimators | Garman-Klass with overnight gaps
Write `gk_vol(o, h, l, c)` for arrays of prices. For days $1,\dots,n-1$ add the squared overnight return $\ln(o_i/c_{i-1})$ to the Garman-Klass term of day $i$, average over these days and annualise with 252.
```starter
import numpy as np

def gk_vol(o, h, l, c):
    # your code here
    ...
```
```tests
import numpy as np
def test_hand():
    "Two days by hand"
    got = gk_vol([100., 102.], [101., 103.], [99., 101.], [100., 102.]); v = np.log(1.02)**2 + .5*np.log(103/101)**2; assert got is not None and abs(got - (252*v)**.5) < 1e-12, f"got {got}"
def test_simulated():
    "Close to the truth on simulated days with gaps"
    rng = np.random.default_rng(1); n, m, s = 1500, 400, .25/252**.5; p = 0.; O=[];H=[];L=[];C=[]
    for _ in range(n):
        p += s*.5*rng.standard_normal(); w = p + np.r_[0, np.cumsum(s*.75**.5/m**.5*rng.standard_normal(m))]; O.append(w[0]);H.append(w.max());L.append(w.min());C.append(w[-1]); p = w[-1]
    v = gk_vol(*map(np.exp, (O,H,L,C))); assert .235 < v < .26, f"got {v:.4f}, truth 0.25"
def test_scale():
    "Does not depend on the price level"
    a = np.array([[100., 102.], [101., 103.], [99., 101.], [100., 102.]]); assert abs(gk_vol(*a) - gk_vol(*(7*a))) < 1e-12
```
```sol
import numpy as np

def gk_vol(o, h, l, c):
    o, h, l, c = (np.log(np.asarray(x, float)) for x in (o, h, l, c))
    night = (o[1:] - c[:-1])**2
    day = .5 * (h[1:] - l[1:])**2 - (2 * np.log(2) - 1) * (c[1:] - o[1:])**2
    return float(np.sqrt(252 * (night + day).mean()))
```
! Work with log prices. The first day has no previous close, so use it only as the reference for day 1.
?open hv8 communication
A client asks for "the" volatility of a share for a one-year option. Closing prices for ten years are available, one-month volatility is 18%, one-year 26%, ten-year 24%. Write your answer in one paragraph, with a number and an interval, and say what could change it.
* Gives a number that combines short and long horizons, with a reason
* Gives an interval that reflects estimation error and changing volatility
* Notes that the recent month matters less for a one-year horizon because volatility reverts
* Compares with implied volatility, if traded, and names the premium
* Mentions specific events or structural changes
> For a one-year horizon I would use about 24%, with a plausible range of 18% to 32%. The recent 18% carries little weight: shocks to volatility fade with a half-life of weeks to months, so most of the year will be governed by the long-run level. The one-year and ten-year figures are close together, each with a sampling error of about 1 point, but the realised volatility of a single future year varies by much more than that. If one-year options trade, their implied volatility is a better starting point, and would normally be one or two points higher than expected realised volatility. A takeover, a change in debt or a single product decision would make the history irrelevant.
?card
Standard error of a volatility estimate from $n$ returns.
> $\sigma/\sqrt{2n}$, larger with fat tails by a factor $\sqrt{1+\kappa/2}$.
?card
What do range-based estimators miss?
> Overnight gaps, and highs and lows between observations. Add the squared overnight return.
?card
Why is volatility easier to estimate than the mean return?
> More frequent sampling improves volatility. The mean depends only on the length of the period.
?recall Derive the precision of volatility
From memory: derive the standard error of an estimated volatility and compare it with that of the mean return over the same period.
* Variance of a squared normal is $2s^4$
* Averages to $2s^4/n$
* Applies the delta method to get $s/\sqrt{2n}$
* Compares with $\sigma/\sqrt Y$ for the annual mean
> $\Var(r^2)=3s^4-s^4=2s^4$, so $\operatorname{se}(\hat s^2)=s^2\sqrt{2/n}$ and by the delta method $\operatorname{se}(\hat s)=s/\sqrt{2n}$. With 252 days the relative error is 4.5%. The annual mean has standard error $\sigma/\sqrt Y$, which after one year is as large as the volatility itself and does not improve with finer sampling.
