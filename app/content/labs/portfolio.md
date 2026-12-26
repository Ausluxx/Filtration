## Background | The mean-variance problem

Choose weights $w$ to minimise $w^\top\Sigma w$ subject to $\mu^\top w=m$ and $\mathbf 1^\top w=1$. As $m$ varies, the solutions trace the **efficient frontier**. Adding a risk-free asset singles out the **tangency portfolio**, which has the highest Sharpe ratio. Without constraints, $w_{\tan}\propto\Sigma^{-1}(\mu-r_f\mathbf 1)$.

The first-order condition has a clear reading: at the optimum, every unconstrained asset offers the same excess return per unit of marginal risk, $(\mu_i-r_f)/(\Sigma w)_i$. The last check on the page tests exactly that.

## Assumptions | And which one matters

One period, investors care only about mean and variance, inputs are known, no costs or taxes. The third is the one that fails. [[case-portfolio|The portfolio case study]] measures the damage: an in-sample Sharpe ratio of 0.81 became 0.16 out of sample.

## Implementation | Frontier with and without short sales

```python Two frontiers
import numpy as np
import matplotlib.pyplot as plt
import filtration as fl
R = np.log(fl.load("equities")).diff().dropna()
mu, C = R.mean().values*252, R.cov().values*252
mu = .3*mu + .7*mu.mean()                                   # shrink: raw means are mostly noise
for lo, style in ((False, "--"), (True, "-")):
    targets = np.linspace(mu.min() + 1e-4, mu.max() - 1e-4, 30)
    W = [fl.frontier_weights(mu, C, t, long_only=lo) for t in targets]
    plt.plot([np.sqrt(w @ C @ w) for w in W], targets, style, label="long only" if lo else "short sales allowed")
plt.scatter(np.sqrt(np.diag(C)), mu, color="k", s=14); [plt.annotate(n, (np.sqrt(C[i, i]), mu[i])) for i, n in enumerate(R.columns)]
plt.legend(); plt.xlabel("volatility"); plt.ylabel("expected return"); plt.title("Efficient frontiers")
print("minimum-variance weights:", {n: round(float(w), 2) for n, w in zip(R.columns, fl.min_variance(C))})
```

## Validation | Independent solver

The page solves the quadratic programme with an operator-splitting method followed by an exact solve on the active set. Its weights agree with CVXPY to 0.0001 on five test problems, with and without bounds.

## Further experiments | Questions to answer by using the lab

1. Raise NVDA's expected return by 2 points. How far do its maximum-Sharpe weight and its minimum-variance weight move?
2. Scale correlations to 0, then to 1.6. What happens to the distance between the frontier and the individual assets?
3. Allow weights from −100% to 150%. By how much does the *estimated* Sharpe ratio improve? Would you expect to earn it?
