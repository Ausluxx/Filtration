---
title: Martingales, stopping and hedging
mins: 95
sum: Fair games made precise. Why no stopping rule beats one, why discounted prices must be one, and how a payoff becomes a trading strategy.
pre: random-walks, random-variables
out: Test whether a process is a martingale and find a compensator; Apply optional stopping and say when it fails; Construct a hedge from a martingale in a tree
read: haugh-ct ~ The notes on martingale pricing in discrete and continuous time. | shreve ~ Volume II, chapter 5, for the representation theorem.
---
## Problem | Double until you win

Bet 1 on a fair coin. If you lose, bet 2, then 4, then 8. As soon as you win once you are 1 ahead, whatever happened before. You will win eventually, with probability one. So a fair game yields a certain profit of 1?

Try it with a capital of 1,023, which allows ten bets. You win 1 with probability 1,023/1,024 and lose 1,023 with probability 1/1,024. The average is exactly zero. The strategy did not create value. It exchanged a small probability of disaster for a small steady gain, which describes a good many hedge funds.

A **martingale** is the mathematical form of a fair game, and the theorem that kills the doubling strategy is the same theorem that prices derivatives.

## Mathematics | Fair games

:::def Martingale
An adapted process $M$ with $\E|M_n|<\infty$ is a martingale if
$$\E[M_{n+1}\mid\F_n]=M_n.$$
With $\ge$ it is a submartingale (it tends to rise) and with $\le$ a supermartingale.
:::

By the [[lesson-probability|tower property]], $\E[M_n]=M_0$ for every fixed $n$. Examples:

- a symmetric random walk $S_n$, and also $S_n^2-n$,
- $e^{\theta S_n}/(\E e^{\theta X})^n$ for independent steps $X$,
- any sequence of forecasts $\E[X\mid\F_n]$ of a fixed quantity.

:::thm Trading a martingale
If $H_n$ is decided with the information at $n-1$ (it is **predictable**) and bounded, then the trading profit
$$G_n=\sum_{k=1}^nH_k(M_k-M_{k-1})$$
is again a martingale. In particular $\E[G_n]=0$.
:::

The proof is one line: $\E[H_{n+1}(M_{n+1}-M_n)\mid\F_n]=H_{n+1}\,\E[M_{n+1}-M_n\mid\F_n]=0$. No betting system turns a fair game into a favourable one.

:::def Stopping time
A random time $\tau$ is a stopping time if you can tell at time $n$ whether $\tau\le n$. "The first time the price reaches 120" is one. "The day of the year's maximum" is not.
:::

## Derivation | Stopping, compensating, hedging

:::derive Optional stopping
-- Stop the process
$M_{n\wedge\tau}$ equals $M$ until $\tau$ and is constant afterwards. It is the trading strategy "hold one unit until $\tau$", so $H_k=\mathbf 1_{\{\tau\ge k\}}$, which is known at $k-1$.
-- Apply the trading theorem
$M_{n\wedge\tau}$ is a martingale, and $\E[M_{n\wedge\tau}]=M_0$ for every $n$.
-- Let $n\to\infty$
If $\tau$ is bounded, or if $M_{n\wedge\tau}$ stays within fixed bounds, then
$$\E[M_\tau]=M_0.$$
-- See what goes wrong with doubling
There $\tau$ is finite with probability one but the losses before it are unbounded. The limit and the expectation cannot be exchanged. Every "sure profit" from stopping hides unlimited credit.
:::

:::derive The gambler's ruin in two lines
-- Fair game
$S_\tau$ is $N$ or 0, so $k=\E[S_\tau]=N\,\P(\text{win})$ and $\P(\text{win})=k/N$.
-- Duration
$S_n^2-n$ is a martingale: $k^2=\E[S_\tau^2]-\E[\tau]=N^2\frac kN-\E[\tau]$, so $\E[\tau]=k(N-k)$. Two pages of difference equations have become two lines.
:::

