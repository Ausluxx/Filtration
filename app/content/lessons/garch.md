---
title: GARCH and conditional volatility
mins: 95
sum: Volatility that remembers. The model, its likelihood, its forecasts, and how to tell whether it is any good.
pre: time-series, historical-volatility
out: Derive the properties of GARCH(1,1) and its forecasts; Write and maximise its likelihood; Compare volatility models with the right loss function
read: arch ~ The package documentation, for asymmetric and fat-tailed versions. | mit18642 ~ The volatility modelling lecture.
---
## Problem | Calm follows calm

Look at a chart of daily returns. You cannot predict the sign of tomorrow's return. But large moves come in groups. The correlation between today's and tomorrow's return is near zero, while the correlation between their absolute values is 0.2 to 0.3 and fades over months.

A bank must set a risk limit for tomorrow, not for the average day. A constant volatility is too low in a crisis and too high in calm times. Robert Engle's ARCH model (1982) and Tim Bollerslev's GARCH (1986) made volatility itself a forecastable quantity. The idea earned a Nobel prize and is one line long.

## Mathematics | One line

:::def GARCH(1,1)
$$r_t=\mu+\sqrt{h_t}\,z_t,\qquad h_t=\omega+\alpha\,(r_{t-1}-\mu)^2+\beta h_{t-1},$$
with $z_t$ independent, mean 0, variance 1, and $\omega>0$, $\alpha,\beta\ge0$, $\alpha+\beta<1$.
:::

$h_t$ is known at time $t-1$: it is the **conditional variance**. The three terms are a floor, the news of yesterday, and memory.

:::thm Properties
- Unconditional variance: $\bar h=\dfrac{\omega}{1-\alpha-\beta}$.
- Returns are uncorrelated. Squared returns follow an ARMA(1,1) with persistence $\alpha+\beta$.
- Even with normal $z_t$, returns have fat tails: kurtosis $=3\,\dfrac{1-(\alpha+\beta)^2}{1-(\alpha+\beta)^2-2\alpha^2}$ if the denominator is positive.
:::

EWMA (RiskMetrics) is the special case $\omega=0$, $\alpha=1-\lambda$, $\beta=\lambda$. It has no long-run level: every shock is permanent in the forecast.

**Asymmetry.** For equities, bad news raises volatility more than good news. GJR-GARCH adds $\gamma\,\mathbf 1_{\{r_{t-1}<\mu\}}(r_{t-1}-\mu)^2$.

## Derivation | Forecasts and likelihood

:::derive Long-run variance and the forecast
-- Take unconditional expectations
$\bar h=\omega+\alpha\bar h+\beta\bar h$, so $\bar h=\omega/(1-\alpha-\beta)$.
-- Rewrite around the mean
$h_{t+1}-\bar h=\alpha(\epsilon_t^2-\bar h)+\beta(h_t-\bar h)$ with $\epsilon=r-\mu$.
-- Forecast $k$ days ahead
Since $\E_t[\epsilon^2_{t+j}]=\E_t[h_{t+j}]$,
$$\E_t[h_{t+k}]=\bar h+(\alpha+\beta)^{k-1}(h_{t+1}-\bar h).$$
A straight decay to the long-run level with half-life $\ln\frac12/\ln(\alpha+\beta)$.
-- Add up over a horizon
$$\sum_{k=1}^H\E_t[h_{t+k}]=H\bar h+\frac{1-(\alpha+\beta)^H}{1-\alpha-\beta}(h_{t+1}-\bar h).$$
The volatility for a month is *not* today's volatility times $\sqrt{21}$ unless today is average.
:::

:::derive The likelihood
-- Factorise by conditioning
$f(r_1,\dots,r_n)=\prod_tf(r_t\mid\F_{t-1})$. Given the past, $r_t$ is $\N(\mu,h_t)$.
-- Take logs
$$\ell=-\tfrac12\sum_t\Big[\ln(2\pi)+\ln h_t+\frac{\epsilon_t^2}{h_t}\Big].$$
-- See what each term does
$\ln h_t$ punishes forecasts that are too high, and $\epsilon_t^2/h_t$ those that are too low.
-- Know what it is good for
Even if $z$ is not normal, maximising this function gives consistent estimates (**quasi**-maximum likelihood). The standard errors must then be corrected.
-- Notice the loss function
Up to constants the summand is QLIKE, $\ln h+\epsilon^2/h$. It is the natural way to compare volatility forecasts: it ranks them correctly even though we observe only the noisy proxy $\epsilon^2$.
:::

