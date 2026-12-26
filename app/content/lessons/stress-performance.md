---
title: Stress tests, scenarios and performance
mins: 85
sum: What if, and was it worth it? Building scenarios that hurt, finding the portfolio's weak spot, and judging results without being fooled.
pre: var-es, factor-models
out: Construct historical, hypothetical and reverse stress tests; Compute and test risk-adjusted measures; Correct a Sharpe ratio for smoothing, skew and selection
read: haugh-qrm ~ The notes on model risk and on scenario analysis. | harvey ~ For the selection problem in reported performance. | dsr ~ How to correct a Sharpe ratio for selection.
---
## Problem | The model said that it could not happen

Every large loss of the last forty years was "impossible" according to the risk report of the day before. On 19 October 1987 the S&P 500 fell 20%. In 2008 mortgage securities rated AAA lost most of their value. In January 2015 the Swiss franc rose by about 20% within minutes, after three years behind a fixed limit.

Statistical measures describe the past and assume that it continues. A **stress test** asks a different question: suppose this happened, however unlikely, what would we lose, and would we survive? The companion question comes afterwards. Given the risks that were taken, was the result good? Both need a clear head about what numbers can and cannot show.

## Mathematics | Scenarios and ratios

:::def Kinds of stress test
**Historical:** apply the market moves of a past crisis to today's positions. **Hypothetical:** design a move. **Reverse:** start from a loss that would be fatal and find the most plausible scenario that causes it.
:::

If only some factors are shocked, the others should move consistently. For factors with covariance $\Sigma$, shock group 1 by $s_1$ and set the rest to their conditional expectation:
$$s_2=\Sigma_{21}\Sigma_{11}^{-1}s_1.$$
To model a crisis, use a covariance matrix from crisis periods.

| Measure | Definition | Blind to |
|---|---|---|
| Sharpe ratio | $\bar r_e/\sigma$ | tail shape, exposure to factors |
| Sortino ratio | $\bar r_e/\sigma_{down}$ | rare losses not yet seen |
| Information ratio | $\alpha/\sigma_\varepsilon$ | choice of benchmark |
| Maximum drawdown | largest fall from a peak | grows with the length of the record |
| Calmar ratio | return / drawdown | very noisy |

:::thm Uncertainty of a Sharpe ratio (Lo 2002, Mertens 2002)
For per-period SR estimated from $n$ returns with skewness $g_3$ and kurtosis $g_4$,
$$\Var(\widehat{\text{SR}})\approx\frac1n\Big(1-g_3\,\text{SR}+\frac{g_4-1}4\text{SR}^2\Big).$$
:::

Negative skewness raises the uncertainty, and strategies that sell insurance have both a high Sharpe ratio and strongly negative skewness.

## Derivation | The worst plausible day, and smoothed returns

:::derive The most dangerous scenario of a given plausibility
-- Define plausibility
Factor moves $x\sim\N(0,\Sigma)$. All scenarios with $x^\top\Sigma^{-1}x=k^2$ are equally plausible.
-- Maximise the loss
The portfolio loses $-\delta^\top x$ with sensitivities $\delta$. Maximise it subject to $x^\top\Sigma^{-1}x=k^2$.
-- Lagrange
$-\delta=2\lambda\Sigma^{-1}x$, so $x\propto-\Sigma\delta$.
-- Scale
$$x^*=-k\,\frac{\Sigma\delta}{\sqrt{\delta^\top\Sigma\delta}},\qquad\text{loss}^*=k\sqrt{\delta^\top\Sigma\delta}.$$
-- Read it
The worst loss is $k$ times portfolio volatility, which we already knew. The *scenario* is new: it tells you which story hurts you. If it reads "stocks fall, rates rise and the dollar strengthens", you know what to discuss.
-- Reverse stress
Set the loss to the fatal amount and solve for $k$. If $k$ is 3 you have a problem. If it is 12 you have a different one: your $\Sigma$ is too calm.
:::

:::derive How smoothing inflates a Sharpe ratio
-- Model stale prices
Reported return $r_t^o=\theta r_t+(1-\theta)r_{t-1}$, where $r$ is the true return.
-- Compare means and variances
The mean is unchanged. The variance is $(\theta^2+(1-\theta)^2)\sigma^2<\sigma^2$.
-- Take the ratio
$\text{SR}^o=\text{SR}/\sqrt{\theta^2+(1-\theta)^2}$. For $\theta=0.5$ it is too high by 41%.
-- Find the fingerprint
Smoothing creates positive autocorrelation, $\rho_1=\frac{\theta(1-\theta)}{\theta^2+(1-\theta)^2}$, up to 0.5. A liquid strategy has nearly none. Correct with the **long-run** variance $\sigma^2_o(1+2\sum\rho_k)$.
:::

