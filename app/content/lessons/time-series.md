---
title: Time series, stationarity and ARIMA
mins: 95
sum: Data with a memory. What can be forecast, how to measure persistence, and why two random walks look related.
pre: inference, random-walks
out: Decide whether a series is stationary and what to do if it is not; Identify, fit and check ARMA models; Judge forecasts against a naive benchmark
read: fpp ~ The chapters on ARIMA and on forecast evaluation, with Python code. | statsmodels ~ The documentation of tsa, for the estimators used here.
---
## Problem | A perfect relationship between two things that have nothing in common

Generate two random walks on a computer, independent of each other. Regress one on the other. With 200 observations the slope is "significant" in about four cases out of five, and the average $R^2$ is close to 25%. Nothing is wrong with the software. The test assumes that observations are independent. Consecutive values of a random walk are nearly equal.

Prices, exchange rates, GDP and house prices all behave like this. A large part of bad empirical finance is spurious regression in disguise. Time-series analysis begins with one question: is this series stable enough for its past to say something about its future?

## Mathematics | Stability and memory

:::def Stationarity
A series is (weakly) stationary if its mean and variance are constant and $\Cov(x_t,x_{t-k})=\gamma_k$ depends only on the lag $k$. The **autocorrelation function** is $\rho_k=\gamma_k/\gamma_0$.
:::

:::def ARMA and ARIMA
With white noise $\varepsilon_t$,
$$x_t=c+\sum_{i=1}^p\phi_ix_{t-i}+\varepsilon_t+\sum_{j=1}^q\theta_j\varepsilon_{t-j}.$$
ARIMA$(p,d,q)$ applies this to the $d$-th difference of the series.
:::

| Model | Autocorrelation | Partial autocorrelation |
|---|---|---|
| AR($p$) | fades gradually | cuts off after lag $p$ |
| MA($q$) | cuts off after lag $q$ | fades gradually |
| white noise | zero | zero |
| random walk | stays near 1 | one spike near 1 |

An AR(1) with $|\phi|<1$ is stationary. With $\phi=1$ it is a random walk: a **unit root**. The two look alike in short samples and have completely different futures. One returns, the other does not.

:::def Augmented Dickey-Fuller test
Regress $\Delta x_t$ on $x_{t-1}$ (and lagged differences). $H_0$: the coefficient is 0, a unit root. Under $H_0$ the t-statistic does not follow the usual distribution. With a constant, the 5% critical value is about −2.86 and not −1.65.
:::

## Derivation | An AR(1) from every side

:::derive Mean, variance and memory of an AR(1)
-- Substitute repeatedly
$x_t=c+\phi x_{t-1}+\varepsilon_t=c(1+\phi+\phi^2+\dots)+\varepsilon_t+\phi\varepsilon_{t-1}+\phi^2\varepsilon_{t-2}+\dots$
-- Mean and variance
$\mu=\dfrac c{1-\phi}$ and $\gamma_0=\dfrac{\sigma^2}{1-\phi^2}$. Both need $|\phi|<1$.
-- Autocorrelation
Multiply by $x_{t-k}$ and take expectations: $\gamma_k=\phi\gamma_{k-1}$, so $\rho_k=\phi^k$.
-- Forecast
$\hat x_{t+h}=\mu+\phi^h(x_t-\mu)$, with error variance $\sigma^2\dfrac{1-\phi^{2h}}{1-\phi^2}$. The forecast decays to the mean, and the uncertainty to the total variance.
-- Link to continuous time
With $\phi=e^{-\kappa\Delta t}$ this is the [[lesson-sde|Ornstein-Uhlenbeck process]] observed at intervals.
:::

:::derive Why spurious regression happens
-- Write the slope's t-statistic for two independent random walks
$\hat\beta/\operatorname{se}(\hat\beta)$, where the standard error assumes $n$ independent residuals.
-- Look at the residuals
They are themselves close to a random walk. The effective number of independent observations does not grow with $n$.
-- Conclude (Phillips, 1986)
The t-statistic grows like $\sqrt n$. More data make the false result *more* significant. The remedy is to difference the data, or to test whether the residuals are stationary (**cointegration**).
:::