## Worked example | A shock and its aftermath

Parameters (daily, returns in percent): $\omega=0.02$, $\alpha=0.10$, $\beta=0.88$. Persistence 0.98.

- Long-run variance $0.02/0.02=1.0$: 1% a day, 15.9% a year. Half-life $\ln0.5/\ln0.98=34$ days.
- Yesterday's variance was 1.0 and the return was −5%. Today: $h=0.02+0.10(25)+0.88(1.0)=3.40$, so 1.84% a day. One bad day nearly doubles volatility.
- Expected in 21 days: $1+0.98^{20}(2.40)=1+0.668(2.40)=2.60$, or 1.61%.
- Variance for the next 21 days: $21+\frac{1-0.98^{21}}{0.02}(2.40)=21+17.29(2.40)=62.5$, so 7.9% for the month. Scaling today's number gives $1.84\sqrt{21}=8.4\%$, too high, and the long-run level gives 4.6%, much too low.

## Experiment | Drop a shock into the model

:::fig garch-shock

Move weight from $\beta$ to $\alpha$ with the sum fixed. The reaction becomes sharper, and the fade has the same half-life.

## Python | Estimate, forecast, compare

```python Maximum likelihood from scratch, with an asymmetric version
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.optimize import minimize
import filtration as fl
d = fl.load("spx_vix"); r = 100*np.log(d.spx).diff().dropna(); x = (r - r.mean()).values; n = len(x)
def filt(p, x):
    w, a, b, g = p; h = np.empty(len(x)); h[0] = x.var(); s = x*x; k = s*(a + g*(x < 0))
    for t in range(1, len(x)): h[t] = w + k[t-1] + b*h[t-1]
    return h
def nll(q, x, asym):
    p = np.r_[q, 0] if not asym else q
    if p[0] <= 0 or min(p[1], p[2], p[3]) < 0 or p[1] + p[2] + p[3]/2 >= .9999: return 1e10
    h = filt(p, x); return .5*(np.log(2*np.pi*h) + x*x/h).sum()
g1 = minimize(nll, [.02, .1, .87], (x, False), method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-6, maxiter=4000))
g2 = minimize(nll, [.02, .02, .87, .15], (x, True), method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-6, maxiter=6000))
for name, o in (("GARCH", g1), ("GJR", g2)):
    p = np.r_[o.x, 0][:4]; per = p[1] + p[2] + p[3]/2; print(f"{name:6s} omega {p[0]:.4f} alpha {p[1]:.3f} beta {p[2]:.3f} gamma {p[3]:.3f}   persistence {per:.4f}  long-run vol {np.sqrt(252*p[0]/(1-per)):.1f}%  log-lik {-o.fun:.1f}")
print("likelihood ratio for asymmetry:", round(2*(g1.fun - g2.fun), 1), " (5% critical value 3.84)")
```

```python The term structure of volatility forecasts
w, a, b = g1.x; lr = w/(1-a-b); H = np.arange(1, 253)
for t, lab in ((np.argmin(np.abs(d.index[1:] - pd.Timestamp("2020-03-16"))), "after 16 March 2020"), (n-1, "after the last day in the data")):
    h1 = w + a*x[t]**2 + b*filt([w, a, b, 0], x[:t+1])[-1]
    avg = lr + (1-(a+b)**H)/(1-a-b)*(h1-lr)/H; plt.plot(H, np.sqrt(252*avg), label=lab)
plt.axhline(np.sqrt(252*lr), color="k", ls="--", lw=1); plt.legend(); plt.xlabel("horizon in days"); plt.title("GARCH volatility forecast by horizon, % a year");
```

## Validation | Parameters, residuals, forecasts

