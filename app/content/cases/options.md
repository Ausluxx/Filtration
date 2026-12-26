## Question | Does the options market price a different world one week out?

[[lesson-implied-volatility|The lesson on implied volatility]] extracted the smile for SPY options expiring in January 2021, 197 days away. The same data file holds options expiring on 10 July 2020, eight days after the quote. Short options react more to jumps and less to slow changes in volatility, so the smile should look different. How different is it, and does the *same method* survive?

Write down a prediction before running anything. Will the eight-day smile be steeper or flatter in strike? Will the two curves look more alike if you measure strikes in standard deviations?

## Data | Two expiries, one moment

End-of-day SPY option quotes for 2 July 2020, collected by the author of the *Financial Models Numerical Methods* repository. The closing price of 312.23 is consistent with the file's "percent from last" column. 3 July was a market holiday, so eight calendar days contain five trading days. That matters when $T$ is this small.

```python Load both expiries and apply the same cleaning rule
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import filtration as fl

S = 312.23
days = {"2020-07-10": 8, "2021-01-15": 197}
raw = fl.load("spy_options")
Q = {}
for e in days:
    c = raw[(raw.expiry == e) & (raw.bid > 0) & (raw.ask > raw.bid)].copy()
    c["rel"] = (c.ask - c.bid)/c.mid
    print(e, len(raw[raw.expiry == e]), "quotes,", len(c), "live; median relative spread", f"{c.rel.median():.1%}")
    Q[e] = c.pivot(index="strike", columns="type", values=["mid", "bid", "ask"]).dropna()
```

## Method | Forward, implied volatility, normalised strike

```python Extract both smiles
smile = {}
for e, d in days.items():
    T, q = d/365, Q[e]["mid"]
    near = q[(q.index > .95*S) & (q.index < 1.05*S)]
    F = float(np.median(near.index + near.call - near.put))       # assumes D = 1: safe at these rates and horizons
    rows = []
    for k in q.index:
        kind = "call" if k >= F else "put"
        bid, ask = Q[e].loc[k, ("bid", kind)], Q[e].loc[k, ("ask", kind)]
        if (ask - bid) > .5*q.loc[k, kind]: continue               # spread above half the price: no information
        rows.append((k, fl.implied_vol(q.loc[k, kind], F, k, T, 0, kind)))
    s = pd.DataFrame(rows, columns=["strike", "iv"]).dropna().set_index("strike")
    s["x"] = np.log(s.index/F)
    atm = np.interp(0, s.x, s.iv); s["sd"] = s.x/(atm*np.sqrt(T))
    smile[e] = s
    print(f"{e}: forward {F:.2f}, at-the-money volatility {atm:.1%}, {len(s)} strikes kept")
```

Setting the interest rate to zero is a decision and not an oversight. Six-month bills yielded 0.16%, so discounting changes a price by at most 0.09%. The regression that estimates the rate is unstable at eight days: a one-cent quoting error across a 30-dollar strike range already moves the implied rate by about 1.5 percentage points.

```python Two views of the same smiles
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for e, s in smile.items():
    a = s[s.sd.abs() < 6]
    ax[0].plot(a.index, a.iv, ".-", lw=1, label=f"{days[e]} days"); ax[1].plot(a.sd, a.iv, ".-", lw=1)
ax[0].set_xlabel("strike"); ax[1].set_xlabel("standard deviations from the forward"); ax[0].legend(); ax[0].set_title("In strikes"); ax[1].set_title("In standard deviations")
```

## Results | Steeper in strike, similar in standard deviations

```python Quantify the skew
for e, s in smile.items():
    at = lambda z: np.interp(z, s.sd, s.iv)
    slope = (np.interp(.02, s.x, s.iv) - np.interp(-.02, s.x, s.iv))/.04
    print(f"{days[e]:3d} days: slope {slope:+.2f} vol per unit log-strike;  -2 sd {at(-2):.1%}   ATM {at(0):.1%}   +2 sd {at(2):.1%}   ratio(-2sd/ATM) {at(-2)/at(0):.2f}")
```

## Interpretation | Check your prediction

Per unit of strike the short smile is much steeper. A model with continuous paths and slowly changing volatility generates very little skew over eight days, because volatility has no time to move. That is the main empirical argument for adding **jumps** to equity index models.

Measured in standard deviations, the two curves are far closer. This is why desks quote and interpolate smiles in delta or normalised strike and not in raw strike.

## Limits | What a referee would ask

- Eight days contain five trading sessions. On a trading-day clock, $T=5/252=0.0198$ and not $0.0219$, which raises the short implied volatility by about 5% of its value. The conclusion about slopes survives. The *level* comparison does not come for free.
- One date cannot establish a regularity.
- The liquidity filter removes far strikes, which are the ones that matter most for tail claims.

## Your turn | Extend it and defend it

1. Repeat the analysis with the trading-day clock and report which conclusions change.
2. Fit the SVI curve from [[lesson-implied-volatility|the lesson on implied volatility]] to the eight-day smile and compute the risk-neutral probability of a fall of more than 5%. Compare it with the frequency of 5-session falls that size in `fl.load("spx_vix")`.
3. Explain the gap between the two numbers in at most 150 words, without using the word "irrational".

:::quiz case-options
