## Background | Three processes, one idea

A random walk adds independent $\pm$ steps. With step size $\sigma\sqrt{\Delta t}$ its limit is Brownian motion, $X_t=\mu t+\sigma W_t$. Put that in an exponent with Itô's correction and you have geometric Brownian motion:

$$S_t=S_0\exp\big[(\mu-\tfrac12\sigma^2)t+\sigma W_t\big],\qquad \E[S_t]=S_0e^{\mu t},\qquad \Var(\ln S_t)=\sigma^2t.$$

Theory: [[lesson-brownian-motion|The lesson on Brownian motion]] and [[lesson-gbm|the lesson on geometric Brownian motion]].

## Assumptions | What is built in

Independent increments, constant drift and volatility, continuous paths (except for the walk). The simulation of GBM is exact at the grid dates, so changing the number of steps changes the drawing and not the distribution at the horizon.

## Implementation | The same experiment in Python

```python Paths, moments and quadratic variation
import numpy as np
import filtration as fl
S0, mu, sigma, T, n, m = 100, .08, .20, 1.0, 252, 20_000
S = fl.gbm_paths(S0, mu, sigma, T, n, m, seed=1)
end = S[:, -1]
print(f"mean {end.mean():.3f}   theory {S0*np.exp(mu*T):.3f}")
print(f"sd   {end.std():.3f}   theory {S0*np.exp(mu*T)*np.sqrt(np.exp(sigma**2*T)-1):.3f}")
qv = (np.diff(np.log(S), axis=1)**2).sum(axis=1)
print(f"quadratic variation of the log: {qv.mean():.5f} on average, {qv.std():.5f} across paths; sigma^2 T = {sigma**2*T:.5f}")
```

## Validation | How to read the checks

The mean check uses a tolerance of four standard errors, so it can fail by chance about once in 16,000 draws. Heavily skewed settings (high volatility, long horizon) are harder than that suggests: the sample mean is then dominated by a few paths, and even its standard error is unreliable.

## Further experiments | Questions to answer by using the lab

1. Set the random walk to 1, 2, 5 and 50 steps. At what point would you accept a normal approximation for a 99% quantile?
2. In GBM, find a drift and volatility for which the mean rises and the median falls. What rule separates the cases?
3. With $\sigma=80\%$ and 10 years, press *New random numbers* ten times. How stable is the sample mean? What does that imply for simulating long-dated products?
