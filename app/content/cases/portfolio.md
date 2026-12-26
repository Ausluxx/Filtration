## Question | Does optimisation beat dividing the money equally?

Markowitz gave us the best possible portfolio **if** we know expected returns and covariances. We do not know them. We estimate them, and the optimiser treats the estimates as truth. This case runs the honest experiment: estimate on the past, invest in the future, and repeat for 58 years.

## Data | Twelve US industry portfolios

Monthly excess returns, January 1949 to March 2017, from the Kenneth French library. Industries are a kind test: there is no survivorship bias, and with twelve assets and 120 observations the covariance matrix is well behaved. Results on hundreds of single stocks would be worse.

## Method | A rolling out-of-sample test

Every 12 months, estimate the mean vector and covariance matrix from the previous 120 months, choose weights, hold them for 12 months, and record the return. No decision uses information from its own future.

```python Set-up
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize
import filtration as fl

d = fl.load("french_monthly")
names = ["NoDur","Durbl","Manuf","Enrgy","Chems","BusEq","Telcm","Utils","Shops","Hlth","Money","Other"]
X = d[names].sub(d.RF, axis=0)
n = len(names)
full = dict(type="eq", fun=lambda w: w.sum() - 1)
def long_only(obj): return minimize(obj, np.full(n, 1/n), bounds=[(0, 1)]*n, constraints=full, method="SLSQP").x

rules = {
    "equal weight": lambda m, C: np.full(n, 1/n),
    "minimum variance": lambda m, C: fl.min_variance(C),
    "min variance, long only": lambda m, C: long_only(lambda w: w @ C @ w / np.trace(C)),
    "max Sharpe": lambda m, C: fl.tangency(m, C, 0),
    "max Sharpe, long only": lambda m, C: long_only(lambda w: -(w @ m)/np.sqrt(w @ C @ w)),
}
```

```python Run it (a few seconds)
W, H = 120, 12
ret = {k: [] for k in rules}; turn = dict.fromkeys(rules, 0.0); old = {}; big = dict.fromkeys(rules, 0.0)
A = X.values
for t in range(W, len(A), H):
    past = A[t-W:t]; m, C = past.mean(0), np.cov(past.T)
    for k, rule in rules.items():
        w = rule(m, C)
        ret[k].extend(A[t:t+H] @ w)
        turn[k] += np.abs(w - old.get(k, w)).sum(); old[k] = w; big[k] = max(big[k], np.abs(w).max())
B = pd.DataFrame(ret, index=X.index[W:])
years = len(B)/12
res = pd.DataFrame({"mean % pa": B.mean()*1200, "vol % pa": B.std()*np.sqrt(12)*100, "Sharpe": B.mean()/B.std()*np.sqrt(12),
                    "worst month %": B.min()*100, "turnover / year": pd.Series(turn)/years, "largest weight": pd.Series(big)})
res.round(2)
```

## Results | The optimal portfolio is the worst one

Over 699 out-of-sample months the maximum-Sharpe portfolio achieved a Sharpe ratio of **0.16**, against 0.47 for equal weights. It traded about 22 times its own value each year, and in one month it lost more than three times its capital. In-sample, the same calculation promises 0.81.

The minimum-variance portfolios do best, at 0.53 and 0.56. They use the covariance matrix and **ignore expected returns**.

```python In-sample promise against out-of-sample delivery
m, C = A.mean(0), np.cov(A.T); w = fl.tangency(m, C, 0)
print("tangency Sharpe, estimated and evaluated on the same data:", round(w @ m/np.sqrt(w @ C @ w)*np.sqrt(12), 2))
print("tangency Sharpe, out of sample:                            ", round(res.loc["max Sharpe", "Sharpe"], 2))
se = np.sqrt((1 + .5*(res.Sharpe/np.sqrt(12))**2)/len(B))*np.sqrt(12)
print("\nstandard error of each annual Sharpe ratio is about", se.mean().round(2))
diff = B["min variance, long only"] - B["equal weight"]*B["min variance, long only"].std()/B["equal weight"].std()
print("volatility-matched gain of min variance over equal weight:", (diff.mean()*1200).round(2), "% a year, t =", fl.ols(diff, np.empty((len(diff), 0)), 6)["t"][0].round(2))
```

The last line matters. A Sharpe ratio measured over 58 years still has a standard error of about 0.13. The advantage of minimum variance over equal weights is economically interesting and **not** statistically secure.

## Interpretation | An optimiser is an error maximiser

The tangency weights are proportional to $\Sigma^{-1}\mu$. The optimiser looks for assets with high estimated return and low estimated covariance, which are exactly the assets whose errors are most flattering. [[lesson-gbm|The lesson on geometric Brownian motion]] showed that ten years of data give a standard error of about $\sigma/\sqrt{10}$ for a mean, roughly 5 percentage points for an industry. The covariance matrix is estimated far more precisely.

Constraints help for a reason that is easy to miss. Banning short positions is false information about the optimum, but it stops the optimiser from acting on its largest errors. Jagannathan and Ma (2003) show that a no-short-sale constraint is equivalent to shrinking the covariance matrix.

DeMiguel, Garlappi and Uppal (2009) ran a broader version of this experiment, with 14 models on seven data sets, and found none that consistently beat equal weights.

## Limits | Fairness to Markowitz

- The means here are raw historical averages. Serious users shrink them (Black and Litterman, James and Stein) or use forward-looking views.
- Transaction costs are not deducted. At 22 times turnover, they would finish off the unconstrained strategy.
- Results depend on the 120-month window. Test others, and report **all** of them.

## Your turn | Extensions

1. Shrink the mean vector halfway towards its cross-sectional average before optimising. How much of the damage is repaired?
2. Deduct 20 basis points per unit of turnover and rebuild the table.
3. Windows of 60, 120 and 240 months give three answers. Present them without choosing a favourite.

:::quiz case-portfolio
