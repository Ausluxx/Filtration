---
title: Machine learning with noisy financial data
mins: 100
sum: What changes when the signal is one part in a hundred. Regularisation, honest cross-validation, benchmarks that are hard to beat, and when a complex model is worth it.
pre: time-series, backtesting, optimisation
out: Explain bias, variance and regularisation with formulas; Validate models on time series without leaks; Judge a forecast by its economic value and against naive benchmarks
read: mit18642 ~ The lectures on regression and on factor models. | goyalwelch ~ Which predictors survive out of sample. | fpp ~ On time-series cross-validation. | qlib ~ A full machine-learning research platform, once you know what can go wrong.
---
## Problem | Ninety-nine percent noise

A model that recognises cats works with a signal that a child can see. The best known predictors of next month's stock return explain perhaps 1% of its variance. The rest is noise, and tomorrow's data come from a slightly different world, because other people are using the same models.

So the usual recipe, a flexible model and many features, does what it always does: it learns the training data. In images that is mostly signal. Here it is mostly noise. Machine learning can help in finance, sometimes a great deal. But the hard part is not the algorithm. It is knowing whether you have found anything.

## Mathematics | Error has three parts

:::thm Bias-variance decomposition
For $y=f(x)+\varepsilon$ and a model $\hat f$ trained on random data,
$$\E\big[(y-\hat f(x))^2\big]=\sigma_\varepsilon^2+\big(\E\hat f(x)-f(x)\big)^2+\Var\hat f(x).$$
Noise cannot be reduced. Flexibility lowers bias and raises variance.
:::

:::def Regularised regression
$$\hat\beta=\argmin_\beta\ \lVert y-X\beta\rVert^2+\lambda\lVert\beta\rVert_2^2\ \text{(ridge)}\qquad\text{or}\qquad+\lambda\lVert\beta\rVert_1\ \text{(lasso)}.$$
Ridge shrinks all coefficients. Lasso sets many to exactly zero.
:::

:::def Out-of-sample $R^2$
$$R^2_{oos}=1-\frac{\sum_t(y_t-\hat y_t)^2}{\sum_t(y_t-\bar y_{t})^2},$$
with $\bar y_t$ the mean of *past* data only. Negative values mean that the historical average is a better forecast. This is the normal outcome.
:::

**Is 1% much?** An investor who times the market with forecasts of quality $R^2$ raises the squared Sharpe ratio from $\text{SR}^2$ to about $\dfrac{\text{SR}^2+R^2}{1-R^2}$ (per period). Monthly, with SR 0.12 ($\text{SR}^2=0.0144$), an $R^2$ of 1% gives 0.157: from 0.42 to 0.54 a year.

## Derivation | Ridge, and leaks

:::derive Ridge is regression with a prior, and always solvable
-- First-order condition
$-2X^\top(y-X\beta)+2\lambda\beta=0$, so $\hat\beta=(X^\top X+\lambda I)^{-1}X^\top y$.
-- Look at it in principal directions
With $X=UDV^\top$, the coefficient on direction $j$ is multiplied by $\dfrac{d_j^2}{d_j^2+\lambda}$. Directions with little variation, where OLS is wildest, are shrunk most.
-- Bayesian reading
If $\beta\sim\N(0,\tau^2I)$ and noise has variance $\sigma^2$, the posterior mean is ridge with $\lambda=\sigma^2/\tau^2$.
-- Size of $\lambda$ in finance
For standardised predictors and total true $R^2=\rho$ spread over $p$ predictors, $\tau^2=\rho\sigma_y^2/p$, so $\lambda\approx p(1-\rho)/\rho$. With $p=20$, $\rho=0.01$: $\lambda\approx2{,}000$. With 600 months the shrinkage factor is $600/(600+2000)=0.23$. A weak signal calls for *drastic* shrinkage.
:::

:::derive Why shuffled cross-validation lies
-- Suppose labels overlap
$y_t$ is the return over the next 12 months, observed monthly. $y_t$ and $y_{t+1}$ share 11 of 12 months.
-- Shuffle and split
Almost every test observation has a neighbour in the training set with nearly the same label and nearly the same (slow) features.
-- A flexible model finds the neighbour
It memorises and is rewarded for it. The measured score can be excellent for pure noise.
-- Repair
Split by time. Remove training observations whose labels overlap the test period (**purging**), and leave a gap after it (**embargo**).
:::

