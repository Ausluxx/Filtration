---
title: Statistical inference and hypothesis testing
mins: 105
sum: What a finite sample can and cannot tell you. Standard errors, likelihood, p-values, power, and why most backtests prove less than they seem to.
pre: random-variables, optimisation
out: Attach a standard error to any estimate; Derive maximum likelihood estimates and their precision; Compute how many years of data a claim needs; Correct for having tried many ideas
read: mit1805 ~ Units on estimation, confidence intervals and testing, with solved problem sets. | harvey ~ Read it after the section on multiple testing: the same argument applied to published factors.
---
## Problem | A strategy earned 8% a year. Did it?

A manager shows ten years of monthly returns above cash. The average is 8.2% a year with 15.7% volatility. Is that skill, or could a strategy with no edge at all have produced it?

The data cannot say "yes" or "no". They can say how surprising such a record would be if the true average were zero. The ratio of the average to its standard error is 1.65. A strategy with no edge does at least this well about 5% of the time. Among a hundred worthless strategies, five will look like this one, and those five are the ones you will be shown.

Inference is the discipline of saying exactly this much and no more.

## Mathematics | Estimators and their errors

A **parameter** $\theta$ is a fixed unknown number. An **estimator** $\hat\theta$ is a function of the sample, so it is random: another sample would give another value.

:::def Bias, standard error, mean squared error
$\operatorname{bias}=\E[\hat\theta]-\theta$. The standard error is the standard deviation of $\hat\theta$ across samples. The mean squared error combines them: $\E[(\hat\theta-\theta)^2]=\operatorname{bias}^2+\Var(\hat\theta)$.
:::

For the mean of $n$ independent observations with standard deviation $\sigma$ the standard error is $\sigma/\sqrt n$. By the central limit theorem $\hat\theta$ is approximately normal in large samples, which gives the 95% **confidence interval** $\hat\theta\pm1.96\,\widehat{\text{se}}$. The interval is random and the parameter is not: 95% of intervals built this way contain $\theta$.

:::def Test, p-value, errors, power
Fix a null hypothesis $H_0$ and a statistic $T$ whose distribution under $H_0$ is known. The **p-value** is the probability under $H_0$ of a value at least as extreme as the one observed. Rejecting when $p<\alpha$ gives a false alarm with probability $\alpha$ (type I error). The **power** is the probability of rejecting when a specific alternative is true.
:::