## Worked example | A scenario with consistent moves

A portfolio gains 1.2 million per 1% rise in stocks and loses 0.5 million for a rise of 10 basis points in yields. The scenario: stocks fall 15%. What will yields do?

In a sample of crisis days: volatility of stocks 3%, volatility of yields 9 basis points, correlation 0.4 (yields fall when stocks fall).

- Conditional yield move: $\rho\frac{\sigma_y}{\sigma_s}\times(-15)=0.4\times\frac93\times(-15)=-18$ basis points.
- Loss: $-15(1.2)+1.8(0.5)=-18+0.9=-17.1$ million.
- Now assume inflation worries, with correlation −0.4: yields *rise* by 18 points and the loss is 18.9 million.

The sign of one correlation decides whether bonds protect you. In 2008 they did. In 2022 they did not.

## Experiment | Good, lucky, or smoothed?

:::fig sharpe-luck

All strategies have the same true Sharpe ratio. Look at the spread after three years. Then turn on smoothing.

## Python | Crises applied, performance judged

```python Historical scenarios on an industry portfolio
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
f = fl.load("french_monthly"); X = f.loc[:, "NoDur":"Other"]
books = pd.DataFrame({"equal": np.full(12, 1/12), "defensive": [.3, 0, 0, 0, 0, 0, .15, .3, 0, .25, 0, 0], "growth": [0, .1, 0, 0, 0, .6, 0, 0, .1, .2, 0, 0], "banks and oil": [0, 0, 0, .5, 0, 0, 0, 0, 0, 0, .5, 0]}, index=X.columns)
crises = {"1973-74 oil and inflation": ("1973-10", "1974-09"), "1987 crash": ("1987-09", "1987-11"), "2000-02 technology": ("2000-09", "2002-09"), "2007-09 banks": ("2007-11", "2009-02")}
tab = pd.DataFrame({name: ((1 + X[a:b]).prod() - 1)@books for name, (a, b) in crises.items()}).T; tab["market"] = [(1 + f.MktRF[a:b] + f.RF[a:b]).prod() - 1 for a, b in crises.values()]
(100*tab).round(0)
```

No portfolio is safe in every row. Banks and oil lost least in the technology crash and most in the banking crisis, and growth the other way round. A single "crisis" scenario would have misled you about both.

```python The scenario that this portfolio should fear
S = X["1970":].cov()*1.; d = books["banks and oil"].values; v = np.sqrt(d@S.values@d)
x = -3*S.values@d/v; print(f"three-sigma month: loss {3*v:.1%}"); print((100*pd.Series(x, X.columns)).round(1).to_string())
```

```python Judging Sharpe ratios honestly
def sharpe_report(r, trials=1, per=12):
    r = np.asarray(r); n = len(r); s = r.mean()/r.std(ddof=1); z = (r - r.mean())/r.std(); g3, g4 = (z**3).mean(), (z**4).mean()
    se = np.sqrt((1 - g3*s + (g4-1)/4*s*s)/n); rho = fl.autocorr(r, 6)[1:]; adj = s/np.sqrt(max(1 + 2*(rho*(1 - np.arange(1, 7)/7)).sum(), .1))
    from scipy.stats import norm
    e = .5772; hurdle = se*((1-e)*norm.ppf(1-1/trials) + e*norm.ppf(1-1/(trials*np.e))) if trials > 1 else 0          # expected best of N with no skill
    return {"Sharpe": s*per**.5, "se": se*per**.5, "skew": g3, "lag-1 corr": rho[0], "Sharpe, long-run risk": adj*per**.5, "P(true SR > hurdle)": norm.cdf((s - hurdle)/se)}
rng = np.random.default_rng(1); m = f.MktRF["1990":].values; put = .030 - np.maximum(-.03 - m, 0)*3                # sells insurance against monthly falls beyond 3%
smooth = .4*m + .35*np.r_[0, m[:-1]] + .25*np.r_[0, 0, m[:-2]]
pd.DataFrame({"market": sharpe_report(m), "sells crash insurance": sharpe_report(put), "market, smoothed prices": sharpe_report(smooth), "best of 50 tries": sharpe_report(f.Mom["1990":], 50)}).T.round(2)
```

