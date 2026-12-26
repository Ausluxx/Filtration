## Background | An average with an error bar

The price is $e^{-rT}\E^{\Q}[\text{payoff}]$. With $n$ independent discounted payoffs the estimate is their mean, and its standard error is $s/\sqrt n$. [[lesson-monte-carlo|The lesson on Monte Carlo]] derives this and both variance-reduction methods.

## Assumptions | Model and method

GBM with constant parameters. Asian options average the prices at the time-step dates, excluding today. Up-and-out options are checked at the same dates. The control variate is the discounted terminal price, whose mean is known. "Euler" replaces the exact step by $S(1+r\Delta t+\sigma\sqrt{\Delta t}Z)$, on purpose, so that you can see bias.

## Implementation | A path-dependent price in Python

```python Up-and-out call with monitoring dates
import numpy as np
import filtration as fl
def up_and_out(S, K, B, T, r, sigma, steps, n, seed=0):
    paths = fl.gbm_paths(S, r, sigma, T, steps, n, seed)[:, 1:]
    y = np.exp(-r*T)*np.maximum(paths[:, -1] - K, 0)*(paths < B).all(axis=1)
    return y.mean(), y.std(ddof=1)/np.sqrt(n)
for steps in (1, 4, 12, 52, 250):
    p, e = up_and_out(100, 100, 130, 1, .05, .2, steps, 40_000, seed=2)
    print(f"{steps:4d} monitoring dates: {p:.3f} +/- {1.96*e:.3f}")
print("without a barrier:", round(fl.bs_price(100, 100, 1, .05, .2), 3))
```

```python Bias of the Euler scheme, measured with common random numbers
def bias(steps, n=200_000, S=100, K=100, T=1, r=.05, v=.4, seed=0):
    rng = np.random.default_rng(seed); dt = T/steps; W = np.zeros(n); x = np.full(n, float(S))
    for _ in range(steps): dW = rng.standard_normal(n)*dt**.5; W += dW; x *= 1 + r*dt + v*dW
    exact = S*np.exp((r - v*v/2)*T + v*W); d = np.exp(-r*T)*(np.maximum(x-K, 0) - np.maximum(exact-K, 0))
    return d.mean(), d.std()/n**.5, np.abs(x - exact).mean()
for m in (1, 2, 4, 8, 16, 32): b, e, p = bias(m); print(f"{m:3d} steps: bias {b:7.4f} +/- {1.96*e:.4f}   average path error {p:.3f}")
```

Driving the scheme and the exact solution with the *same* noise removes most of the sampling error, so a small bias becomes visible.

## Validation | Forty runs tell you more than one

The third chart repeats the experiment with 40 seeds and plots each error in units of its own standard error. A correct unbiased estimator puts about 38 of 40 inside the band. If the cloud is off-centre there is bias. If it is too wide, the reported error is too small.

## Further experiments | Questions to answer by using the lab

1. For a European call, compare the variance reduction of the control variate at strikes 60, 100 and 140. Explain the pattern using correlation.
2. Choose Euler with one step and 40% volatility. How many steps make the bias smaller than the standard error at 200,000 paths?
3. In *Simulation schemes*, raise the volatility to 80%. How many steps does Euler need to keep its bias below one cent? And Milstein?
4. Put the barrier just above the spot price. Why does the *relative* standard error rise?