```python Recovery, standardised residuals, and an out-of-sample contest
rng = np.random.default_rng(0); est = []
for _ in range(20):
    y = np.zeros(2500); h = 1.
    for t in range(2500): y[t] = np.sqrt(h)*rng.standard_normal(); h = .02 + .1*y[t]**2 + .88*h
    est.append(minimize(nll, [.05, .1, .8], (y, False), method="Nelder-Mead", options=dict(maxiter=1500)).x)
print("planted .02 .10 .88, mean estimate", np.mean(est, 0).round(3), " spread", np.std(est, 0).round(3))
z = x/np.sqrt(filt(np.r_[g1.x, 0], x)); print(f"Ljung-Box on squared returns p {fl.ljung_box(x**2, 20)[1]:.1e},  on squared standardised residuals p {fl.ljung_box(z**2, 20)[1]:.3f};  kurtosis of z {(z**4).mean()/(z**2).mean()**2:.2f}")
half = n//2; tr = x[:half]; F = {"constant": np.full(n-half, tr.var())}
F["EWMA .94"] = fl.ewma_var(x, .94)[half:]; F["rolling 60"] = pd.Series(x**2).rolling(60).mean().shift(1).values[half:]
q1 = minimize(nll, g1.x, (tr, False), method="Nelder-Mead").x; q2 = minimize(nll, g2.x, (tr, True), method="Nelder-Mead").x
F["GARCH"] = filt(np.r_[q1, 0], x)[half:]; F["GJR"] = filt(q2, x)[half:]; y2 = x[half:]**2; ql = {k: np.log(h) + y2/h for k, h in F.items()}
for k, v in ql.items(): dd = v - ql["GARCH"]; print(f"{k:10s} QLIKE {v.mean():.4f}   against GARCH: t = {dd.mean()/max(dd.std()/len(dd)**.5, 1e-9) if k != 'GARCH' else 0:5.2f}")
```

## Interpretation | What GARCH is for

- **Risk limits and position sizing** that respond within days.
- **A benchmark for implied volatility.** If options cost much more than the forecast, you are looking at the variance premium or at an event that the past cannot know.
- **Better inference elsewhere.** Dividing returns by $\sqrt{h_t}$ removes most of the clustering that spoils other tests.

## Limits | What it does not see

- **The future.** An election in three weeks is in option prices and not in past returns.
- **Slow recovery after extremes.** After a crash GARCH stays high for too long, because it cannot tell a single jump from a new regime.
- **Persistence close to 1** may be a sign of structural breaks and not of real memory.

## Assessment

:::quiz garch

