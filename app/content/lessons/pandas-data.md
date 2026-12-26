---
title: pandas and market data
mins: 85
sum: Dates, joins, resampling and missing values. How to handle real tables without letting the future leak into the past.
pre: numpy
out: Align series by date without losing or inventing data; Compute returns, rolling statistics and group results correctly; Detect look-ahead in a data pipeline
read: ml4t ~ The chapters on market and fundamental data, for the variety of real sources. | fpp ~ The chapter on time-series graphics.
---
## Problem | Two correct tables, one wrong study

You download a table of prices and a table of earnings. Each is correct. You join them on the date and test whether low price-to-earnings predicts high returns. It works beautifully. It is also wrong: the earnings for December were published in March, and your join gave them to you in December.

Most errors in empirical finance are not in the statistics. They happen earlier, when two tables meet. pandas is the tool that makes these operations explicit, and its central idea is that **data are matched by label and not by position**.

## Mathematics | Series, frames and alignment

A **Series** is an array with an **index** of labels. A **DataFrame** is a set of columns that share one index. For market data the index is time.

:::def Alignment
Arithmetic between two pandas objects matches labels first. A label that is present in only one of them produces `NaN` in the result. Nothing is shifted silently.
:::

| Return | Definition | Adds up across |
|---|---|---|
| simple | $R_t=P_t/P_{t-1}-1$ | assets: $\sum w_iR_{i,t}$ |
| log | $r_t=\ln(P_t/P_{t-1})$ | time: $\sum_tr_t$ |

Use simple returns for portfolios and log returns for compounding over time. Mixing them is a common, small and persistent error.

:::def Rolling and expanding windows
`x.rolling(60).mean()` at date $t$ uses the 60 values *ending at* $t$. `x.expanding()` uses everything up to $t$. Neither looks forward. `shift(1)` moves values one row later, so that the row for $t$ holds yesterday's number.
:::

## Derivation | Why a signal must be shifted

:::derive The profit of a signal, with the right timing
-- Fix what is known when
At the close of day $t$ you know $P_t$ and can compute a signal $s_t$. The return $R_t$ from $t-1$ to $t$ is already over.
-- Assign the position
A position chosen with $s_t$ earns the *next* return $R_{t+1}$. So the strategy return on day $t$ is $s_{t-1}R_t$, in code `signal.shift(1) * returns`.
-- See what the error does
Suppose $s_t=\operatorname{sign}(R_t)$, and forget the shift. The strategy return is $|R_t|$: always positive. With the shift it is $\operatorname{sign}(R_{t-1})R_t$, whose average is close to zero if returns are uncorrelated.
-- Generalise
Every number in the row for day $t$ must have been available before the position for day $t$ was taken. For fundamentals this means the *filing date* and not the end of the period.
:::

## Worked example | Resampling by hand

Monthly simple returns are 2%, −1% and 3%. The quarterly return is $1.02\times0.99\times1.03-1=4.01\%$ and not the sum, 4%. In log returns, $0.01980-0.01005+0.02956=0.03931$ and $e^{0.03931}-1=4.01\%$. Both routes agree. Averaging monthly returns to 1.33% and multiplying by three gives 4%, close here and badly wrong for volatile assets over long periods.

## Experiment | A window that sees the future

:::fig lookahead

Move the shift from 1 to 0. A worthless signal becomes a money machine. When a backtest looks too good, this is the first thing to check.

## Python | Real tables

```python Load, look, and check before computing
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
sh = fl.load("shiller")
print(sh.shape, sh.index.min(), "to", sh.index.max())
print("duplicate dates:", sh.index.duplicated().sum(), "  sorted:", sh.index.is_monotonic_increasing)
print(sh.isna().sum()[lambda s: s > 0])            # which columns have holes?
sh.loc["2008-09":"2009-03", ["price", "earnings", "cape"]].round(1)
```

```python Returns, resampling and rolling windows
p = sh.price
r = p.pct_change()
yearly = (1 + r).groupby(p.index.year).prod() - 1              # compound within each year
print("worst years\n", yearly.nsmallest(5).map("{:.1%}".format).to_string())
vol = r.rolling(36).std()*np.sqrt(12)
fig, ax = plt.subplots(); ax.plot(vol.index.year + vol.index.month/12, vol); ax.set_title("Three-year rolling volatility of US stocks, monthly averages");
```