## Worked example | The value of a coin that is slightly bent

A classifier predicts the direction of a daily return correctly 52% of the time. Daily volatility is 1%, mean zero.

- Expected gain per day: $(2\times0.52-1)\times\E|r|=0.04\times0.8\%=0.032\%$, about 8% a year.
- Sharpe ratio: $0.032/1.0\times\sqrt{252}=0.51$.
- Costs with a reversal about every second day: roughly one unit traded per day at 2 basis points: 0.02%. Net 0.012% a day, Sharpe ratio 0.19.
- Days needed to distinguish 52% from 50% at $t=2$: $\Big(\dfrac{2\times0.5}{0.02}\Big)^2=2{,}500$, ten years.

## Experiment | Turn up the noise

:::fig bias-variance

Find the best polynomial degree with little noise. Then raise the noise to a financial level. The best degree falls to one or zero.

## Python | Can you predict the market?

```python Walk-forward forecasts of the monthly market return
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
f = fl.load("french_monthly"); sh = fl.load("shiller").copy(); sh.index = pd.PeriodIndex(sh.index, freq="M"); f.index = pd.PeriodIndex(f.index, freq="M")
Z = pd.DataFrame({"cape": np.log(sh.cape), "rate": sh.long_rate, "drate": sh.long_rate.diff(12), "infl": np.log(sh.cpi).diff(12).shift(1)}).reindex(f.index)
Z["mom12"] = f.MktRF.rolling(12).sum(); Z["rev1"] = f.MktRF; Z["vol"] = np.log(f.MktRF.rolling(12).std()); Z["smb12"] = f.SMB.rolling(12).sum(); Z["hml12"] = f.HML.rolling(12).sum()
y = f.MktRF.shift(-1).rename("y"); D = pd.concat([Z, y], axis=1).dropna(); X, Y = D.drop(columns="y").values, D.y.values; p = X.shape[1]
def ridge(X, y, lam): m, s = X.mean(0), X.std(0); A = (X-m)/s; b = np.linalg.solve(A.T@A + lam*np.eye(X.shape[1]), A.T@(y-y.mean())); return lambda Q: y.mean() + ((Q-m)/s)@b
start = 240; pred = {k: [] for k in ("OLS", "ridge 100", "ridge 1000", "ridge 5000")}; base = []
for t in range(start, len(Y)):
    base.append(Y[:t].mean())
    for k, l in zip(pred, (1e-9, 100, 1000, 5000)): pred[k].append(ridge(X[:t], Y[:t], l)(X[t:t+1])[0])
r, base = Y[start:], np.array(base); e0 = (r-base)**2
for k, v in pred.items():
    v = np.array(v); w = np.clip(v/(3*np.var(Y[:start])), 0, 1.5); s = w*r; b = np.clip(base/(3*np.var(Y[:start])), 0, 1.5)*r
    print(f"{k:11s} in-sample R2 {1 - ((Y - ridge(X, Y, 1e-9 if k == 'OLS' else float(k.split()[1]))(X))**2).sum()/((Y-Y.mean())**2).sum():6.2%}   out-of-sample R2 {1-((r-v)**2).sum()/e0.sum():6.2%}   Sharpe of timing {s.mean()/s.std()*12**.5:.2f}  (historical mean {b.mean()/b.std()*12**.5:.2f})")
```

Ordinary regression has the best fit in sample and is *worse than the historical average* out of sample. Heavy shrinkage turns the same nine predictors into an out-of-sample $R^2$ near 1%, and lifts the Sharpe ratio of timing by about a tenth. That is a modest and fragile gain: the penalty in the table was chosen by looking at the result, so an honest user would have expected less.

```python The leak: pure noise that looks predictable
from sklearn.ensemble import RandomForestRegressor
rng = np.random.default_rng(0); n = 600; e = rng.standard_normal(n+12); lab = np.array([e[i+1:i+13].sum() for i in range(n)]); feat = rng.standard_normal((n+60, 3)).cumsum(0)[60:]       # slow, irrelevant features
def cv(split):
    P = np.full(n, np.nan)
    for tr, te in split: P[te] = RandomForestRegressor(60, min_samples_leaf=3, random_state=0).fit(feat[tr], lab[tr]).predict(feat[te])
    k = ~np.isnan(P); return 1 - ((lab-P)[k]**2).sum()/((lab[k]-lab[k].mean())**2).sum()
perm = np.array_split(rng.permutation(n), 5); blocks = np.array_split(np.arange(n), 5)
print("shuffled folds R2", round(cv([(np.setdiff1d(np.arange(n), b), b) for b in perm]), 2)); print("time blocks, purged and embargoed", round(cv([(np.r_[0:max(b[0]-12, 0), min(b[-1]+13, n):n], b) for b in blocks]), 2))
```

