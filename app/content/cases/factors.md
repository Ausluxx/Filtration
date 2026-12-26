## Question | Is value a source of return, or a description of risk we already hold?

A portfolio of small, cheap stocks earned 13.9% a year above cash from 1949 to early 2017. Is that skill, compensation for risk, or luck? A **factor model** splits a return into exposures that anyone can buy cheaply and a remainder, **alpha**, that they cannot.

This case works with the same Fama and French construction used by most equity factor models and concentrates on the parts that are easy to get wrong: standard errors, sample splits, and what alpha does and does not show.

## Data | Sixty-eight years of US factor returns

Monthly returns from Kenneth French's data library, January 1949 to March 2017, as distributed with the `linearmodels` package. `S1V5` means size quintile 1 (small) and value quintile 5 (high book-to-market). `RF` is the monthly Treasury bill return. The file ends in 2017. For a current study, download the latest version from the library.

```python Factors at a glance
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import filtration as fl
d = fl.load("french_monthly")
F = ["MktRF", "SMB", "HML", "Mom"]
const = np.random.default_rng(0).normal(size=(len(d), 0))
tab = pd.DataFrame({f: {"mean % pa": d[f].mean()*1200, "vol % pa": d[f].std()*np.sqrt(12)*100, "Sharpe": d[f].mean()/d[f].std()*np.sqrt(12),
      "t (Newey-West 6)": fl.ols(d[f], const, 6)["t"][0]} for f in F}).T
tab.round(2)
```

## Method | From one factor to three

The CAPM says that expected excess returns are proportional to market beta: $R_i-R_f=\alpha_i+\beta_i(R_m-R_f)+\varepsilon_i$ with $\alpha_i=0$. Fama and French (1993) add two long-short portfolios, SMB (small minus big) and HML (high minus low book-to-market).

```python Regressions with autocorrelation-robust standard errors
rows = []
for name, label in (("S1V1","small growth"), ("S1V5","small value"), ("S5V1","large growth"), ("S5V5","large value")):
    y = d[name] - d.RF
    c, f = fl.ols(y, d["MktRF"], 6), fl.ols(y, d[["MktRF","SMB","HML"]], 6)
    rows.append({"portfolio": label, "excess % pa": y.mean()*1200, "CAPM alpha": c["beta"][0]*1200, "t ": c["t"][0], "CAPM R2": c["r2"],
                 "FF3 alpha": f["beta"][0]*1200, "t": f["t"][0], "b": f["beta"][1], "s": f["beta"][2], "h": f["beta"][3], "FF3 R2": f["r2"]})
pd.DataFrame(rows).set_index("portfolio").round(2)
```

## Results | Read the alphas, then doubt them

Small value has a CAPM alpha of 5.65% (t = 3.3). Adding SMB and HML cuts it to 1.44% (t = 2.5) and raises $R^2$ from 0.62 to 0.95. Most of the "skill" was exposure.

The three-factor model has failures of its own. Small growth has an alpha of −6.4% with a t-statistic of −5.1, a well-known problem for this model. If the model were right, none of the corner portfolios should have a significant alpha.

```python Has the value premium been stable?
periods = {"1949-1989": ("1949-01","1989-12"), "1990-2017": ("1990-01","2017-03"), "2007-2017": ("2007-01","2017-03")}
out = {}
for k, (a, b) in periods.items():
    x = d.loc[a:b]
    out[k] = {f: f"{x[f].mean()*1200:.1f}  (t {fl.ols(x[f], np.empty((len(x),0)), 6)['t'][0]:.1f})" for f in F}
pd.DataFrame(out)
```

```python Ten-year rolling premium
r10 = d[["HML","Mom"]].rolling(120).mean()*1200
ax = r10.set_index(r10.index.to_timestamp()).plot(title="Average premium over the previous ten years, % a year"); ax.axhline(0, color="k", lw=.8)
```

## Two more factors | Low volatility built by hand, and what can be said about quality

