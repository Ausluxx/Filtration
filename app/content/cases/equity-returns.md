## Question | What does the statistical fingerprint of equity returns look like?

Every model in this course makes claims about returns: normal or not, independent or not, constant variance or not. Before using a model, look at the data and record which claims fail and by how much. These regularities appear across markets and decades and are known as **stylised facts**.

## Data | Eight large US companies and the S&P 500

Dividend-adjusted closing prices for eight stocks, 27 December 2021 to 24 December 2026, and the S&P 500 index level from March 2007. "Adjusted" means that dividends and splits have been folded into past prices so that a price ratio is a total return.

```python Load and compute log returns
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import filtration as fl
P = fl.load("equities")
R = np.log(P).diff().dropna()
print(P.index[0].date(), "to", P.index[-1].date(), " rows:", len(P), " missing:", int(P.isna().sum().sum()))
summary = pd.DataFrame({
    "mean % pa": R.mean()*25200, "vol % pa": R.std()*np.sqrt(252)*100, "skew": R.skew(),
    "excess kurtosis": R.kurt(), "worst day %": R.min()*100})
summary.round(2)
```

**A warning about this table.** These eight companies were chosen because they are large *today*. A stock that collapsed between 2021 and 2026 is not a candidate. The means are inflated by **survivorship bias**, and NVIDIA's most of all. The dispersion and dependence results below are much less affected.

## Fact one | Tails are far heavier than normal

```python Twenty years of the index against a normal and a Student t
from scipy import stats
s = np.log(fl.load("spx_vix")["spx"]).diff().dropna()
z = (s - s.mean())/s.std()
nu, loc, scale = stats.t.fit(s)
print(f"excess kurtosis {z.kurt():.1f}   fitted Student t degrees of freedom {nu:.2f}")
x = np.linspace(-.12, .12, 400)
plt.hist(s, 160, density=True, alpha=.35, label="S&P 500 daily")
plt.plot(x, stats.norm.pdf(x, s.mean(), s.std()), label="normal"); plt.plot(x, stats.t.pdf(x, nu, loc, scale), label=f"Student t, {nu:.1f} df")
plt.yscale("log"); plt.ylim(1e-3, 100); plt.legend(); plt.title("On a log scale the tails are the story")
```

The fitted t has about 2.4 degrees of freedom. Taken literally, that distribution has infinite kurtosis, so the *sample* kurtosis of 12.3 is not converging to anything. It is set by a few days. Dropping October 2008 and March 2020, two months out of 238, cuts it to roughly half. Quote kurtosis with suspicion.

## Fact two | Returns barely remember, their size remembers for months

```python Autocorrelation of returns and of absolute returns
lags = np.arange(1, 61)
a, b = fl.autocorr(s, 60)[1:], fl.autocorr(s.abs(), 60)[1:]
band = 1.96/np.sqrt(len(s))
plt.bar(lags, b, label="absolute returns", alpha=.8); plt.bar(lags, a, label="returns"); plt.axhline(band, color="k", lw=.8, ls="--"); plt.axhline(-band, color="k", lw=.8, ls="--")
plt.legend(); plt.xlabel("lag in days"); plt.title("Volatility clusters")
print("lag 1: returns", a[0].round(3), " absolute returns", b[0].round(3), "  lag 60 absolute", b[-1].round(3), "  band", round(band, 3))
```

The first-order autocorrelation of returns is −0.12, outside the naive band. Is that a trading opportunity? The band assumes constant variance, which Fact two itself refutes. Allow for changing variance and test again.

```python Is the negative autocorrelation robust?
y, x = s.values[1:], s.values[:-1]
for L in (0, 10):
    o = fl.ols(y, x, lags=L); print("plain OLS     " if L == 0 else "Newey-West(10)", "slope", o["beta"][1].round(3), " t =", o["t"][1].round(2))
calm = (s.index.year != 2008) & (s.index.year != 2020)
print("excluding 2008 and 2020: slope", fl.ols(s[calm].values[1:], s[calm].values[:-1], lags=10)["beta"][1].round(3))
```

## Fact three | Correlations are not constants

```python Average pairwise correlation through time
roll = R.rolling(126).corr().dropna()
n = R.shape[1]
avg = roll.groupby(level=0).apply(lambda m: (m.values.sum() - n)/(n*(n-1)))
avg.plot(title="Average pairwise correlation, 126-day window"); plt.ylabel("correlation"); plt.xlabel("")
print(f"full sample {(R.corr().values.sum()-n)/(n*(n-1)):.2f}   range of rolling estimates {avg.min():.2f} to {avg.max():.2f}")
R.corr().round(2)
```

Part of this movement is sampling noise. With 126 observations the standard error of a single correlation is about $(1-\rho^2)/\sqrt{126}\approx0.08$. The average of 28 pairs is steadier, but the pairs are not independent. Exercise 2 asks how much is real.

## Interpretation | Implications for modelling

| Claim | Verdict | Use instead |
|---|---|---|
| Normal daily returns | Rejected decisively | Student t or filtered historical simulation for tails |
| Independent returns | Roughly right for direction, wrong for size | GARCH-type volatility |
| Constant correlation | Doubtful | Stress correlations, never only volatilities |
| Known expected returns | Not supported by five years of data | Shrink, or avoid using them |

For a fundamental analyst, the practical message is about *surprise*. A 4% daily move is a 3.8-standard-deviation event for KO and a 1.2-standard-deviation event for NVDA. "The stock moved 4% on earnings" is not a fact until it is scaled by the volatility of that stock.

## Your turn | Extensions

1. Reproduce the summary table for non-overlapping weekly returns. Which statistics move towards the normal and which do not?
2. Simulate eight correlated normal series with *constant* correlation equal to the full-sample matrix, using `np.linalg.cholesky`. Run the rolling window on them 200 times. Does the observed range lie outside the simulated one?
3. Write a one-paragraph statement about the return distribution that you would be willing to defend to a risk committee.

:::quiz case-equity-returns