## Validation | Would the method find a signal if there were one?

```python Plant a signal, then judge by the same procedure
def oos(X, y, lam, start=240, step=6):
    v, b = [], []
    for t in range(start, len(y), step): g = ridge(X[:t], y[:t], lam)(X[t:t+step]); v += list(g); b += [y[:t].mean()]*len(g)
    r = y[start:]; return 1 - ((r-v)**2).sum()/((r-b)**2).sum()
tab = []
for R2 in (0., .01, .03, .10):
    out = {l: [] for l in (1e-9, 100, 1000)}
    for _ in range(40):
        A = rng.standard_normal((800, 10)); b = rng.standard_normal(10); s = A@b; s *= np.sqrt(R2)/s.std(); yy = s + np.sqrt(1-R2)*rng.standard_normal(800)
        for l in out: out[l].append(oos(A, yy, l))
    tab.append([R2] + [np.mean(v) for v in out.values()])
print((100*pd.DataFrame(tab, columns=["true R2", "OLS", "ridge 100", "ridge 1000"])).round(2).to_string(index=False))
q = ridge(X, Y, 0.)(X); o = np.linalg.lstsq(np.c_[np.ones(len(X)), X], Y, rcond=None)[0]; print("ridge with lambda 0 is OLS:", np.abs(q - np.c_[np.ones(len(X)), X]@o).max() < 1e-9)
```

## Interpretation | Where machine learning earns its keep

- **Many weak signals across many assets.** With 3,000 shares each month there are enough observations to learn small effects. Published studies find real gains there, most of them in small, expensive-to-trade shares.
- **Problems with strong signals:** volatility, volume, execution costs, fraud, text classification, pricing-function approximation.
- **Rarely:** timing one market with monthly data. There are not enough months.

## Limits | Non-negotiable checks

- **Every choice is training.** Features, sample period and stopping rule all use data. Only a test that influences nothing is a test.
- **Regimes change,** and other people learn.
- **Explainability.** Regulators and clients may require reasons, and a linear benchmark is the first thing they will ask for.

## Assessment

:::quiz machine-learning

