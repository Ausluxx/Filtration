---
title: Backtesting, costs and self-deception
mins: 100
sum: How to simulate a strategy on the past without cheating, what trading costs do to it, and how to discount a result for everything you tried.
pre: testing-repro, stress-performance, inference
out: Write a vectorised backtest with correct timing and costs; Estimate capacity and break-even costs; Measure overfitting with a holdout and with the number of trials
read: backtesting ~ After you have written your own: a compact framework. | harvey ~ On the threshold for new discoveries.
---
## Problem | A strategy that only works before you trade it

You test a moving-average rule on the S&P 500. With 50 and 200 days it does well. With 47 and 183 even better. You try 400 combinations and choose the best: a Sharpe ratio of 1.1 over ten years, against 0.6 for holding the index. You put money in. The next ten years bring 0.5.

What happened was not bad luck. You measured how well 400 rules fitted one particular decade, and reported the best fit. A backtest is not an experiment that proves a strategy. It is a very flexible tool for producing beautiful charts. This lesson is about using it in a way that can prove you *wrong*.

## Mathematics | Accounting for a strategy

Let $w_t$ be the vector of weights held during day $t$, chosen with information up to $t-1$, and $r_t$ the simple returns.

:::def Net return
$$r^{net}_t=w_t^\top r_t+(1-\mathbf 1^\top w_t)\,r^f_t-c\sum_i|w_{i,t}-w^+_{i,t-1}|,$$
where $w^+_{t-1}$ are yesterday's weights after they have drifted with prices, and $c$ is the cost per unit traded.
:::

**Costs** have three parts: commission, half the bid-ask spread, and **market impact**. For impact a common empirical rule is the square-root law:
$$\text{impact}\approx Y\,\sigma_{day}\sqrt{\frac{Q}{V}},$$
with order size $Q$, daily volume $V$ and a constant $Y$ near 1. Costs therefore grow faster than size, and every strategy has a **capacity**.

:::thm The best of $N$ worthless strategies
If $N$ independent strategies have true Sharpe ratio zero and standard error $s$, the expected maximum is about $s\big[(1-\gamma)\Phi^{-1}(1-\tfrac1N)+\gamma\Phi^{-1}(1-\tfrac1{Ne})\big]$ with $\gamma\approx0.577$. For $N=400$ it is about $3.0\,s$.
:::

After ten years $s\approx1/\sqrt{10}=0.32$ (annual). The best of 400 worthless rules shows a Sharpe ratio near **0.95**.

## Derivation | Break-even cost and optimal size

:::derive How much cost can a strategy bear?
-- Write net return as gross minus turnover times cost
Gross return $g$ a year, one-way turnover $\tau$ a year (sum of absolute weight changes): $g-c\,\tau$.
-- Solve for zero
$c^*=g/\tau$. A strategy that earns 6% with a turnover of 50 times a year breaks even at 12 basis points per trade.
-- Compare with reality
One-way costs for large US shares are perhaps 2 to 5 basis points for small orders, for small shares 20 to 100. The strategy lives or dies by where it trades.
:::

:::derive The size that maximises profit
-- Express profit in money as a function of size $A$
Gross alpha per trade $a$, impact $k\sqrt A$: profit per trade $P(A)=A\,(a-k\sqrt A)$.
-- Maximise
$P'=a-\tfrac32k\sqrt A=0$, so $\sqrt{A^*}=\dfrac{2a}{3k}$.
-- Read the split
At the best size, impact is $k\sqrt{A^*}=\tfrac23a$. Two thirds of the edge goes to the market and one third to you. Capacity is where $A$ stops paying, and it is quadratic in the edge: half the alpha supports a quarter of the money.
:::

:::derive How much should in-sample performance be discounted?
-- Treat the true Sharpe ratio as random across ideas
True values $\theta\sim\N(0,\omega^2)$, observed $\hat\theta=\theta+e$, $e\sim\N(0,s^2)$.
-- Apply the shrinkage formula
$$\E[\theta\mid\hat\theta]=\frac{\omega^2}{\omega^2+s^2}\,\hat\theta.$$
-- Insert plausible numbers
$\omega=0.2$ (most ideas are weak), $s=0.32$: the factor is 0.28. An observed 1.1 becomes 0.31. That haircut is before costs, and it does not depend on *why* you believe in the idea, only on how good ideas usually are.
:::