:::derive A payoff as a trading strategy
-- Take a binomial tree with risk-neutral probability $q$
The discounted price $\tilde S_n=e^{-rn}S_n$ is a martingale under $\Q$. For a payoff $X$ at $N$, define $\tilde V_n=\E^\Q[e^{-rN}X\mid\F_n]$. It is a martingale by the tower property.
-- Compare the two at one node
Each has only two possible moves and mean zero, so one is a multiple of the other:
$$\tilde V_{n+1}-\tilde V_n=\Delta_n\,(\tilde S_{n+1}-\tilde S_n),\qquad\Delta_n=\frac{V_u-V_d}{S_u-S_d}.$$
-- Add up over time
$$e^{-rN}X=\tilde V_0+\sum_n\Delta_n(\tilde S_{n+1}-\tilde S_n).$$
Every payoff is a constant plus a trading profit. The constant $\tilde V_0=\E^\Q[e^{-rN}X]$ is what the strategy costs, and therefore the price. This is **martingale representation**. In continuous time $\Delta_n$ becomes the option's delta.
:::

## Worked example | Finding the compensator

$S_n$ is a symmetric walk. Is $S_n^2$ a martingale? Given $S_n=s$,
$$\E[S_{n+1}^2\mid S_n=s]=\tfrac12(s+1)^2+\tfrac12(s-1)^2=s^2+1.$$
It rises by one each step, so it is a submartingale, and $S_n^2-n$ is a martingale. The subtracted part is called the **compensator**. Here it is $n$, and for Brownian motion $W_t^2-t$ is the same statement.

**A claim in a two-step tree.** $S_0=100$, $u=1.1$, $d=0.9$, $r=0$, so $q=\tfrac12$. The payoff is the maximum price reached minus 100. The four paths end with maxima 121, 110, 100, 100, so the payoffs are 21, 10, 0, 0. The price is $\tfrac14(21+10)=7.75$. After an up move the claim is worth 15.5 and after a down move 0, so hold $(15.5-0)/(110-90)=0.775$ shares.

## Experiment | Any rule you like

:::fig martingale-stop

Choose a take-profit and a stop-loss. The distribution of outcomes changes shape completely. The average does not move.

## Python | Strategies on a fair game

```python Four rules, one average
import numpy as np
rng = np.random.default_rng(3)
paths, n = 100_000, 250
X = np.where(rng.random((paths, n)) < .5, 1, -1)
S = np.hstack([np.zeros((paths, 1), int), X.cumsum(1)])
def profit(H): return (H*X).sum(1)                                     # H[:, k] must be known before X[:, k]
prev = S[:, :-1]
rules = {"always long": np.ones_like(X), "buy dips": (prev < 0).astype(int)*3,
         "trend": np.sign(prev), "stop at +5": np.cumprod(prev < 5, axis=1)}
for name, H in rules.items():
    g = profit(H); print(f"{name:12s} mean {g.mean():7.3f} +- {2*g.std()/paths**.5:.3f}   P(profit) {(g > 0).mean():.3f}   worst {g.min()}")
```

"Stop at +5" is profitable three times out of four. Its average is zero all the same: the winners make 5 and the losers lose much more. A high success rate says nothing about an edge.

```python Hedging a path-dependent claim in a tree
from itertools import product
u, d, r, N, S0 = 1.1, .9, 0.0, 6, 100.
q = (np.exp(r) - d)/(u - d)
payoff = lambda path: max(path) - 100
def price(path):
    """Value given the prices so far, by backward induction on the tree of paths."""
    if len(path) == N + 1: return payoff(path)
    s = path[-1]; return np.exp(-r)*(q*price(path + (s*u,)) + (1-q)*price(path + (s*d,)))
V0 = price((S0,)); worst = 0
for moves in product((u, d), repeat=N):
    path, wealth = (S0,), V0
    for m in moves:
        s = path[-1]; delta = (price(path + (s*u,)) - price(path + (s*d,)))/(s*(u-d))
        wealth = (wealth - delta*s)*np.exp(r) + delta*s*m; path += (s*m,)
    worst = max(worst, abs(wealth - payoff(path)))
print("price", round(V0, 4), "  largest hedging error over all 64 paths", worst)
```