Shiller's prices are monthly *averages* of daily closes. Averaging smooths, so this volatility is lower than the true one, and consecutive returns are artificially correlated. Knowing how a table was made matters more than knowing pandas.

```python Joining on what was known at the time
filings = pd.DataFrame({"filed": pd.to_datetime(["2025-02-10", "2025-05-08", "2025-08-07"]),
                        "period": ["2024Q4", "2025Q1", "2025Q2"], "eps": [2.10, 2.25, 2.05]})
trades = pd.DataFrame({"date": pd.to_datetime(["2025-01-31", "2025-03-31", "2025-06-30", "2025-08-07"])})
known = pd.merge_asof(trades, filings, left_on="date", right_on="filed", allow_exact_matches=False)
known                                                        # the latest filing strictly before each trade
```

`merge_asof` is the most important join in finance: for each row on the left it takes the most recent row on the right. On 7 August the new report is out that same day, and we refuse to use it.

```python Group, transform, and compare
fu = fl.load("fundamentals").dropna(subset=["net_income", "equity"]).query("equity > 0").copy()
fu["roe"] = fu.net_income/fu.equity
big = fu.groupby("industry").filter(lambda g: len(g) >= 8).copy()
big["vs_peers"] = big.roe - big.groupby("industry").roe.transform("median")     # same length as the table
print(big.groupby("industry").roe.agg(["count", "median"]).sort_values("median").round(3).tail(5))
```

## Validation | Tests for a data pipeline

```python Five questions to ask any table
def audit(x, freq="M"):
    full = pd.period_range(x.index.min(), x.index.max(), freq=freq)
    return {"rows": len(x), "missing dates": len(full.difference(x.index)), "duplicates": int(x.index.duplicated().sum()),
            "non-positive": int((x <= 0).sum()), "largest move": f"{x.pct_change().abs().max():.1%} in {x.pct_change().abs().idxmax()}"}
print(audit(sh.price))

def leaks(make_signal, prices, t):
    """Change the future and see whether the signal at t moves."""
    fake = prices.copy(); fake.iloc[t+1:] *= 1.5
    return not np.isclose(make_signal(prices).iloc[t], make_signal(fake).iloc[t])
print("rolling mean leaks: ", leaks(lambda p: p.rolling(12).mean(), sh.price, 500))
print("full-sample z-score:", leaks(lambda p: (p - p.mean())/p.std(), sh.price, 500))
```

The leak test is worth keeping for life. Alter the future. If yesterday's signal changes, it was looking ahead. Standardising with full-sample statistics fails the test, and that mistake is in many published notebooks.

## Interpretation | A checklist before any analysis

- **What is the timestamp?** The period described, the date published, or the date downloaded?
- **Who is missing?** A table of today's index members contains only survivors.
- **What was adjusted?** Splits and dividends change past prices. Two vendors will differ.
- **How many rows did the join drop?** Print the count before and after each merge.

## Limits | Where pandas will not save you

- **It cannot know your intention.** `ffill` on a delisted stock invents a price for ever.
- **Chained assignment.** Modifying a filtered table may or may not change the original. Use `.copy()` and `.loc[rows, col] = value`.
- **Scale.** Everything lives in memory. Tick data for a year needs a database or a columnar format.

## Assessment

:::quiz pandas-data