## Worked example | Three days in a ledger

A long-short rule holds $w=+1$ on day 1, $+1$ on day 2 and $-1$ on day 3 in one asset with returns 1.0%, −0.5%, −2.0%. The cost is 5 basis points per unit traded. The start is from cash and the interest rate is zero.

| Day | Weight | Return | Gross | Traded | Cost | Net |
|---|---|---|---|---|---|---|
| 1 | +1 | +1.0% | +1.00% | 1 | 0.05% | +0.95% |
| 2 | +1 | −0.5% | −0.50% | 0 | 0 | −0.50% |
| 3 | −1 | −2.0% | +2.00% | 2 | 0.10% | +1.90% |

Reversing a position trades **two** units. Total gross 2.5%, net 2.35%. The weight on day 3 was chosen at the close of day 2, before the −2% was known. Had it been chosen after, the profit would be fiction.

## Experiment | Find the best rule in pure noise

:::fig overfit

There is nothing to find. Raise the number of rules and see how good the winner looks in the first half and what it does in the second.

## Python | A small honest engine

```python The engine, and a leak test for it
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
d = fl.load("spx_vix"); px = d.spx; r = px.pct_change().fillna(0); rf = .02/252
def backtest(signal, r, cost=.0005):
    """signal[t] is known at the close of day t and held during day t+1."""
    w = signal.shift(1).fillna(0); trade = w.diff().abs().fillna(w.abs())
    return w*(r - rf) - cost*trade, trade.sum()/len(r)*252
sr = lambda x: x.mean()/x.std()*252**.5
rule = lambda p, a, b: (p.rolling(a).mean() > p.rolling(b).mean()).astype(float)
s = rule(px, 50, 200); net, turn = backtest(s, r)
print(f"50/200 rule: Sharpe {sr(net[250:]):.2f}, turnover {turn:.1f} a year;  index {sr((r-rf)[250:]):.2f}")
cheat = (s*(r - rf)); peek = (r > 0).astype(float); print(f"same-day signal sign(r), no shift: Sharpe {sr(peek*(r-rf)):.1f};  with the shift {sr(backtest(peek, r, 0)[0]):.2f}")
```

```python Search on one half, live in the other
half = len(px)//2; res = []
for a in range(5, 105, 5):
    for b in range(a+10, 260, 12):
        x = backtest(rule(px, a, b), r)[0]; res.append((a, b, sr(x[260:half]), sr(x[half:])))
R = pd.DataFrame(res, columns=["fast", "slow", "in sample", "out of sample"]); top = R.nlargest(10, "in sample")
print(len(R), "rules tried"); print(top.head(3).round(2).to_string(index=False))
print(f"best rule: {top.iloc[0, 2]:.2f} in sample, {top.iloc[0, 3]:.2f} afterwards;  top ten: {top['in sample'].mean():.2f} then {top['out of sample'].mean():.2f};  all rules afterwards {R['out of sample'].mean():.2f};  index afterwards {sr((r-rf)[half:]):.2f}")
print("rank correlation between the two halves:", R["in sample"].corr(R["out of sample"], method="spearman").round(2))
plt.plot(R["in sample"], R["out of sample"], ".", alpha=.5); plt.xlabel("Sharpe ratio in the first half"); plt.title("Sharpe ratio of the same rule in the second half");
```

## Validation | Test the engine and the discovery