## Validation | Is it a martingale? Test the conditional mean

```python A test with power
def drift_by_state(M, k):
    """Average next change, grouped by the current value: should be zero in every group."""
    cur, nxt = M[:, k], M[:, k+1] - M[:, k]; edges = np.quantile(cur, [0, .25, .5, .75, 1])
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        g = nxt[(cur >= a) & (cur <= b)]; out.append(round(g.mean()/(g.std()/len(g)**.5), 1))
    return out
t = np.arange(n+1)
print("t-statistics by quartile, S        :", drift_by_state(S.astype(float), 100))
print("                          S^2 - n  :", drift_by_state(S**2 - t, 100))
print("                          S^2      :", drift_by_state((S**2).astype(float), 100))
print("                          S^3      :", drift_by_state((S**3).astype(float), 100), " mean change zero, yet not a martingale")
```

$S_n^3$ has a constant *unconditional* mean of zero. It is not a martingale: its drift is positive when $S$ is positive and negative when it is negative. A test of the overall average would have missed it.

## Interpretation | Why pricing is about martingales

- **No arbitrage means** that some probability $\Q$ turns every discounted traded price into a martingale. This is the first fundamental theorem of asset pricing.
- **Completeness means** that this $\Q$ is unique, and every payoff can be hedged. This is the second.
- **Forecast revisions** of an efficient forecaster are martingale differences. Predictable revisions reveal an inefficient one.

## Limits | Fine print

- **Real prices are not martingales.** They carry a risk premium. Only discounted prices under $\Q$ are.
- **Local martingales.** In continuous time a process may look like a martingale over short periods and still lose value on average. Some volatility models contain this trap.
- **Integrability.** Theorems fail quietly for payoffs with infinite mean.

## Assessment

:::quiz martingales