The file contains value, size and momentum. **Low volatility** we can build ourselves: each month hold the four industries with the lowest beta over the past five years and sell the four with the highest, each side scaled by its own past beta (the idea behind Frazzini and Pedersen's "betting against beta", 2014). Everything uses data up to the month before.

```python A low-beta factor from twelve industries
I = d.loc[:, "NoDur":"Other"].sub(d.RF, axis=0); mk = d["MktRF"]
beta = I.rolling(60).cov(mk).div(mk.rolling(60).var(), axis=0).shift(1)          # known before the month begins
rank = beta.rank(axis=1); lo, hi = rank <= 4, rank >= 9
side = lambda m: I.where(m).mean(axis=1)/beta.where(m).mean(axis=1)              # each leg scaled to an expected beta of one
LB = (side(lo) - side(hi)).loc["1954-02":]
for a, b in (("1954-02", "1989-12"), ("1990-01", "2017-03")):
    y = LB.loc[a:b]; x = d.loc[y.index, F]; m, c = fl.ols(y, np.empty((len(y), 0)), 6), fl.ols(y, x, 6)
    print(f"{a[:4]} to {b[:4]}: mean {y.mean()*1200:5.2f}% a year (t {m['t'][0]:4.1f})   four-factor alpha {c['beta'][0]*1200:5.2f}% (t {c['t'][0]:4.1f})   market beta {c['beta'][1]:.2f}")
```

The premium survives in both halves, about 7.6% a year. Its four-factor alpha loses significance after 1989. Note two things that a sceptic would raise. The market beta is 0.2 and not zero, so past betas underestimate the future beta gap. And the long side is levered, at the Treasury bill rate and without costs.

**Quality** is different. We have one cross-section of company accounts and no history of what was known when. That allows a definition and a description. It does not allow a claim about returns.

```python Quality: define it, describe it, and stop there
q = fl.load("fundamentals").dropna(subset=["cfo", "assets", "net_income", "equity"]); q = q[q.assets > 0].copy()
q["cash return"] = q.cfo/q.assets; q["accruals"] = (q.net_income - q.cfo)/q.assets; q["leverage"] = 1 - q.equity/q.assets
z = q[["cash return", "accruals", "leverage"]].rank(pct=True); q["quality"] = (z["cash return"] + (1 - z["accruals"]) + (1 - z["leverage"]))/3
print(z.corr(method="spearman").round(2).to_string()); top = q[q.quality >= q.quality.quantile(.8)]
print("share of the top fifth by industry:"); print((top.industry.value_counts(normalize=True).head(5)*100).round(0).to_string())
```

Before you read the industry list as a result: banks have high leverage by nature, and software companies few assets. An unadjusted quality score is partly a sector bet. [[case-screening|The screening project]] shows how to rank within sectors.

## Interpretation | Three stories that fit the same data

HML earned 5.1% a year to 1989 and 2.7% afterwards, when it can no longer be distinguished from zero at the usual 5% level (t = 1.1). In the decade to 2017 it lost money. Three explanations are consistent with that:

1. **Risk.** Value is a real risk premium, and a long bad stretch is what risk looks like.
2. **Arbitrage.** Publication in the early 1990s attracted capital that removed most of it.
3. **Data mining.** Researchers tried many sorting variables, and value was among the lucky ones.

A single series of returns cannot separate them. Evidence from other countries, other asset classes and genuinely later data can help. Harvey, Liu and Zhu (2016) argue that after decades of collective searching, a new factor should clear a t-statistic of about 3, not 2.

:::warn A t-statistic of 2 is not enough here
If 20 useless factors are tested at the 5% level, the chance that at least one looks significant is $1-0.95^{20}=64\%$. Count the tests you ran, including the ones you discarded.
:::

## Limits | Practical distance from an investable strategy

- These portfolios ignore trading costs, and small-value stocks are expensive to trade.
- HML shorts growth stocks. Borrowing costs and short-sale constraints are not included.
- Loadings are assumed constant for 68 years.
- Factor returns are US only. Do not carry the conclusion to Indian equities without testing it there.

## Your turn | Extensions

1. Add momentum as a fourth factor. What happens to the small-value alpha, and why might that be?
2. Regress the twelve industry portfolios on the three factors. How many alphas are significant at 5%? How many would you expect by chance?
3. Estimate the small-value HML loading in 60-month rolling windows. Is constancy defensible?

:::quiz case-factors