## Worked example | A forecast by hand

The spread of a corporate bond over government bonds follows $x_t=0.10+0.95x_{t-1}+\varepsilon_t$ monthly, in percentage points, with $\sigma=0.20$.

- Mean: $0.10/0.05=2.0$. Standard deviation: $0.20/\sqrt{1-0.9025}=0.64$.
- Today the spread is 3.5. Forecast in six months: $2+0.95^6(1.5)=2+0.735(1.5)=3.10$.
- Standard error: $0.20\sqrt{\frac{1-0.95^{12}}{1-0.95^2}}=0.20\sqrt{4.71}=0.434$.
- 95% interval: 2.25 to 3.95. The half-life is $\ln0.5/\ln0.95=13.5$ months.

If $\phi$ were 0.98 with the same mean, the forecast would be 3.33. The conclusion depends on the third digit of a number whose standard error is about 0.02 with ten years of data.

## Experiment | Which of these comes back?

:::fig ar-memory

Set $\phi$ to 0.99 and draw several series. Then set it to 1. Could you tell them apart from 200 observations?

## Python | Identify, fit, check

```python Spurious regression, demonstrated
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import statsmodels.api as sm, warnings; warnings.simplefilter("ignore")
from statsmodels.tsa.stattools import adfuller
import filtration as fl
rng = np.random.default_rng(0)
def share(diff, n=200, sims=500):
    k = r2 = 0
    for _ in range(sims):
        a, b = rng.standard_normal((2, n)).cumsum(1)
        if diff: a, b = np.diff(a), np.diff(b)
        o = fl.ols(a, b); k += abs(o["t"][1]) > 1.96; r2 += o["r2"]
    return k/sims, r2/sims
print("levels:      significant %.0f%%, average R2 %.2f" % (100*share(False)[0], share(False)[1])); print("differences: significant %.0f%%, average R2 %.2f" % (100*share(True)[0], share(True)[1]))
```

```python A real series: the log price-earnings ratio (CAPE) since 1881
x = np.log(fl.load("shiller").cape.dropna()); x.index = x.index.to_timestamp()
for name, s in (("log CAPE", x), ("its monthly change", x.diff().dropna())):
    st = adfuller(s, regression="c", autolag="AIC"); print(f"{name:20s} ADF {st[0]:6.2f}  p {st[1]:.3f}   lag-1 autocorrelation {fl.autocorr(s, 1)[1]:.3f}")
d = x.diff().dropna(); best = {}
for p in range(3):
    for q in range(3): best[(p, q)] = sm.tsa.ARIMA(d, order=(p, 0, q)).fit().bic
print("BIC by (p,q):", {k: round(v - min(best.values()), 1) for k, v in best.items()})
```

The change of CAPE has a positive autocorrelation of about 0.3. Is that predictability? No. Shiller's prices are monthly *averages*, and averaging a random walk produces a lag-one autocorrelation near 0.25. You have rediscovered a property of the table (Working, 1960).

```python Forecast honestly: rolling origin against naive rules
cpi = fl.load("shiller").cpi.dropna(); v = (400*np.log(cpi).diff(3)).dropna().iloc[::3]["1950":].reset_index(drop=True)      # quarterly US inflation, % a year
F = {"last value": [], "long-run mean": [], "AR(1)": [], "ARMA(1,1)": []}; y = []
for t in range(80, len(v)):
    h = v[:t]; y.append(v[t]); o = fl.ols(h[1:], h[:-1]); F["last value"].append(h.iloc[-1]); F["long-run mean"].append(h.mean()); F["AR(1)"].append(o["beta"][0] + o["beta"][1]*h.iloc[-1])
    if (t - 80) % 20 == 0: par = sm.tsa.ARIMA(h, order=(1, 0, 1)).fit().params
    F["ARMA(1,1)"].append(sm.tsa.ARIMA(h, order=(1, 0, 1)).filter(par).forecast().iloc[0])
y = np.array(y); e0 = (np.array(F["long-run mean"]) - y)**2
for k, f in F.items():
    e = (np.array(f) - y)**2; dd = e0 - e; print(f"{k:14s} RMSE {e.mean()**.5:.3f}   gain over the mean: t = {dd.mean()/(dd.std()/len(dd)**.5) if k != 'long-run mean' else 0:5.2f}")
```