The second strategy looks far better than the market, with a skewness below −4 and a worst month near −40%. Its high ratio is the price of that risk. The third is simply the market, reported late: correcting for its autocorrelation brings it back. The last column corrects for the number of attempts. It is the idea behind the **deflated Sharpe ratio** of Bailey and López de Prado.

## Validation | Do the formulas hold?

```python Standard errors, smoothing and the best of many
n = 120; R = .01 + .04*rng.standard_normal((20000, n)); s = R.mean(1)/R.std(1, ddof=1)
print("se of Sharpe, normal: simulated", s.std().round(4), " formula", np.sqrt((1 + .5*.25**2)/n).round(4))
E = rng.exponential(1, (20000, n)); R = .01 + .04*(1 - E); s = R.mean(1)/R.std(1, ddof=1)
print("se with skewness -2 : simulated", s.std().round(4), " formula", np.sqrt((1 + 2*.25 + (9-1)/4*.25**2)/n).round(4))
r = .01 + .04*rng.standard_normal(200_000); o = .5*r[1:] + .5*r[:-1]; print("smoothing inflates by", round((o.mean()/o.std())/(r.mean()/r.std()), 3), " theory", round(2**.5, 3))
best = (rng.standard_normal((20000, 50))/np.sqrt(n)).max(1).mean(); from scipy.stats import norm; print("expected best of 50 with no skill, annual Sharpe", (best*12**.5).round(2), " formula", round(((1-.5772)*norm.ppf(1-1/50) + .5772*norm.ppf(1-1/(50*np.e)))/n**.5*12**.5, 2))
```

## Interpretation | From numbers to decisions

- **A stress test should lead to an action:** a limit, a hedge, or a written acceptance.
- **Ask for the story and the number.** People act on "a repeat of 1973" more than on "3.2 sigma".
- **Performance has error bars.** A Sharpe ratio of 0.8 over five years is 0.8 ± 0.9.

## Limits | Imagination and hindsight

- **Scenarios are drawn from memory.** The next crisis will use a channel that no one tested.
- **Second-round effects.** Others will sell the same assets at the same time.
- **Ratios can be gamed,** by selling tails, smoothing prices, or choosing the period.

## Assessment

:::quiz stress-performance