=== questions
?mc ml1 1 regularisation
As the noise in the data increases, the best ridge penalty
* increases
- decreases
- does not change
- becomes negative
> $\lambda=\sigma^2/\tau^2$: weaker signals need more shrinkage.
?mc ml2 1 validation
Labels are 12-month returns observed monthly. Shuffled five-fold cross-validation will
* overstate performance, because neighbouring observations share most of their label
- understate performance
- be unbiased, because the folds are random
- be unbiased if the model is linear
> Test labels are nearly contained in the training set.
?mc ml3 1 benchmarks
A model has an in-sample $R^2$ of 4% and an out-of-sample $R^2$ of −1%. The best forecast available is
* the historical mean
- the model, because its in-sample fit is good
- the negative of the model's forecast
- zero
> A negative value says that the past average did better. Reversing the sign does not help: the errors are noise.
?num ml4 directional accuracy | (2*0.53-1)*0.8*sqrt(252) | 0.02
A model is right about the direction 53% of the time. Returns have $\E|r|=0.8\sigma$ and mean 0. What is the annual Sharpe ratio before costs?
> $0.06\times0.8\times15.87=0.76$.
?num ml5 ridge | 400/(400+1200) | 0.002
A standardised predictor (400 observations, uncorrelated with the others) has OLS coefficient $\hat\beta$. By what factor does ridge with $\lambda=1200$ multiply it?
> $\frac{n}{n+\lambda}=0.25$.
?expr ml6 value of forecasts | s,r | (s^2+r)/(1-r)
Give the approximate *squared* Sharpe ratio of a timing strategy with buy-and-hold Sharpe ratio $s$ and forecasts of quality $R^2=r$.
> Campbell and Thompson (2008).
?code ml7 3 time-series validation | Purged walk-forward splits
Write `purged_splits(n, k, horizon, embargo)`. Divide `0..n-1` into `k` consecutive test blocks (`np.array_split`). The label of observation `i` uses data from `i+1` to `i+horizon`. For each block return `(train, test)` where `train` contains every index whose label does not overlap the test labels' period or the test features, and that is not within `embargo` observations after the end of the last test label. Precisely: keep `i` if `i + horizon < test[0]` or `i > test[-1] + horizon + embargo`.
```starter
import numpy as np

def purged_splits(n, k, horizon, embargo):
    # your code here
    ...
```
```tests
import numpy as np
def test_cover():
    "Test blocks cover everything once"
    s = purged_splits(103, 5, 3, 2); assert s is not None; assert np.array_equal(np.concatenate([b for _, b in s]), np.arange(103))
def test_rule():
    "Training indices follow the rule"
    for tr, te in purged_splits(100, 4, 5, 3):
        ok = [i for i in range(100) if i + 5 < te[0] or i > te[-1] + 5 + 3]; assert list(tr) == ok, f"block starting at {te[0]}"
def test_noise():
    "Nearest-neighbour memorising gains nothing on noise"
    rng = np.random.default_rng(0); n, h = 600, 12; e = rng.normal(size=n+h); y = np.array([e[i+1:i+1+h].sum() for i in range(n)]); P = np.empty(n)
    for tr, te in purged_splits(n, 5, h, 0): P[te] = y[tr[np.abs(te[:, None]-tr).argmin(1)]]
    assert np.corrcoef(P, y)[0, 1] < .3
```
```sol
import numpy as np

def purged_splits(n, k, horizon, embargo):
    idx = np.arange(n)
    out = []
    for te in np.array_split(idx, k):
        keep = (idx + horizon < te[0]) | (idx > te[-1] + horizon + embargo)
        out.append((idx[keep], te))
    return out
```
! Build a boolean mask over all indices for each block.
?open ml8 model review
A team presents a neural network with 200 features that predicts weekly returns of 500 large US shares, 2005 to 2020. Out-of-sample $R^2$ is 2.5% weekly and the long-short Sharpe ratio is 5. Write your review.
* Says that the numbers are implausibly high and that a leak is the first hypothesis
* Lists specific leaks: scaling on the full sample, restated data, current index members, overlapping labels, use of the close
* Demands a linear benchmark and simple ablations
* Asks for performance by year, by liquidity, after costs, with a one-day delay
* Suggests a decisive test, such as shuffled labels or live paper trading
> A weekly $R^2$ of 2.5% in the most watched shares in the world would make its owners richer than any fund in history. I therefore look for the leak first. Were features standardised with statistics from the full period? Are fundamentals dated by fiscal quarter or by publication? Is the universe today's index? Is the signal computed with a close at which we also trade? Decisive tests: (1) shift all features by one more week: a real signal weakens, a leak collapses. (2) Shuffle labels within dates: performance must vanish. (3) Rebuild one month by hand from raw point-in-time files. Then compare with ridge on ten known signals. Finally, returns by year and size group after costs. If the result survives all this, paper-trade for six months before I believe it.
?card
Bias-variance decomposition.
> Expected squared error = noise + squared bias + variance.
?card
What does ridge do in principal directions?
> It multiplies the coefficient on direction $j$ by $d_j^2/(d_j^2+\lambda)$.
?card
What are purging and embargo?
> Purging removes training observations whose labels overlap the test period. An embargo leaves a gap after it.
?recall Ridge regression as a prior
From memory: derive the ridge estimator, explain its effect in principal directions, and relate $\lambda$ to the strength of the signal.
* First-order condition and closed form
* Shrinkage factors $d_j^2/(d_j^2+\lambda)$
* Bayesian reading $\lambda=\sigma^2/\tau^2$
* Conclusion that weak signals need strong shrinkage, with an example
> Setting the gradient to zero gives $(X^\top X+\lambda I)\beta=X^\top y$. With $X=UDV^\top$ the fit in direction $j$ is multiplied by $d_j^2/(d_j^2+\lambda)$, so poorly determined directions are shrunk most. The estimator is the posterior mean for $\beta\sim\N(0,\tau^2I)$ with $\lambda=\sigma^2/\tau^2$. If 20 predictors together explain 1% of the variance, $\lambda\approx2000$, which with 600 observations keeps only a quarter of the OLS estimate.
