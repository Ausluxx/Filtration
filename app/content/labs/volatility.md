## Background | Four numbers called "volatility"

- **Historical**: the standard deviation of past returns over a window, annualised by $\sqrt{252}$.
- **EWMA**: $h_t=\lambda h_{t-1}+(1-\lambda)r_{t-1}^2$. Recent days count more, and there is no long-run level.
- **GARCH(1,1)**: $h_t=\omega+\alpha r_{t-1}^2+\beta h_{t-1}$. It reverts to $\omega/(1-\alpha-\beta)$.
- **Implied**: the value that makes Black-Scholes match an option's price. It looks forward and includes a risk premium.

The third view uses the **Heston** model, in which variance follows its own mean-reverting process, $\dd v=\kappa(\theta-v)\dd t+\xi\sqrt v\,\dd W^v$, with correlation $\rho$ to the stock. Prices come from a one-dimensional integral of its characteristic function (Lewis, 2001).

## Assumptions | Read before trusting a curve

GARCH is fitted by Gaussian quasi-maximum likelihood on *all* the data shown, so the plotted line is in-sample. [[case-volatility|The volatility case study]] does the honest out-of-sample version. The rolling estimate assumes a zero mean, which is standard for daily data. In the Heston view, SPY's American options are treated as European.

## Implementation | Fit and forecast

```python GARCH by maximum likelihood, and its term structure of forecasts
import numpy as np
import matplotlib.pyplot as plt
import filtration as fl
r = np.log(fl.load("spx_vix")["spx"]).diff().dropna().loc["2018":]
g = fl.garch_fit(r); p = g["alpha"] + g["beta"]
h = fl.garch_filter((g["omega"], g["alpha"], g["beta"]), r.values - r.mean())
nxt = g["omega"] + g["alpha"]*(r.iloc[-1] - r.mean())**2 + g["beta"]*h[-1]
lr = g["omega"]/(1 - p); k = np.arange(1, 253)
path = lr + p**(k - 1)*(nxt - lr)                          # E[h_{t+k}] decays geometrically to the long run
plt.plot(k, np.sqrt(252*path)); plt.axhline(np.sqrt(252*lr), ls="--", lw=.8, color="k")
plt.title("Forecast volatility by horizon, from the last day in the data"); plt.xlabel("trading days ahead")
print({a: round(float(b), 6) for a, b in g.items()})
```

## Validation | What the checks establish

For GARCH: the variance is mean-reverting, standardised returns have unit variance, and the clustering has been removed. If the last one fails, a richer model is needed. For Heston: the zero-vol-of-vol limit reproduces Black-Scholes, and call prices are convex in strike at every maturity. The Python version agrees with QuantLib to 2 parts in 100,000.

## Further experiments | Questions to answer by using the lab

1. Compare a 21-day and a 250-day window around March 2020. When does each peak, and when does each return to normal?
2. In the simulator set $\alpha=0.3,\ \beta=0.65$, then $\alpha=0.05,\ \beta=0.93$. The persistence is similar. How do the pictures differ?
3. In the surface view, get the SPY fit error below 1 point. Then change only $\kappa$. Which part of the surface could you *not* pin down from a single expiry?