A p-value is *not* the probability that $H_0$ is true. That would need a prior, as in [[lesson-probability|Bayes' rule]].

## Derivation | Likelihood, precision and sample size

:::derive Maximum likelihood for a normal sample
-- Write the log-likelihood
For independent $x_i\sim\N(\mu,\sigma^2)$,
$$\ell(\mu,\sigma^2)=-\tfrac n2\ln(2\pi\sigma^2)-\frac1{2\sigma^2}\sum(x_i-\mu)^2.$$
-- Differentiate and solve
$\partial_\mu\ell=\frac1{\sigma^2}\sum(x_i-\mu)=0$ gives $\hat\mu=\bar x$. $\partial_{\sigma^2}\ell=0$ gives $\hat\sigma^2=\frac1n\sum(x_i-\bar x)^2$. The divisor is $n$ and not $n-1$, so the variance estimate is slightly biased.
-- Read the precision from the curvature
$-\partial^2_\mu\ell=n/\sigma^2$. A sharply peaked likelihood means a precise estimate. In general
$$\Var(\hat\theta)\approx\big(-\ell''(\hat\theta)\big)^{-1},$$
which here gives $\sigma^2/n$, as expected. This one formula supplies the standard errors for GARCH, for regression and for almost every model you will fit.
:::

:::derive How many years does a Sharpe ratio need?
-- Express the t-statistic through the Sharpe ratio
With annual excess mean $m$, volatility $s$ and $Y$ years, $t=\dfrac{m}{s/\sqrt Y}=\text{SR}\sqrt Y$. Sampling more often does not help: monthly data give $\sqrt{12Y}$ observations but a monthly Sharpe ratio smaller by $\sqrt{12}$.
-- Ask for significance
$t>2$ requires $Y>4/\text{SR}^2$. For $\text{SR}=0.4$ that is 25 years.
-- Ask for power as well
A true Sharpe ratio of 0.4 over 25 years gives $t$ centred on 2, so half of all such samples fall short. For 80% power we need $\text{SR}\sqrt Y\approx1.96+0.84=2.8$, so $Y\approx7.8/\text{SR}^2=49$ years.
:::

:::derive The price of trying twenty ideas
-- Assume that nothing works
Each of $m$ independent tests has a false-alarm rate of 5%.
-- Compute the chance of at least one success
$1-0.95^m$. For $m=20$ this is 64%.
-- Correct the threshold
**Bonferroni:** test each at $\alpha/m$. For $m=20$ the two-sided threshold rises from 1.96 to 3.02. It is simple and strict, and it remains valid when the tests are dependent.
:::

## Worked example | The equity premium, and one year of it

**Sixty-eight years.** Monthly US market returns above cash, 1949 to March 2017: $n=819$, mean 0.645%, standard deviation 4.241%.
$$\text{se}=\frac{4.241}{\sqrt{819}}=0.148\%,\qquad t=\frac{0.645}{0.148}=4.36.$$
Annualised: 7.7% with a 95% interval from 4.3% to 11.2%. Zero is firmly rejected. But look at the interval. After 68 years we still do not know whether the premium is 5% or 10%, and that difference decides most investment plans.

**One year.** Twelve months with mean 1.50% and standard deviation 2.97% give $t=1.75$. With 11 degrees of freedom the 5% two-sided critical value is 2.20. An 18% annualised premium, and no conclusion.

## Experiment | Watch a true edge hide

:::fig power

Set the Sharpe ratio to zero and note how many of the forty simulated track records look "significant". Then raise it to 0.4 and lengthen the history until most of them do.

## Python | Test the premium, then the ideas you did not mention

```python Two standard errors and an interval
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy import stats
import filtration as fl
f = fl.load("french_monthly")
def summary(x):
    n, m, s = len(x), x.mean(), x.std(ddof=1); se = s/np.sqrt(n); t = m/se
    return [n, 12*m, np.sqrt(12)*s, t, 2*stats.t.sf(abs(t), n-1), 12*(m-1.96*se), 12*(m+1.96*se)]
rows = {"market": f.MktRF, "market, last 10y": f.MktRF[-120:], "size": f.SMB, "value": f.HML, "value, since 1983": f.HML["1983":], "momentum": f.Mom}
pd.DataFrame({k: summary(v) for k, v in rows.items()}, index=["n", "mean", "vol", "t", "p", "low", "high"]).T.round(4)
```

```python The best of twenty worthless strategies
rng = np.random.default_rng(0)
trials = 5000
r = rng.normal(0, 0.04, (trials, 20, 120))            # 20 strategies, 10 years, no edge
t = r.mean(-1)/(r.std(-1, ddof=1)/np.sqrt(120))
best = t.max(axis=1)
print("P(best t > 1.96) =", (best > 1.96).mean().round(3), "   one-sided theory", round(1 - .975**20, 3))
print("P(best t > 3.02) =", (best > 3.02).mean().round(3))
plt.hist(best, 50); plt.axvline(1.96, color="k", ls="--"); plt.title("t-statistic of the best of 20 strategies with no edge");
```

The *typical* best strategy has a t-statistic near 1.9. A research team that reports only its winner will be "significant" about 40% of the time while discovering nothing.

## Validation | Does the test have the size it claims?

```python Size and power by simulation, with normal and fat-tailed data
def reject(mean, n, draw, reps=20000):
    x = mean + draw((reps, n)); t = x.mean(1)/(x.std(1, ddof=1)/np.sqrt(n))
    return (np.abs(t) > stats.t.ppf(.975, n-1)).mean()
normal = lambda s: rng.standard_normal(s)
fat = lambda s: rng.standard_t(3, s)/np.sqrt(3)
for n in (12, 60, 240):
    print(f"n={n:3d}  size normal {reject(0, n, normal):.3f}  size fat tails {reject(0, n, fat):.3f}  power at monthly SR 0.115: {reject(.115, n, normal):.3f}")
```

A monthly Sharpe ratio of 0.115 is 0.4 a year. The size stays close to 5% even with fat tails. The power is the disappointing column: about 42% after twenty years.

```python What clustering does to a standard error
e = rng.standard_normal((4000, 600)); x = np.zeros_like(e)
for i in range(1, 600): x[:, i] = .3*x[:, i-1] + e[:, i]          # autocorrelated returns, true mean zero
naive = np.array([fl.ols(v, np.zeros((600, 0)))["t"][0] for v in x[:1000]])
robust = np.array([fl.ols(v, np.zeros((600, 0)), lags=12)["t"][0] for v in x[:1000]])
print("false alarms, naive", (abs(naive) > 1.96).mean(), "  Newey-West", (abs(robust) > 1.96).mean())
```

Autocorrelation leaves fewer independent observations than you counted. The naive test raises false alarms about three times too often.

## Interpretation | Sentences you may and may not write

| The numbers | Fair | Not fair |
|---|---|---|
| $p=0.03$ | "Such a result would be unusual without an effect" | "There is a 97% chance that the effect is real" |
| $p=0.20$ | "The data do not settle it" | "There is no effect" |
| $t=2.1$, after 50 trials | "Expected by chance alone" | "Significant" |
| interval 0.1% to 9% | "Positive, size unknown" | "The premium is 4.5%" |

Report the estimate, its interval and the number of things you tried. The p-value alone hides all three.

## Limits | Assumptions behind the tables

- **Independence and stability.** Markets change. A test on 1949 to 2017 assumes that one mean applies throughout.
- **Selection.** Failed funds vanish, and published factors are the ones that worked. No formula repairs data that were chosen for you.
- **Statistical is not economic.** With enough data a premium of 0.1% is significant and useless after costs.

## Assessment

:::quiz inference

=== questions
?mc if1 1 p-values
A backtest has a p-value of 0.02. This means that
* if there were no edge, a result at least this strong would appear about 2% of the time
- there is a 2% probability that the strategy has no edge
- there is a 98% probability that the strategy will make money
- 2% of the returns were due to luck
> The p-value conditions on the null hypothesis. Turning it into a probability that the null is true needs a prior.
?mc if2 1 confidence intervals
You double the number of independent observations. The width of a 95% confidence interval
* falls by about 29%
- halves
- falls by about 5%
- does not change, because the level is still 95%
> The width is proportional to $1/\sqrt n$, and $1/\sqrt2=0.707$.
?mc if3 1 sampling frequency
You switch from monthly to daily data over the same ten years. The precision of the estimated annual *mean* return
* hardly changes, because it depends on the span of years
- improves by a factor of about $\sqrt{21}$
- improves by a factor of about 21
- gets worse, because daily returns are noisier
> $t=\text{SR}\sqrt Y$ involves years and not observations. For *volatility*, more frequent data help a great deal.
?num if4 t-statistics | 0.5*sqrt(16) | 0.01
A strategy has a true annual Sharpe ratio of 0.5. What is the expected t-statistic of its mean after 16 years?
> $t=\text{SR}\sqrt Y=0.5\times4=2$.
?num if5 multiple testing | 1-0.95**14 | 0.003
You test 14 independent worthless signals at the 5% level. What is the probability of at least one false discovery?
> $1-0.95^{14}=0.512$.
?expr if6 sample size | s,z | (z/s)^2
How many years of data are needed for a strategy with annual Sharpe ratio $s$ to have an expected t-statistic of $z$?
> $s\sqrt Y=z$ gives $Y=(z/s)^2$.
?code if7 3 maximum likelihood | Standard errors from the curvature of a likelihood
Write `mle_exponential(x)` for independent observations with density $\lambda e^{-\lambda x}$. Return `(lam, se)`, where `lam` maximises the likelihood and `se` comes from the second derivative of the log-likelihood.
```starter
import numpy as np

def mle_exponential(x):
    x = np.asarray(x, float)
    # your code here
    ...
```
```tests
import numpy as np
def test_estimate():
    "The estimate is one over the mean"
    lam, se = mle_exponential([1, 2, 3]); assert abs(lam - .5) < 1e-12, f"got {lam}"
def test_se():
    "The standard error matches the curvature"
    lam, se = mle_exponential([1, 2, 3]); assert abs(se - .5/3**.5) < 1e-12, f"got {se}, expected {.5/3**.5:.6f}"
def test_coverage():
    "95% intervals cover the truth about 95% of the time"
    rng = np.random.default_rng(0); hit = 0
    for _ in range(2000):
        lam, se = mle_exponential(rng.exponential(1/3., 200)); hit += abs(lam - 3) < 1.96*se
    assert .93 < hit/2000 < .97, f"coverage {hit/2000:.3f}"
```
```sol
import numpy as np

def mle_exponential(x):
    x = np.asarray(x, float); n = len(x)
    lam = 1 / x.mean()                 # n/lam - sum(x) = 0
    se = lam / np.sqrt(n)              # the curvature is -n/lam**2
    return lam, se
```
! $\ell(\lambda)=n\ln\lambda-\lambda\sum x_i$. Differentiate twice.
?open if8 research design
A colleague reports a stock-selection signal with $t=2.4$ on 15 years of monthly data and wants to trade it. Write the five questions you would ask before agreeing, and say what answer would change your mind for each.
* How many variants were tried, with an adjusted threshold
* Whether the standard error allows for autocorrelation or overlapping returns
* Whether the universe includes delisted stocks and only information available at the time
* What the size of the effect is after trading costs, with an interval
* Whether it holds out of sample, in sub-periods or in other markets
> (1) How many signals and settings were tested? With 20, a threshold near 3 is appropriate and 2.4 fails. (2) Do holding periods overlap? If so, ask for Newey-West or non-overlapping results. (3) Are delisted stocks and release dates handled? If not, the test must be redone before discussing its result. (4) What is the net return with its interval? If the lower end is below costs there is nothing to trade yet. (5) Was any period left untouched? A pre-declared test on it, or on another market, is worth more than any adjustment.
?card
State the standard error of a mean, and the t-statistic in terms of Sharpe ratio and years.
> $\sigma/\sqrt n$, and $t=\text{SR}\sqrt Y$.
?card
What is a p-value, in one sentence?
> The probability, if the null hypothesis were true, of a result at least as extreme as the one observed.
?card
Where do standard errors come from in maximum likelihood?
> From the curvature at the maximum: $\Var(\hat\theta)\approx(-\ell''(\hat\theta))^{-1}$.
?card
You test 20 ideas at 5%. Chance of at least one false discovery, and the Bonferroni threshold?
> $1-0.95^{20}=64\%$. Test each at 0.25%, which is $|t|>3.02$.
?recall How long must a track record be?
From memory: derive the number of years needed to detect a given Sharpe ratio, first for expected significance and then with 80% power. Explain why daily data do not help.
* Writes $t=\bar r/(s/\sqrt n)$ and converts it to $\text{SR}\sqrt Y$
* Gives $Y=4/\text{SR}^2$ for an expected $t$ of 2
* Explains that half the samples still fail, and uses about 2.8 for 80% power
* Explains that the period cancels: more observations, but a smaller Sharpe ratio per period
> With $n$ periods per year for $Y$ years, the per-period Sharpe ratio is $\text{SR}/\sqrt n$ and there are $nY$ observations, so $t=\text{SR}\sqrt Y$, whatever $n$. Expecting $t=2$ needs $Y=4/\text{SR}^2$. The estimate is then as likely to fall below 2 as above. For 80% power centre it at $1.96+0.84=2.8$, so $Y=7.8/\text{SR}^2$.