## Validation | Check residuals and the estimator

```python Do residuals look like noise? Is the estimate biased?
m = sm.tsa.ARIMA(v, order=(1, 0, 1)).fit(); q, p = fl.ljung_box(m.resid.values[1:], 10); print(f"Ljung-Box on residuals: Q {q:.1f}, p {p:.2f}")
def ar1(phi, n, sims=3000):
    x = np.zeros((sims, n)); e = rng.standard_normal((sims, n))
    x[:, 0] = e[:, 0]/np.sqrt(max(1 - phi**2, 1e-9)) if phi < 1 else 0
    for t in range(1, n): x[:, t] = phi*x[:, t-1] + e[:, t]
    a, b = x[:, :-1], x[:, 1:]; am = a - a.mean(1, keepdims=True); return (am*b).sum(1)/(am**2).sum(1)
for phi in (.9, .98):
    for n in (120, 600): k = ar1(phi, n); print(f"phi {phi}, n {n}: mean estimate {k.mean():.3f}   approximate bias formula {-(1+3*phi)/n:.3f}, simulated {k.mean()-phi:.3f}")
print("size of the ADF test at -2.86:", np.mean([adfuller(rng.standard_normal(200).cumsum(), maxlag=0, autolag=None)[0] < -2.86 for _ in range(1500)]).round(3))
```

The Ljung-Box test rejects: this little model leaves structure behind, among other things a seasonal pattern and the calm after 1985. It still forecasts better than the naive rules. "Useful" and "correct" are different claims, and you should state which one you make.

## Interpretation | What is forecastable in finance

- **Returns:** almost nothing at short horizons. An $R^2$ of 1% a month would be valuable, and suspicious.
- **Volatility, spreads, volumes:** a great deal, because they are persistent.
- **Levels of prices:** the best forecast is today's price. A chart of forecasts that follows the actual series one step behind is the naive forecast.

## Limits | What linear models miss

- **Breaks.** A policy change looks like a unit root to the test.
- **Low power.** ADF rarely distinguishes 0.97 from 1 in a few decades of data.
- **Changing variance** is invisible to ARIMA. The next lesson models it.

## Assessment

:::quiz time-series