=== questions
?mc sp1 1 scenarios
You shock stocks by −20% and leave all other factors unchanged. The main weakness of this scenario is that
* other factors would move too, and may add to or offset the loss
- 20% is too large to be plausible
- historical scenarios are always better
- it cannot be computed for options
> Use conditional moves, preferably with crisis correlations, and test alternative signs.
?mc sp2 1 smoothing
A fund of illiquid loans reports a Sharpe ratio of 2.5 and a lag-one autocorrelation of 0.45. The most likely explanation is that
* prices are updated slowly, so reported volatility is too low
- the manager times the market well
- the fund uses leverage
- the loans are riskless
> Autocorrelation is the fingerprint of smoothing. Compute risk from the long-run variance or from longer periods.
?mc sp3 1 drawdowns
Fund A (20 years) had a maximum drawdown of 30%, and fund B (3 years) one of 15%. We can conclude
* nothing directly, because the expected maximum drawdown grows with the length of the record
- that B has half the risk of A
- that B has better risk control
- that A has a lower Sharpe ratio
> Compare over the same dates, or compare volatilities.
?num sp4 conditional scenarios | 0.5*2/1.5*(-6) | 0.01
Factor A has volatility 1.5% and factor B 2%, with correlation 0.5. If A falls by 6%, what is the expected move of B in percent?
> $\rho\frac{\sigma_B}{\sigma_A}(-6)=0.5\times1.333\times(-6)=-4$.
?num sp5 Sharpe ratios | sqrt((1+0.5*(1/3.4641016)**2)/60)*3.4641016 | 0.01
A strategy has an annual Sharpe ratio of 1.0 from 60 monthly returns (normal). What is the standard error of the annual Sharpe ratio?
> Monthly SR is 0.289. $\sqrt{(1+0.0417)/60}=0.132$, times $\sqrt{12}$ gives 0.456.
?expr sp6 smoothing | s,a | s/(a^2+(1-a)^2)^0.5
Reported returns are $a\,r_t+(1-a)r_{t-1}$. The true Sharpe ratio is $s$. What is the reported one?
> The mean is unchanged and the variance is multiplied by $a^2+(1-a)^2$.
?code sp7 3 reverse stress testing | The most plausible path to ruin
Write `reverse_stress(delta, S, loss)`: the factor scenario $x$ with the smallest $x^\top\Sigma^{-1}x$ for which the portfolio with sensitivities `delta` loses exactly `loss`. Return `(x, k)` with $k=\sqrt{x^\top\Sigma^{-1}x}$.
```starter
import numpy as np

def reverse_stress(delta, S, loss):
    # your code here
    ...
```
```tests
import numpy as np
S = np.array([[.04, .01, 0], [.01, .09, -.02], [0, -.02, .0225]]); d = np.array([1., 2., -1.])
def test_loss():
    "The scenario produces the loss"
    x, k = reverse_stress(d, S, .8); assert abs(d@x + .8) < 1e-12, f"profit {d@x:.4f}, expected -0.8"
def test_distance():
    "k is the distance of the scenario"
    x, k = reverse_stress(d, S, .8); assert abs(k - np.sqrt(x@np.linalg.solve(S, x))) < 1e-10
def test_minimal():
    "No random scenario with the same loss is more plausible"
    x, k = reverse_stress(d, S, .8); rng = np.random.default_rng(0)
    for _ in range(500):
        y = rng.normal(size=3); y = y*(-.8/(d@y)); assert np.sqrt(y@np.linalg.solve(S, y)) >= k - 1e-9
```
```sol
import numpy as np

def reverse_stress(delta, S, loss):
    delta = np.asarray(delta, float)
    var = delta @ S @ delta
    x = -loss * S @ delta / var
    return x, float(loss / np.sqrt(var))
```
! Minimise $x^\top\Sigma^{-1}x$ subject to $\delta^\top x=-\text{loss}$ with one Lagrange multiplier.
?open sp8 due diligence
A fund presents five years of returns: Sharpe ratio 1.9, worst month −1.2%, correlation with stocks 0.1. Write your list of checks, with the statistic you would compute for each and the result that would make you walk away.
* Autocorrelation of returns, and risk from longer periods
* Skewness, exposure to options or credit, behaviour in months of large market falls
* Standard error of the Sharpe ratio and selection among the manager's funds
* Factor regression including lagged market returns
* Operational checks: valuation, administrator, liquidity terms
> (1) Autocorrelation up to three lags. Above 0.3, prices are smoothed: recompute with quarterly returns. (2) Regress on current and three lagged market returns and add up the betas. If their sum is 0.6 and not 0.1, the low correlation is an artefact. (3) Skewness and returns in the ten worst market months. If all losses fall there, the fund sells insurance. (4) Standard error: about 0.7 for five years, so 1.9 is clearly positive but not precisely known, and I would ask how many funds the firm has closed. (5) Who sets the prices? If the manager values illiquid positions himself, I stop there. I would also stop if leverage or the largest five positions are not disclosed.
?card
Expected move of other factors given a shock to some.
> $s_2=\Sigma_{21}\Sigma_{11}^{-1}s_1$, with $\Sigma$ from comparable conditions.
?card
How does negative skewness affect the standard error of a Sharpe ratio?
> It raises it: $\Var\approx\frac1n(1-g_3\text{SR}+\frac{g_4-1}4\text{SR}^2)$.
?card
What is the fingerprint of smoothed prices?
> Positive autocorrelation. The Sharpe ratio is inflated because short-term volatility is too low.
?recall The worst plausible scenario
From memory: derive the scenario of given plausibility that maximises a portfolio's loss and explain what it adds to a volatility number.
* Defines plausibility by $x^\top\Sigma^{-1}x=k^2$
* Uses a Lagrange multiplier to get $x\propto-\Sigma\delta$
* Scales it and finds the loss $k\sigma_p$
* Explains the value of the scenario's direction, and the reverse stress test
> Maximise $-\delta^\top x$ on the ellipsoid. The condition gives $x=-\Sigma\delta/(2\lambda)$ up to sign, scaled to $x^*=-k\Sigma\delta/\sqrt{\delta^\top\Sigma\delta}$ with loss $k\sqrt{\delta^\top\Sigma\delta}$. The size is only a multiple of volatility. The direction shows which combination of moves hurts most. Fixing the loss and solving for $k$ measures how far away disaster is.
