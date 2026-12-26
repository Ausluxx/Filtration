## Question | Which volatility forecast should you trust?

Volatility is the one input to option pricing that must be forecast, and the main driver of a risk limit. Four candidates compete: a 60-day average, the exponentially weighted average made popular by RiskMetrics, GARCH(1,1), and the options market's own number, the VIX.

Comparing them is harder than it looks, because the thing being forecast is **never observed**. We see a return, not the variance that generated it.

## Data | S&P 500 and VIX, 2007 to 2026

Daily closes from March 2007 to 24 December 2026. The first 1,500 days are used only for estimation. Every forecast for day $t$ uses information up to the close of day $t-1$.

## Method | Forecasts, a proxy, and a loss function

GARCH(1,1) sets $h_t=\omega+\alpha r_{t-1}^2+\beta h_{t-1}$. The next variance is a mixture of a long-run level, the latest shock and the previous variance. $\alpha+\beta$ is the **persistence**.

Use the squared return as a noisy but unbiased proxy for variance. The loss function must rank forecasts correctly *despite* the noise. Patton (2011) shows that few do. **QLIKE**, $L=\ln h+r^2/h$, is one of them. The mean absolute error is not.

```python Build four one-day-ahead forecasts
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import filtration as fl

v = fl.load("spx_vix")
r = np.log(v.spx).diff().dropna(); x = r.values; start = 1500
H = pd.DataFrame(index=r.index)
H["60-day average"] = pd.Series(x**2, r.index).rolling(60).mean().shift(1)
H["EWMA 0.94"] = fl.ewma_var(x)
g = np.full(len(x), np.nan)
for s in range(start, len(x), 500):                        # re-estimate every 500 days on all past data
    p = fl.garch_fit(x[:s]); m = x[:s].mean()
    g[s:s+500] = fl.garch_filter((p["omega"], p["alpha"], p["beta"]), x[:s+500] - m)[s:s+500]
    print(r.index[s].date(), f"alpha {p['alpha']:.3f}  beta {p['beta']:.3f}  persistence {p['persistence']:.3f}")
H["GARCH(1,1)"] = g
H["VIX squared"] = (v.vix.shift(1).reindex(r.index)/100)**2/252
H, y = H.iloc[start:], pd.Series(x**2, r.index).iloc[start:]
```

```python Rank them, with a test of whether the differences are real
L = np.log(H).add(H.rdiv(y, axis=0))
none = np.empty((len(L), 0))
out = pd.DataFrame({"QLIKE": L.mean(), "average forecast vol %": np.sqrt(H.mean()*252)*100})
out["t-stat of loss vs GARCH"] = [np.nan if c == "GARCH(1,1)" else fl.ols(L[c] - L["GARCH(1,1)"], none, 10)["t"][0] for c in H]
print(f"realised volatility over the test period {np.sqrt(y.mean()*252)*100:.2f}%, {len(y)} days")
out.sort_values("QLIKE").round(3)
```

## Results | GARCH wins on loss, and the VIX wins on tails

GARCH has the lowest QLIKE. The margins over the 60-day average and the EWMA are statistically clear, with Diebold-Mariano t-statistics between 3 and 4. The margin over the VIX is not, at about 1.9.

The VIX is **biased upward** on average: it implies 19.0% against a realised 17.1%. That is not a forecasting failure. The VIX is a risk-neutral expectation and includes a **variance risk premium**, the amount investors pay for protection.

```python Now use each forecast for a 99% value at risk
rows = {}
ret = r.iloc[start:]
for c in H:
    var = 2.326*np.sqrt(H[c]); hit = ret < -var; b = int(hit.sum())
    rows[c] = {"breaches": b, "expected": len(ret)*.01, "Kupiec p-value": fl.kupiec(b, len(ret))[1]}
pd.DataFrame(rows).T.round(4)
```

Every statistical forecast fails. GARCH with normal shocks is breached 70 times where 35 are expected. The volatility forecast is good, but the **distribution** around it is wrong: even after dividing by GARCH volatility, returns have fat tails. The VIX passes, with 35 breaches, but for the wrong reason. Its upward bias happens to offset the missing tail.

```python Fix the distribution, not the variance
z = (r/np.sqrt(pd.Series(g, r.index))).dropna()
print("excess kurtosis: raw returns", round(r.iloc[start:].kurt(), 1), "  standardised by GARCH", round(z.kurt(), 1))
half = len(z)//2
q = -np.quantile(z.iloc[:half], .01)                       # learn the quantile on the first half only
test = ret.iloc[half:]; hit = test < -q*np.sqrt(H["GARCH(1,1)"].iloc[half:])
print(f"empirical 1% quantile {q:.2f} instead of 2.33;  second half: {int(hit.sum())} breaches, {len(test)*.01:.0f} expected, p = {fl.kupiec(int(hit.sum()), len(test))[1]:.2f}")
```

This is **filtered historical simulation**: take the volatility from GARCH and the shape from history.

## Interpretation | Choose the forecast for the decision

A model can be best at forecasting variance and still unfit for a 99% tail limit. "Which model is best?" has no answer until you say for what. Pricing an option needs the average variance over its life. A risk limit needs a quantile. A volatility-targeting fund needs low turnover as well.

## Limits | Where the evidence is thin

- A squared daily return is a very noisy proxy. Realised variance from five-minute data would separate the models faster.
- VIX describes the next 30 days and is being judged on one day ahead.
- The parameter estimates drift from one re-estimation to the next, evidence that a single GARCH process does not describe the full history.

## Your turn | Extensions

1. Estimate a GJR-GARCH, which adds $\gamma r_{t-1}^2$ on down days only. Does QLIKE improve?
2. Judge the forecasts at a 21-day horizon with non-overlapping windows. Does the VIX overtake GARCH?
3. Plot cumulative QLIKE differences. Is GARCH's advantage steady or earned in one crisis?

:::quiz case-volatility