=== questions
?mc pd1 1 alignment
Two Series of daily prices come from markets with different holidays. What does `a - b` return on a day when only one market was open?
* `NaN`, because labels that are present in only one series do not match
- The price of the open market
- The difference from the closed market's last price
- An error about unequal lengths
> pandas aligns by label and marks what it cannot match. Filling the gap is your decision, and must be explicit.
?mc pd2 1 look-ahead
Which of these uses information from the future?
* Ranking stocks each month by a score standardised with the full-sample mean
- A 60-day rolling volatility ending today, applied to tomorrow's position
- An expanding-window mean up to yesterday
- `signal.shift(1) * returns`
> The full-sample mean contains later data. The other three use only the past.
?mc pd3 1 return arithmetic
You want a portfolio's return for one day from its assets' returns. You should
* take the weighted average of simple returns
- take the weighted average of log returns
- add up the log returns
- compound the simple returns across assets
> Money adds across assets, so simple returns average with weights. Log returns add over time.
?num pd4 compounding | 1.1*0.8*1.15-1 | 0.0005
Annual returns are +10%, −20% and +15%. What is the total return over three years, as a decimal?
> $1.10\times0.80\times1.15-1=0.012$, although the arithmetic average is +1.67% a year.
?num pd5 look-ahead | 252*0.01*sqrt(2/pi) | 0.02
Daily returns are normal with mean 0 and standard deviation 1%. A buggy backtest holds sign(today's return) during today. What average annual return (252 days, no compounding) does it report, as a decimal?
> $\E|R|=0.01\sqrt{2/\pi}=0.00798$ a day, or 201% a year, from a series with no predictability at all.
?code pd6 3 point-in-time joins | As-of join from first principles
Write `latest_known(trade_dates, filed, values, lag_days=1)`. For each trade date return the value from the latest filing made at least `lag_days` before it, or `np.nan` if there is none. Filings may arrive unsorted.
```starter
import numpy as np, pandas as pd

def latest_known(trade_dates, filed, values, lag_days=1):
    # your code here
    ...
```
```tests
import numpy as np, pandas as pd
F = ["2025-05-08", "2025-02-10", "2025-08-07"]; V = [2.25, 2.10, 2.05]
def test_basic():
    "Uses the latest filing before each trade"
    got = np.asarray(latest_known(["2025-03-31", "2025-06-30"], F, V), float); assert np.allclose(got, [2.10, 2.25]), f"got {got}"
def test_none():
    "NaN before the first filing"
    assert np.isnan(np.asarray(latest_known(["2025-01-31"], F, V), float)[0])
def test_same_day():
    "A filing on the trade date itself is not used"
    assert np.allclose(np.asarray(latest_known(["2025-08-07", "2025-08-08"], F, V), float), [2.25, 2.05])
def test_lag():
    "A longer lag is respected"
    assert np.allclose(np.asarray(latest_known(["2025-05-20"], F, V, lag_days=30), float), [2.10])
```
```sol
import numpy as np, pandas as pd

def latest_known(trade_dates, filed, values, lag_days=1):
    f = pd.Series(values, index=pd.to_datetime(list(filed)), dtype=float).sort_index()
    out = []
    for d in pd.to_datetime(list(trade_dates)):
        ok = f[f.index <= d - pd.Timedelta(days=lag_days)]
        out.append(ok.iloc[-1] if len(ok) else np.nan)
    return np.array(out)
```
! Sort the filings, keep those with `filed <= date - lag`, and take the last.
?open pd7 data design
You receive a file of 500 current index members with ten years of prices and annual fundamentals, and are asked to test a value strategy. Write a one-page data plan: what is wrong with the file, what you would request, and which automatic checks you would run.
* Survivorship: today's members were chosen by success
* Fundamentals need publication dates and as-reported values, not later restatements
* Corporate actions: splits, dividends and delisting returns
* Automatic checks for duplicates, gaps, extreme moves and rows lost in joins
* A leak test in which altering future data must not change past signals
> The list is conditioned on survival, so any strategy tilted to risky cheap stocks will look too good. Request historical membership or the full listed universe with delisted names and delisting returns, as-reported fundamentals with filing dates, and adjustment factors. Checks: unique (date, id), trading-calendar gaps, daily moves above 50% explained by a corporate action, positive prices, row counts before and after each join, and the leak test on every signal. Record the version of every download.
?card
Which returns add across assets and which add over time?
> Simple returns add across assets with weights. Log returns add over time.
?card
How do you test whether a signal leaks future information?
> Alter all data after date $t$ and recompute. The signal at $t$ must not change.
?card
What does `merge_asof` do, and why does it matter?
> For each left row it takes the most recent right row by date, so fundamentals are joined as they were known at that time.