```python Random data, known edge, and a permutation test
rng = np.random.default_rng(0); idx = r.index
def fake(edge=0.0):
    z = rng.standard_normal(len(r))*.01; s = pd.Series(rng.integers(0, 2, len(r)), idx).astype(float); y = np.r_[0, s.values[:-1]*edge] + z; return s, pd.Series(y + rf, idx)
print("no edge      :", np.mean([sr(backtest(*fake(), cost=0)[0]) for _ in range(40)]).round(2))
print("edge 5bp/day :", np.mean([sr(backtest(*fake(.0005), cost=0)[0]) for _ in range(40)]).round(2), "  theory", round(.0005/2/np.sqrt(.01**2/2 + .0005**2/4)*252**.5, 2))
grid = [(a, b) for a in (5, 20, 50, 80) for b in (100, 150, 200, 250)]; best = max(sr(backtest(rule(px, a, b), r)[0][260:]) for a, b in grid); wins = 0
for k in range(100):                                                         # destroy timing, keep the distribution of returns
    q = pd.Series(np.r_[0, rng.permutation(r.values[1:])], idx); p = (1+q).cumprod(); wins += max(sr(backtest(rule(p, a, b), q)[0][260:]) for a, b in grid) >= best
print(f"best of {len(grid)} rules: Sharpe {best:.2f}; share of shuffled histories whose best rule does as well: {wins/100:.0%}")
```

The permutation test repeats the **whole search** on data in which timing cannot matter. If shuffled histories often produce an equally good "best rule", your discovery is what searching produces.

## Interpretation | A protocol

1. Write the hypothesis and the pass criterion before the first run.
2. Keep the last part of the data sealed. Open it once.
3. Log every variant. Report the number.
4. Charge realistic costs from the first run.
5. Compare with a simple alternative: the index, or the same exposure without timing.
6. Shrink what is left by at least half before you decide on size.

## Limits | What no backtest can show

- **You were not there.** Your orders would have moved prices.
- **Survivors.** Data on today's companies contain the future.
- **You already know the decade.** Every researcher has seen 2008 and 2020. A truly untouched sample does not exist, except tomorrow.

## Assessment

:::quiz backtesting