=== questions
?mc mg1 1 optional stopping
A strategy on a fair game wins 95% of the time. What can you conclude about its average profit, if losses are limited by a finite capital?
* It is zero, because the rare losses are large enough to cancel the wins
- It is positive, because it nearly always wins
- It is negative, because of the capital limit
- Nothing, without knowing the number of bets
> Optional stopping applies because the capital is bounded, so $\E[G]=0$ whatever the win rate.
?mc mg2 1 stopping times
Which of these is *not* a stopping time?
* The last day on which the price is above its average for the year
- The first day on which the price falls 10% below its previous peak
- The third day after the price first reaches 120
- A fixed date
> To know that a day is the last one above the average you must see the rest of the year.
?mc mg3 1 martingale property
$\E[M_n]$ is the same for all $n$. Is $M$ a martingale?
* Not necessarily, because the conditional mean may still depend on the current state
- Yes, this is the definition
- Yes, if $M$ is Markov
- Only if $M$ has independent increments
> $S_n^3$ for a symmetric walk has mean zero for all $n$, but $\E[S_{n+1}^3\mid S_n]=S_n^3+3S_n$.
?num mg4 hedging in a tree | 0.5*18 | 0.01
$S_0=100$, $u=1.2$, $d=0.8$, $r=0$. A claim pays 18 after an up move and 0 after a down move. What is its price?
> $q=(1-0.8)/0.4=0.5$, so the price is 9.
?num mg5 hedging in a tree | 18/40 | 0.001
In the previous question, how many shares does the replicating portfolio hold?
> $(18-0)/(120-80)=0.45$.
?expr mg6 compensators | s,p | s^2 + 2*s*(2*p-1) + 1
A walk moves +1 with probability $p$ and −1 otherwise. Give $\E[S_{n+1}^2\mid S_n=s]$.
> $p(s+1)^2+(1-p)(s-1)^2=s^2+2s(2p-1)+1$.
?code mg7 3 exponential martingales | Build a martingale from any random walk
Write `exp_martingale(X, theta, mgf)`. `X` has shape (paths, steps) and holds independent steps, and `mgf(theta)` is $\E[e^{\theta X}]$. Return an array of shape (paths, steps+1) with $M_n=e^{\theta S_n}/\text{mgf}(\theta)^n$ and $M_0=1$.
```starter
import numpy as np

def exp_martingale(X, theta, mgf):
    # your code here
    ...
```
```tests
import numpy as np
rng = np.random.default_rng(0); X = np.where(rng.random((60000, 20)) < .4, 1, -1); g = lambda a: .4*np.exp(a)+.6*np.exp(-a)
def test_shape():
    "Shape and starting value"
    M = exp_martingale(X, .3, g); assert M.shape == (60000, 21), f"shape {M.shape}"; assert np.allclose(M[:, 0], 1)
def test_mean():
    "The mean stays at one"
    M = exp_martingale(X, .3, g); z = (M.mean(0)[1:]-1)/(M.std(0)[1:]/60000**.5); assert np.abs(z).max() < 4.5, "the mean drifts away from 1"
def test_conditional():
    "The ratio of consecutive values has mean one"
    M = exp_martingale(X, -.5, g); q = M[:, 6]/M[:, 5]; assert abs(q.mean()-1) < 4*q.std()/60000**.5
def test_exact():
    "First step computed by hand"
    M = exp_martingale(np.array([[1.]]), 1., lambda a: 2.); assert abs(M[0,1]-np.e/2) < 1e-12
```
```sol
import numpy as np

def exp_martingale(X, theta, mgf):
    S = np.hstack([np.zeros((len(X), 1)), np.cumsum(X, axis=1)])
    n = np.arange(S.shape[1])
    return np.exp(theta * S - n * np.log(mgf(theta)))
```
! Work in logs: $\ln M_n=\theta S_n-n\ln\E e^{\theta X}$.
?open mg8 strategy evaluation
A fund shows seven years of small steady monthly gains with a 92% success rate and one loss of 6%. Using the ideas of this lesson, explain why the record may contain no evidence of skill, and what you would request.
* Relates the record to a doubling or option-selling strategy with rare large losses
* States that success rate and average profit are separate questions
* Notes that seven years may not contain the rare event
* Requests positions, leverage, and scenario losses
* Proposes a test, such as comparing with a passive option-selling strategy
> Strategies that sell insurance or add to losing positions produce exactly this picture from a fair, or even unfavourable, game: many small gains and a rare large loss that has perhaps not happened yet. The theorem says that on a fair game no rule changes the mean, only the shape. Ask for daily positions, the use of options and leverage, the policy after losses, and the loss under a 1987-type day. Regress returns on the market, on volatility changes and on the return of a passive put-writing index. If nothing remains, the skill is the premium for bearing crash risk, which can be bought cheaply.
?card
Define a martingale and state what trading one can achieve.
> $\E[M_{n+1}\mid\F_n]=M_n$. Any bounded strategy chosen in advance has expected profit zero.
?card
Name two martingales built from a symmetric random walk $S_n$.
> $S_n$ and $S_n^2-n$. Also $e^{\theta S_n}/(\cosh\theta)^n$.
?card
When does optional stopping fail?
> When the stopping time is unbounded and the process is not controlled before it, as with doubling and unlimited credit.
?recall From martingale to hedge
From memory: in a binomial tree, show that a payoff equals its price plus the gains of a trading strategy, and find the strategy.
* Defines discounted value as a conditional expectation under $\Q$ and says why it is a martingale
* Compares its two possible moves with those of the discounted stock
* Finds $\Delta=(V_u-V_d)/(S_u-S_d)$
* Sums over time and identifies the constant with the price
> $\tilde V_n=\E^\Q[\tilde X\mid\F_n]$ is a martingale by the tower property. At a node both $\tilde V$ and $\tilde S$ have two outcomes and mean zero change, so their changes are proportional with factor $\Delta_n=(V_u-V_d)/(S_u-S_d)$. Summing gives $\tilde X=\tilde V_0+\sum\Delta_n(\tilde S_{n+1}-\tilde S_n)$. The strategy needs $\tilde V_0$ to start, so that is the only price without arbitrage.
