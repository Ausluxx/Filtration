---
title: Statistical arbitrage and mean reversion
mins: 95
sum: Trading a spread and not a price. Cointegration, half-life, optimal entry, and why most pairs that look perfect are not.
pre: time-series, sde, backtesting
out: Test for cointegration with the right critical values; Estimate an Ornstein-Uhlenbeck spread and its half-life with bias in mind; Design entry, exit and size, and count false discoveries
read: arbitragelab ~ Implementations of many pairs methods, each with its paper. | backtesting ~ For turning the rules into a trade log.
---
## Problem | Two dogs on a lead

A drunk leaves a bar with her dog. Each wanders unpredictably. But the dog never strays far, because of the lead. You cannot forecast where either will be in an hour. You *can* forecast that the distance between them will be small. (The story is Michael Murray's, from 1994, and it is still the best definition of cointegration.)

Two oil companies, two share classes of one firm, a fund and its holdings: if a lead exists, buy the one that lags and sell the one that leads. In the mid-1980s this made Morgan Stanley's pairs group famous. The difficulty is not the trade. It is knowing whether there is a lead, or whether two strangers happened to walk the same way for a while.

## Mathematics | Cointegration and the spread

:::def Cointegration
Two series with unit roots, $x_t$ and $y_t$, are cointegrated if some combination $s_t=y_t-\beta x_t-\alpha$ is stationary.
:::

**Engle-Granger test.** Regress $y$ on $x$, then test the residuals for a unit root. The residuals were *chosen* to look as stationary as possible, so the critical values are stricter: about −3.34 at 5% for two series, not −2.86.

The spread is modelled as an Ornstein-Uhlenbeck process, $\dd s=\kappa(\theta-s)\dd t+\sigma\dd W$:

$$\text{half-life}=\frac{\ln2}{\kappa},\qquad\text{stationary s.d.}=\frac{\sigma}{\sqrt{2\kappa}},\qquad z_t=\frac{s_t-\theta}{\sigma/\sqrt{2\kappa}}.$$

The half-life decides whether a trade is practical. Two days: costs eat it. Two years: you may not live, professionally, to see it.

## Derivation | How much to hold

:::derive The optimal position in a mean-reverting spread
-- Set up
Wealth changes by $\dd W=N\dd s$ for a position $N$. For a short horizon and risk aversion $\gamma$, maximise $\E[\dd W]-\frac\gamma2\Var[\dd W]$ per unit of time.
-- Insert the dynamics
$N\kappa(\theta-s)-\tfrac\gamma2N^2\sigma^2$.
-- Maximise
$$N^*=\frac{\kappa(\theta-s)}{\gamma\sigma^2}.$$
-- Read it
The position is *linear* in the distance from the mean. It grows as the spread moves against you. This is correct if the model is right, and ruinous if the lead has broken. Thresholds and stop losses are crude ways of admitting that the model may be wrong.
-- Expected profit rate
$\E[N^*\kappa(\theta-s)]=\dfrac{\kappa^2}{\gamma\sigma^2}\cdot\dfrac{\sigma^2}{2\kappa}=\dfrac\kappa{2\gamma}$. Faster reversion is better. The size of the spread's volatility does not matter, because you scale to it. Costs change this: they favour wide spreads.
:::

:::derive Why estimated reversion is too fast
-- Recall the bias of an AR(1)
$\E[\hat\phi]-\phi\approx-\dfrac{1+3\phi}n$.
-- Translate it to a half-life
True $\phi=0.98$ has a half-life of 34 days. With 250 days the bias is −0.016, so on average you see $\hat\phi=0.964$: a half-life of 19 days.
-- Consider the extreme
A pure random walk, $\phi=1$, gives $\hat\phi\approx0.984$ or lower. You *always* find reversion. The question is whether you find more than a random walk would show.
:::

## Worked example | A trade from start to finish

Daily spread, in percent: $\phi=0.95$, $\sigma=0.8$, mean 0. The cost for a round trip in both legs is 0.20%.

- Stationary standard deviation: $0.8/\sqrt{1-0.9025}=2.56$. Half-life: $\ln0.5/\ln0.95=13.5$ days.
- Enter at $z=1.5$: the spread is 3.84. Exit at $z=0.5$: 1.28. Gross gain 2.56%, net 2.36%.
- Expected time from 3.84 to an *expected* 1.28: $\ln(1/3)/\ln0.95=21$ days. The actual time varies widely.
- Risk on the way: the standard deviation of the 21-day change is $0.8\sqrt{\frac{1-0.95^{42}}{1-0.9025}}=2.41\%$. The gain is of the same size as the noise. One trade proves nothing. Many independent trades might.

## Experiment | Trade a spread, then cut the lead

:::fig pair-trade

Turn on the break. The entry signal becomes strongest exactly when the relationship is dead.

## Python | Search for pairs, honestly

```python How many pairs would you find where there are none?
import numpy as np, pandas as pd, matplotlib.pyplot as plt, itertools
import filtration as fl
def adf_t(s): ds, l = np.diff(s), s[:-1]; o = fl.ols(ds, l); return o["t"][1]
def eg(y, x): o = fl.ols(y, x); return adf_t(o["resid"]), o["beta"][1]
rng = np.random.default_rng(0); K, n = 12, 500; cnt, wrong = [], []
for _ in range(20):
    P = (rng.standard_normal((n, K))*.01 + rng.standard_normal((n, 1))*.01).cumsum(0)              # a common market, no cointegration
    t = np.array([eg(P[:, i], P[:, j])[0] for i, j in itertools.combinations(range(K), 2)]); cnt.append((t < -3.34).mean()); wrong.append((t < -2.86).mean())
print(f"66 pairs of unrelated random walks: 'cointegrated' {np.mean(cnt):.1%} with the right critical value, {np.mean(wrong):.1%} with the ordinary ADF value")
```

```python Real data: pairs of US industries, chosen in one half, examined in the other
f = fl.load("french_monthly"); L = np.log(1 + f.loc[:, "NoDur":"Other"]).cumsum(); h = len(L)//2; out = []
for a, b in itertools.combinations(L.columns, 2):
    y, x = L[a].values, L[b].values; t, beta = eg(y[:h], x[:h]); s = y - beta*x; out.append((a, b, t, adf_t(s[h:]), s[:h].std(), np.abs(s[h:] - s[:h].mean()).max()/s[:h].std()))
R = pd.DataFrame(out, columns=["y", "x", "t first half", "t second half", "sd", "largest later deviation, in sd"]).sort_values("t first half")
print(f"passed in the first half: {(R['t first half'] < -3.34).sum()} of 66 (chance alone: about 3)"); print(R.head(5).round(2).to_string(index=False))
print("median largest deviation later:", R["largest later deviation, in sd"].median().round(1), "standard deviations")
```

Not one of the 66 pairs passes the correct test in the first half. (Three would be expected by chance if the pairs were independent, but they share industries.) With the ordinary ADF value you might have accepted the best few. Look at what happened to them later: seven to sixteen standard deviations away from the old mean. An industry is not on a lead. Cointegration should have a *reason*: the same cash flows, a conversion right, an arbitrageur who can close the gap.

```python Estimate and trade a spread that really reverts
phi, sig = .95, .8; s = np.zeros(2500); e = rng.standard_normal(2500)*sig
for t in range(1, 2500): s[t] = phi*s[t-1] + e[t]
def trade(s, enter, leave, cost):
    pos = np.zeros(len(s)); sd = np.std(s[:500])
    for t in range(500, len(s)):
        z = s[t]/sd; p = pos[t-1]; pos[t] = -np.sign(z) if p == 0 and abs(z) > enter else (0 if p != 0 and -p*z < leave else p)
    pnl = pos[:-1]*np.diff(s) - cost*np.abs(np.diff(pos)); return pnl[500:], np.abs(np.diff(pos)).sum()/2
rows = [[en, *(lambda q: [q[0].sum(), q[1], q[0].mean()/q[0].std()*252**.5])(trade(s, en, 0, .1))] for en in (.5, 1, 1.5, 2)]
print(pd.DataFrame(rows, columns=["entry z", "profit, points", "round trips", "Sharpe"]).round(2).to_string(index=False))
```

## Validation | The estimator, the test, and a broken lead

```python Bias of the half-life and size of the test
def sim(phi, n, m=2000):
    x = np.zeros((m, n)); e = rng.standard_normal((m, n))
    for t in range(1, n): x[:, t] = phi*x[:, t-1] + e[:, t]
    a, b = x[:, :-1], x[:, 1:]; am = a - a.mean(1, keepdims=True); return (am*b).sum(1)/(am**2).sum(1)
for phi in (.95, .98, 1.0):
    k = np.median(sim(phi, 250)); print(f"true phi {phi}: half-life {np.log(.5)/np.log(phi) if phi < 1 else np.inf:6.1f} days, median estimate {np.log(.5)/np.log(k):5.1f}")
t = [eg(rng.standard_normal(500).cumsum(), rng.standard_normal(500).cumsum())[0] for _ in range(2000)]; print("5% quantile of the Engle-Granger statistic:", np.quantile(t, .05).round(2))
b = s.copy(); b[1500:] += np.linspace(0, 15, 1000); print("profit with the lead intact and cut:", trade(s, 1.5, 0, .1)[0].sum().round(1), trade(b, 1.5, 0, .1)[0].sum().round(1))
```

## Interpretation | What a professional asks first

1. **Why should the spread revert?** Name the mechanism before the test.
2. **Who is on the other side, and why now?** A gap is usually a payment for providing liquidity to someone in a hurry.
3. **What does a broken relationship look like,** and at which point will I accept it?

## Limits | August 2007

- **Crowding.** When many funds hold the same spreads, one forced sale moves them all. In the week of 6 August 2007 many market-neutral funds lost heavily in days on positions with no common market exposure.
- **Borrowing.** The short leg must be borrowed, at a cost, and can be recalled.
- **Changing $\beta$.** Mergers, new business lines and index changes end relationships overnight.

## Assessment

:::quiz stat-arb

=== questions
?mc sa1 1 cointegration
Two price series have a return correlation of 0.95. This implies
* nothing about whether their spread returns to a fixed level
- that they are cointegrated
- that the spread is stationary
- that a pairs trade is profitable
> Correlation concerns changes, cointegration concerns levels. Two series with highly correlated returns can still drift apart for ever.
?mc sa2 1 cointegration
Why are Engle-Granger critical values stricter than those of the ordinary ADF test?
* The regression picks the combination whose residuals look most stationary
- Two series contain twice the noise
- Prices are not normally distributed
- The residuals have mean zero
> Estimating $\beta$ gives the residuals a head start.
?mc sa3 1 position sizing
In the optimal rule $N^*\propto(\theta-s)$, a loss caused by a widening spread leads to
* a larger position
- a smaller position
- closing the position
- no change
> The model says that the opportunity has improved. This is why model failure is so expensive for this strategy.
?num sa4 half-life | log(0.5)/log(0.97) | 0.1
A spread follows an AR(1) with $\phi=0.97$ per day. What is its half-life in days?
> $\ln0.5/\ln0.97=22.8$.
?num sa5 stationary distribution | 6/(0.5/sqrt(1-0.99**2)) | 0.02
$\phi=0.99$, daily shock 0.5. The spread is 6 above its mean. What is its z-score?
> Stationary s.d. $0.5/\sqrt{0.0199}=3.54$, and $6/3.54=1.69$.
?expr sa6 position sizing | k,m,x,g,s | k*(m-x)/(g*s^2)
Give the optimal position for reversion speed $k$, mean $m$, spread $x$, risk aversion $g$ and volatility $s$.
> Maximise $Nk(m-x)-\frac g2N^2s^2$.
?code sa7 3 estimating mean reversion | From an AR(1) to an OU process
Write `fit_ou(s, dt)` that estimates $(\kappa,\theta,\sigma)$ from equally spaced observations, by a regression of $s_{t+1}$ on $s_t$ and the exact relation between the discrete and continuous processes. Return `None` if the estimated $\phi$ is not between 0 and 1.
```starter
import numpy as np

def fit_ou(s, dt):
    # your code here
    ...
```
```tests
import numpy as np
def path(k, th, sg, dt, n, seed=0):
    rng = np.random.default_rng(seed); f = np.exp(-k*dt); v = sg*np.sqrt((1-f*f)/(2*k)); x = np.empty(n); x[0] = th
    for t in range(1, n): x[t] = th + f*(x[t-1]-th) + v*rng.normal()
    return x
def test_recovery():
    "Recovers planted parameters from a long sample"
    got = fit_ou(path(8., 1.5, .6, 1/252, 200000), 1/252); assert got is not None; k, th, sg = got; assert abs(k-8) < .5 and abs(th-1.5) < .02 and abs(sg-.6) < .005, got
def test_coarse():
    "Uses the exact relation, also for coarse steps"
    k, th, sg = fit_ou(path(8., 1.5, .6, .1, 100000), .1); assert abs(k-8) < .15 and abs(sg-.6) < .01, f"{k:.2f}, {sg:.3f}: did you use sigma = residual/sqrt(dt)?"
def test_trend():
    "Returns None for an explosive series"
    assert fit_ou(1.05**np.arange(50), 1.) is None
```
```sol
import numpy as np

def fit_ou(s, dt):
    s = np.asarray(s, float); x, y = s[:-1], s[1:]
    phi = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean())**2).sum()
    if not 0 < phi < 1:
        return None
    c = y.mean() - phi * x.mean()
    e = y - c - phi * x
    kappa = -np.log(phi) / dt
    sigma = np.sqrt(e.var() * 2 * kappa / (1 - phi**2))
    return float(kappa), float(c / (1 - phi)), float(sigma)
```
! $\phi=e^{-\kappa\Delta t}$ and $\Var(e)=\sigma^2\frac{1-\phi^2}{2\kappa}$.
?open sa8 due diligence on a pair
An intern shows a pair found among 4,950 combinations of 100 shares: Engle-Granger $t=-4.6$, half-life 9 days, backtest Sharpe ratio 2.4 over the same two years. Comment, and define the next steps.
* Expects about 250 false positives at 5% among 4,950 tests, and some extreme ones
* Notes that selection and test use the same data
* Mentions the downward bias of the half-life
* Asks for an economic link between the companies
* Proposes out-of-sample examination with costs, borrowing and a stop rule fixed in advance
> With 4,950 tests, about 250 pairs pass at 5% by chance, and $t=-4.6$ corresponds roughly to one in a thousand, so about five pairs as good as this are expected even if nothing is there. The Sharpe ratio is computed on the data that chose the pair and says nothing. The half-life of 9 days is biased downwards. Next: do the two companies share cash flows, such as a holding and its subsidiary? If there is no reason, stop. If there is, test on the years before and on the most recent year, with costs of both legs, borrowing fees and one-day delay, and with entry, exit and stop fixed now. And examine portfolios of the 50 best pairs, not one: selection among many small edges is more reliable than one champion.
?card
What distinguishes correlation from cointegration?
> Correlation describes how changes move together. Cointegration says that a combination of levels is stationary.
?card
Half-life and stationary standard deviation of an OU process.
> $\ln2/\kappa$ and $\sigma/\sqrt{2\kappa}$.
?card
Why does a random walk look mean-reverting in a sample?
> $\hat\phi$ is biased downwards by about $(1+3\phi)/n$.
?recall The optimal spread position
From memory: derive the optimal position in an OU spread for a risk-averse trader and discuss when it is dangerous.
* Writes the mean-variance objective per unit of time
* Obtains $N^*=\kappa(\theta-s)/(\gamma\sigma^2)$
* Computes or interprets the expected profit rate $\kappa/(2\gamma)$
* Explains that it adds to losing positions and depends on the model being right
> Maximise $N\kappa(\theta-s)-\frac\gamma2N^2\sigma^2$. The first-order condition gives $N^*=\kappa(\theta-s)/(\gamma\sigma^2)$. Averaging over the stationary distribution, the profit rate is $\kappa/(2\gamma)$: only the speed matters before costs. The rule buys more as the spread widens. If the widening is caused by a broken relationship, the position is largest when the loss is.