=== questions
?mc bt1 1 timing
A signal uses the closing price of day $t$. The first return it may earn is
* the return from the close of $t$ to the close of $t+1$, if you can trade at the close
- the return from the close of $t-1$ to the close of $t$
- the return from the open to the close of day $t$
- any return on day $t$, because the close belongs to day $t$
> Even this assumes that you compute and trade in the same instant. Trading at the next open is safer.
?mc bt2 1 overfitting
You try 200 variants and choose the best. The best way to learn about its future is
* to test it once on data that played no part in the choice
- to report its t-statistic
- to test it on the same data with more decimals
- to add ten further variants
> The holdout is valuable only because it is used once.
?mc bt3 1 capacity
A strategy's alpha per trade halves. With square-root impact its best size
* falls to a quarter
- halves
- falls to 70%
- does not change
> $\sqrt{A^*}\propto a$, so $A^*\propto a^2$.
?num bt4 costs | 0.09-0.0008*60 | 0.0005
A strategy earns 9% a year before costs with a one-way turnover of 60 a year. Each unit traded costs 8 basis points. What is the net return, as a decimal?
> $0.09-60\times0.0008=0.042$. More than half has gone.
?num bt5 selection | 0.5*(0.3**2/(0.3**2+0.4**2))*2 | 0.005
Prior beliefs: true Sharpe ratios are distributed with mean 0 and standard deviation 0.3. A backtest shows 1.0 with a standard error of 0.4. What is the expected true Sharpe ratio?
> $\frac{0.09}{0.09+0.16}\times1.0=0.36$.
?expr bt6 break-even | g,t | g/t
Gross return $g$ and one-way turnover $t$ per year. What cost per unit traded brings the net return to zero?
> $g-ct=0$.
?code bt7 4 backtest engine | Debug: a backtest with three errors
This engine is given a matrix of weights decided at each close and a matrix of returns. It contains three errors: timing, turnover and compounding. Correct them. It should return the final wealth from a start of 1, with the cost charged on the day on which the trade is made.
```starter
import numpy as np

def run(weights, returns, cost):
    """weights[t]: decided at the close of day t, held during day t+1. returns[t]: return of day t."""
    W, R = np.asarray(weights, float), np.asarray(returns, float)
    gross = (W * R).sum(1)
    turnover = np.abs(np.diff(W.sum(1), prepend=0))
    net = gross - cost * turnover
    return 1 + net.sum()
```
```tests
import numpy as np
def test_timing():
    "A weight earns the next day's return"
    assert abs(run([[1.], [0.]], [[.5], [.1]], 0) - 1.1) < 1e-12, f"got {run([[1.],[0.]], [[.5],[.1]], 0)}"
def test_turnover():
    "Switching between two assets is two units of trading"
    got = run([[1., 0], [0, 1.], [0, 1.]], np.zeros((3, 2)), .01); assert abs(got - .99*.98) < 1e-12, f"got {got:.6f}, expected {.99*.98:.6f}"
def test_compounding():
    "Returns compound"
    assert abs(run([[1.]]*3, [[0], [.1], [.1]], 0) - 1.21) < 1e-12
def test_all():
    "Everything together"
    W = [[.5, .5], [1, 0], [0, 0]]; R = [[.3, .3], [.02, -.01], [.05, .5]]; exp = (1-.001)*(1+.005-.001)*(1+.05-.001); assert abs(run(W, R, .001) - exp) < 1e-12, f"got {run(W, R, .001):.6f}, expected {exp:.6f}"
```
```sol
import numpy as np

def run(weights, returns, cost):
    W, R = np.asarray(weights, float), np.asarray(returns, float)
    held = np.vstack([np.zeros(W.shape[1]), W[:-1]])               # yesterday's decision earns today's return
    gross = (held * R).sum(1)
    turnover = np.abs(W - held).sum(1)                             # per asset, traded at today's close
    return float(np.prod(1 + gross - cost * turnover))
```
! What is held during day $t$? Then sum absolute changes per asset, and multiply growth factors.
?open bt8 research audit
You receive a pitch: "Our momentum strategy returned 18% a year with a Sharpe ratio of 1.6 from 2010 to 2020 on the 500 current members of the S&P 500, rebalanced daily, costs not included." List the problems in order of importance and estimate the size of two of them.
* Survivorship from using current members
* Missing costs with daily rebalancing, with a numerical estimate
* A single favourable decade and an unknown number of variants
* No comparison with market and momentum factor exposure
* Requests: point-in-time membership, holdout, trial count, net results by year
> (1) Current members in 2020 are the winners of the decade. Buying 2010's version of this list equal-weighted beat the index by several percent a year without any strategy, so perhaps 3 to 5 points of the 18% are pure hindsight, and more for momentum, which loads on future winners. (2) Daily rebalancing of momentum can turn over the portfolio 30 to 60 times a year. At 5 basis points this costs 1.5 to 3 points, and more with size. (3) The decade had a strong market and strong growth stocks: how much is beta? Regress on market and momentum factors. (4) One decade gives a standard error of about 0.3 for the Sharpe ratio, before correcting for the number of variants tried. I would ask for the full test with historical membership, net of costs, by year, with the log of all variants, and one run on 2021 to 2026.
?card
Which three parts make up trading costs, and how does impact scale?
> Commission, half-spread and market impact. Impact grows roughly like $\sigma\sqrt{Q/V}$.
?card
Expected Sharpe ratio of the best of $N$ worthless strategies.
> About $s$ times 1.9 for $N=20$, 2.5 for 100 and 3.0 for 400, where $s\approx1/\sqrt{\text{years}}$.
?card
What does a permutation test of a *search* do?
> It repeats the entire selection on shuffled data and compares the best results. It accounts for the number of trials automatically.
?recall The capacity of a strategy
From memory: derive the profit-maximising size with square-root impact and say how the edge is divided.
* Writes profit as size times (alpha minus impact)
* Differentiates and solves $\sqrt{A^*}=2a/(3k)$
* Finds that impact consumes two thirds of the alpha
* States that capacity is quadratic in alpha
> $P(A)=aA-kA^{3/2}$, $P'=a-\frac32k\sqrt A=0$, so $\sqrt{A^*}=\frac{2a}{3k}$. Impact per unit is then $k\sqrt{A^*}=\frac23a$, and one third remains. Since $A^*=\frac{4a^2}{9k^2}$, half the alpha supports a quarter of the capital.