=== questions
?mc ga1 1 conditional variance
In GARCH(1,1), $h_t$ is
* known at the end of day $t-1$
- known only after the return of day $t$
- a random variable that is never observed, even given the parameters
- the variance of all past returns
> It is a function of past returns and parameters. This is the difference from stochastic volatility models such as Heston.
?mc ga2 1 persistence
Two models have the same $\alpha+\beta=0.97$, one with $\alpha=0.15$, the other with $\alpha=0.03$. The first has
* a sharper reaction to news and the same speed of decay
- a slower decay of shocks
- a higher long-run variance
- thinner tails
> The sum governs decay and $\alpha$ governs reaction. A larger $\alpha$ also fattens the tails.
?mc ga3 1 loss functions
Why is QLIKE preferred to the mean absolute error for comparing volatility forecasts?
* It ranks forecasts correctly even when the true variance is replaced by a noisy proxy
- It gives lower values
- It ignores days with large returns
- It does not need any data
> Patton (2011) shows which losses are robust to the proxy. Squared error and QLIKE are, absolute error is not.
?num ga4 GARCH updates | sqrt(0.05+0.08*9+0.90*1.5) | 0.005
$\omega=0.05$, $\alpha=0.08$, $\beta=0.90$ (returns in percent). Yesterday's variance was 1.5 and the return +3%. What is today's volatility in percent?
> $\sqrt{0.05+0.72+1.35}=\sqrt{2.12}=1.456$.
?num ga5 long-run level | sqrt(252*0.05/(1-0.98)) | 0.1
For the same parameters, what is the annualised long-run volatility in percent?
> $\bar h=0.05/0.02=2.5$, and $\sqrt{252\times2.5}=25.1$.
?expr ga6 forecasts | m,h,s,k | m+s^(k-1)*(h-m)
Long-run variance is $m$, persistence $s$, tomorrow's variance $h$. Give the expected variance on day $k$.
> The gap to $m$ shrinks by the factor $s$ each day.
?code ga7 3 multi-period forecasts | Volatility for a horizon
Write `horizon_vol(r, omega, alpha, beta, H)` for daily returns `r` with mean zero. Start the recursion with `h[0] = r.var()`, compute tomorrow's variance, and return the standard deviation of the *sum* of the next `H` returns according to the model.
```starter
import numpy as np

def horizon_vol(r, omega, alpha, beta, H):
    # your code here
    ...
```
```tests
import numpy as np
r = np.random.default_rng(0).normal(0, 1, 300)
def ref(H, w=.02, a=.1, b=.88):
    h = r.var()
    for x in r: h = w + a*x*x + b*h
    t = 0
    for _ in range(H): t += h; h = w + (a+b)*h
    return t**.5
def test_one():
    "One day ahead"
    got = horizon_vol(r, .02, .1, .88, 1); assert got is not None and abs(got-ref(1)) < 1e-10, f"got {got}, expected {ref(1):.6f}"
def test_month():
    "Twenty-one days"
    assert abs(horizon_vol(r, .02, .1, .88, 21)-ref(21)) < 1e-9
def test_long():
    "Per day, long horizons approach the long-run level"
    assert abs(horizon_vol(r, .02, .1, .88, 20000)/20000**.5 - 1) < 5e-3
```
```sol
import numpy as np

def horizon_vol(r, omega, alpha, beta, H):
    r = np.asarray(r, float); h = r.var()
    for x in r:                                  # after the last return, h is tomorrow's variance
        h = omega + alpha * x * x + beta * h
    s = alpha + beta; lr = omega / (1 - s)
    total = H * lr + (1 - s**H) / (1 - s) * (h - lr)
    return float(np.sqrt(total))
```
! Loop once over all returns to reach tomorrow's variance, then use the sum formula.
?open ga8 model choice
Your risk department must choose between EWMA and GARCH for the volatility of 400 shares. Compare them on theory, estimation and practice, and recommend.
* EWMA has no mean reversion, so long-horizon forecasts are flat at today's level
* GARCH needs parameters per share, which can be unstable for short histories
* Suggests GARCH with pooled or targeted parameters, or EWMA for one-day horizons
* Proposes a test: QLIKE out of sample and VaR breaches
* Mentions correlations, for which EWMA extends easily and keeps the matrix valid
> For one-day risk the two are nearly equal: with persistence 0.98 there is little mean reversion in a day. EWMA has one parameter, never fails to converge, and extends to a covariance matrix that is always valid. GARCH is better for horizons of weeks, because it returns to a long-run level, and it reacts differently to each share. But 400 separate likelihoods will include bad ones, especially for recent listings. I recommend EWMA for daily limits, and GARCH with variance targeting and shared $\alpha,\beta$ within sectors for monthly numbers. Before adopting: out-of-sample QLIKE for all shares, and breach counts of a 99% VaR by year.
?card
GARCH(1,1) equation and long-run variance.
> $h_t=\omega+\alpha\epsilon_{t-1}^2+\beta h_{t-1}$, $\bar h=\omega/(1-\alpha-\beta)$.
?card
Expected variance $k$ days ahead.
> $\bar h+(\alpha+\beta)^{k-1}(h_{t+1}-\bar h)$.
?card
What does the QLIKE loss reward?
> $\ln h+\epsilon^2/h$: it punishes forecasts that are too low more than those that are too high, and is minimised on average by the true variance.
?recall The GARCH forecast
From memory: derive the long-run variance and the $k$-day forecast of GARCH(1,1), and say when the square-root-of-time rule is wrong.
* Unconditional expectation of the recursion
* Recursion in deviations from the long-run level
* Uses $\E_t\epsilon^2_{t+j}=\E_th_{t+j}$ to get geometric decay
* Explains that scaling overstates risk after shocks and understates it in calm periods
> $\bar h=\omega+(\alpha+\beta)\bar h$. Subtracting, $h_{t+1}-\bar h=\alpha(\epsilon_t^2-\bar h)+\beta(h_t-\bar h)$. Taking expectations forward, $\E_th_{t+k}-\bar h=(\alpha+\beta)^{k-1}(h_{t+1}-\bar h)$. Multiplying today's volatility by $\sqrt H$ assumes that it persists. It is right only if $h_{t+1}=\bar h$.