=== questions
?mc ts1 1 stationarity
Which series is most likely to be stationary?
* Daily log returns of a share index
- The level of the share index
- The logarithm of GDP
- The cumulative number of trades since listing
> Levels trend or wander. Returns have a roughly constant mean, though not constant variance over short periods.
?mc ts2 1 spurious regression
Two independent random walks are regressed on each other. With a longer sample the t-statistic of the slope tends to
* grow, although there is no relationship
- shrink towards zero
- settle near 1.96
- become normally distributed
> The assumed standard error falls too fast, because the residuals are not independent.
?mc ts3 1 identification
The autocorrelations of a series are 0.45, 0.02, −0.01, 0.03 at lags 1 to 4. Which model fits best?
* MA(1)
- AR(1)
- A random walk
- White noise
> An AR(1) with 0.45 would have 0.20 at lag 2. The cut-off after lag 1 points to MA(1).
?num ts4 AR models | 1+0.8**3*(5-1) | 0.005
$x_t=0.2+0.8x_{t-1}+\varepsilon_t$ and $x_t=5$. What is the three-step forecast?
> Mean $0.2/0.2=1$. Forecast $1+0.8^3\times4=3.048$.
?num ts5 AR models | 0.3/sqrt(1-0.6**2) | 0.002
An AR(1) has $\phi=0.6$ and shock standard deviation 0.3. What is the standard deviation of $x_t$?
> $0.3/\sqrt{0.64}=0.375$.
?expr ts6 half-life | f | ln(0.5)/ln(f)
Give the half-life (in periods) of a shock in an AR(1) with coefficient $f$ between 0 and 1.
> Solve $f^h=\tfrac12$.
?code ts7 3 forecast evaluation | Rolling-origin evaluation
Write `rolling_rmse(y, forecast, start)`: for each `t` from `start` to the end, call `forecast(y[:t])` to predict `y[t]`, and return the root mean squared error. `forecast` must never see `y[t]` or later values.
```starter
import numpy as np

def rolling_rmse(y, forecast, start):
    # your code here
    ...
```
```tests
import numpy as np
y = np.array([1., 2, 4, 7, 11])
def test_naive():
    "Last value on a small series"
    got = rolling_rmse(y, lambda h: h[-1], 2); assert got is not None and abs(got - np.sqrt((4+9+16)/3)) < 1e-12, got
def test_lengths():
    "The forecaster sees exactly the past"
    seen = []; rolling_rmse(y, lambda h: seen.append(len(h)) or 0., 2); assert seen == [2, 3, 4], seen
def test_no_leak():
    "The forecaster cannot change the data"
    z = y.copy()
    def f(h): h = np.array(h); h[:] = 0; return 0.
    rolling_rmse(z, f, 1); assert (z == y).all()
def test_ar():
    "An AR(1) forecast beats the last value on mean-reverting data"
    rng = np.random.default_rng(0); x = [0.]
    for _ in range(600): x.append(.5*x[-1] + rng.normal())
    x = np.array(x); assert rolling_rmse(x, lambda h: .5*h[-1], 100) < rolling_rmse(x, lambda h: h[-1], 100)
```
```sol
import numpy as np

def rolling_rmse(y, forecast, start):
    y = np.asarray(y, float)
    err = [forecast(y[:t].copy()) - y[t] for t in range(start, len(y))]
    return float(np.sqrt(np.mean(np.square(err))))
```
! `y[:t]` contains the values before `t`.
?open ts8 empirical design
A student regresses the level of house prices on the level of the stock index, monthly for 30 years, and finds $R^2=0.91$ and $t=60$. Explain what is wrong and design a proper analysis.
* Identifies non-stationary levels and spurious regression
* Suggests testing for unit roots and testing residuals for cointegration
* Suggests regressions in growth rates with robust errors
* Considers common drivers such as inflation and interest rates
* Mentions evaluation out of sample against a naive forecast
> Both series trend upwards, so almost any two would give this result. The t-statistic assumes 360 independent residuals and they are strongly autocorrelated. First test each level for a unit root. Then test the residuals of the regression for stationarity, with Engle-Granger critical values. If they are stationary the two are cointegrated, and an error-correction model describes how gaps close. If not, use changes: annual growth of real house prices on lagged real stock returns, interest rates and income growth, with Newey-West errors. Finally compare one-year forecasts with "same growth as last year". Even a stable relationship would not show that one causes the other.
?card
Mean, variance and autocorrelation of a stationary AR(1).
> $\mu=c/(1-\phi)$, $\gamma_0=\sigma^2/(1-\phi^2)$, $\rho_k=\phi^k$.
?card
How do you recognise AR($p$) and MA($q$) from their correlation functions?
> AR: partial autocorrelation cuts off after $p$. MA: autocorrelation cuts off after $q$.
?card
Why does the Dickey-Fuller test have its own critical values?
> Under a unit root the regressor is not stationary, and the t-statistic has a non-normal distribution shifted to the left (5%: about −2.86 with a constant).
?recall Everything about the AR(1)
From memory: derive the mean, variance, autocorrelation and $h$-step forecast of an AR(1), and say what changes when $\phi=1$.
* Repeated substitution or stationarity equations for mean and variance
* $\gamma_k=\phi\gamma_{k-1}$
* Forecast that decays to the mean and its error variance
* At $\phi=1$: no fixed mean, variance grows with time, the forecast is the last value
> Taking expectations, $\mu=c+\phi\mu$. Taking variances, $\gamma_0=\phi^2\gamma_0+\sigma^2$. Multiplying by $x_{t-k}$ gives $\rho_k=\phi^k$. Iterating forward, $\hat x_{t+h}=\mu+\phi^h(x_t-\mu)$ with error variance $\sigma^2(1-\phi^{2h})/(1-\phi^2)$. For $\phi=1$ shocks never fade, the variance is $t\sigma^2$, and the forecast for every horizon is today's value.
