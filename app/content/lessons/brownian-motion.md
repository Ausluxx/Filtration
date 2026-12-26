## Problem | Risk has to be described through time

An option desk does not hold a distribution at one date. It holds a position all day, re-hedges it, and loses money if the path is rough, even when the final price is unremarkable. A barrier option dies if the price *touches* a level at any moment. To price or hedge either one, we need a model of the whole path.

Louis Bachelier faced this in his 1900 thesis on the Paris bourse and proposed the first mathematical theory of what we now call Brownian motion, five years before Einstein's paper on the same process in physics. We will follow the route that makes it feel inevitable: start with a coin-tossing walk, make the steps smaller and more frequent, and ask what scaling keeps the result neither frozen nor infinite.

## Mathematics | Processes, information and independence

A **stochastic process** is a family of random variables $X_t$ indexed by time. Fix $t$ and you have a random variable. Fix $\omega$ and you have a path. A process is **adapted** to a filtration $\F_t$ if $X_t$ is known at time $t$, which rules out peeking into the future.

:::def Standard Brownian motion
$W_t$, $t\ge0$, is a standard Brownian motion if

1. $W_0=0$,
2. increments over non-overlapping intervals are independent,
3. $W_t-W_s\sim\N(0,\,t-s)$ for $s<t$,
4. paths $t\mapsto W_t$ are continuous.
:::

The variance of an increment is proportional to **time**, so its standard deviation is proportional to the **square root of time**. That single fact drives volatility scaling, option pricing and value at risk.

Two terms will be used constantly. $W$ is **Markov**: given $W_s$, the past before $s$ tells you nothing more about the future. And $W$ is a **martingale**: $\E[W_t\mid\F_s]=W_s$. These are different properties. Markov says which information matters, while martingale says there is no drift.

## Derivation | Why the step must be $\sqrt{\Delta t}$

:::derive From coin tosses to Brownian motion
-- Build a walk
Split $[0,t]$ into $n$ intervals of length $\Delta t=t/n$. In each one, toss a fair coin and move $\pm h$. With $\xi_i=\pm1$,
$$X_t^{(n)}=h\sum_{i=1}^n\xi_i,\qquad \E[X_t^{(n)}]=0,\qquad \Var(X_t^{(n)})=nh^2=\frac{t}{\Delta t}\,h^2.$$
-- Ask for a sensible limit
Let $h=(\Delta t)^a$. Then the variance is $t\,(\Delta t)^{2a-1}$. As $\Delta t\to0$:
$$\begin{aligned}a>\tfrac12:&\quad\text{variance}\to0\\ a<\tfrac12:&\quad\text{variance}\to\infty\\ a=\tfrac12:&\quad\text{variance}=t\end{aligned}$$
Only $h=\sqrt{\Delta t}$ survives. A smooth path would need $a=1$, and it would have no randomness left.
-- Identify the distribution
With $h=\sqrt{\Delta t}$ we have $X_t^{(n)}=\sqrt t\,\frac{1}{\sqrt n}\sum\xi_i$. By the central limit theorem this converges to $\N(0,t)$.
-- Check the increments
Tosses in disjoint intervals are independent, so the increments are too, and by the same argument $X_t-X_s\to\N(0,t-s)$. These are properties 1 to 3. (Convergence of the whole path, giving property 4, is Donsker's theorem.)
:::

:::derive The covariance is $\min(s,t)$
-- Split at the earlier time
For $s<t$ write $W_t=W_s+(W_t-W_s)$.
-- Use independence of the increment
$$\Cov(W_s,W_t)=\E[W_s^2]+\underbrace{\E[W_s(W_t-W_s)]}_{=\,0}=s=\min(s,t).$$
Two points on the path share the history up to the earlier time and nothing else.
:::

The next property has no counterpart in ordinary calculus, and Itô's lemma is a direct consequence of it.

:::derive Quadratic variation: $\sum(\Delta W)^2\to t$
-- Add up squared increments
Let $Q_n=\sum_{i=1}^n(\Delta W_i)^2$ with $\Delta W_i\sim\N(0,\Delta t)$ independent.
-- Mean
$$\E[Q_n]=n\,\Delta t=t.$$
-- Variance
For $Z\sim\N(0,1)$, $\Var(Z^2)=\E[Z^4]-1=2$, so
$$\Var(Q_n)=n\cdot2(\Delta t)^2=\frac{2t^2}{n}\ \longrightarrow\ 0.$$
-- Conclude
The sum of squares converges to the constant $t$. It is random for every finite $n$ and deterministic in the limit. In shorthand, $(\dd W)^2=\dd t$. For a smooth function the same sum behaves like $n(\Delta t)^2\to0$, so quadratic variation measures roughness.
:::

A corollary: since $\sum(\Delta W)^2$ stays finite while the largest $\lvert\Delta W\rvert$ shrinks, $\sum\lvert\Delta W\rvert$ must diverge. Brownian paths have infinite length and are nowhere differentiable. "The slope of the price path at 11:03" does not exist in this model.

## Worked example | From daily to annual, and the chance of a bad fortnight

A stock has daily volatility 1.2% and we ignore drift.

**Annualise.** Variance adds over 252 trading days, so $\sigma_{\text{year}}=1.2\%\times\sqrt{252}=19.0\%$. Multiplying by 252 would give 302%, a mistake that still turns up in real spreadsheets.

**Ten-day loss of 5% or more.** The ten-day standard deviation is $1.2\%\times\sqrt{10}=3.79\%$. Then $\P(X_{10}\le-5\%)=\Phi(-5/3.79)=\Phi(-1.318)=9.4\%$.

**Touching −5% at any time in the ten days.** The **reflection principle** says that once the path hits a level, it is equally likely to finish above or below it. So the chance of touching is twice the chance of finishing beyond: 18.8%. A stop-loss is triggered about twice as often as the end-of-period calculation suggests.

## Experiment | Find the only exponent that works

:::fig scaling

Set the exponent to 1 and increase the number of steps: the path flattens. Set it to 0.3: the path explodes. At 0.5 the picture looks statistically the same at every resolution. That self-similarity is why you cannot tell a day's price chart from a year's without the axis.

:::fig qv

## Python | Simulating paths

```python Vectorised Brownian paths
import numpy as np
import matplotlib.pyplot as plt

def brownian(n_paths, n_steps, T, rng):
    dW = np.sqrt(T / n_steps) * rng.standard_normal((n_paths, n_steps))
    W = np.zeros((n_paths, n_steps + 1))
    np.cumsum(dW, axis=1, out=W[:, 1:])     # axis=1 accumulates along time, not across paths
    return np.linspace(0, T, n_steps + 1), W

rng = np.random.default_rng(1)
t, W = brownian(5000, 250, 1.0, rng)
plt.plot(t, W[:40].T, lw=.6, color="#2340D0", alpha=.45)
plt.plot(t, 1.96*np.sqrt(t), "k", lw=1.4); plt.plot(t, -1.96*np.sqrt(t), "k", lw=1.4)
plt.title("40 Brownian paths and the 95% envelope, which grows like the square root of time"); plt.xlabel("t")
```

The whole array is drawn at once. A Python loop over paths and steps does the same work about a hundred times more slowly.

## Validation | Does the simulation have the right properties?

```python Mean, variance, covariance, independence, quadratic variation
n = len(W)
se = lambda sd: 1.96 * sd / np.sqrt(n)
print(f"mean W_1      {W[:, -1].mean():+.4f}   expected 0      (95% band {se(1):.4f})")
print(f"var W_1       {W[:, -1].var():.4f}    expected 1      (95% band {se(np.sqrt(2)):.4f})")
c = np.cov(W[:, 75], W[:, 200])[0, 1]
print(f"cov(W_.3,W_.8) {c:.4f}   expected 0.3000")
a, b = W[:, 100] - W[:, 50], W[:, 200] - W[:, 100]
print(f"corr of disjoint increments {np.corrcoef(a, b)[0, 1]:+.4f}   expected 0")

for m in (10, 100, 1000, 10000):
    _, w = brownian(400, m, 1.0, rng)
    q = (np.diff(w, axis=1)**2).sum(axis=1)
    print(f"n={m:6d}  quadratic variation mean {q.mean():.4f}  sd {q.std():.4f}  theory {np.sqrt(2/m):.4f}")
```

Every estimate comes with the size of error you should expect. "Close to zero" means nothing without that. The variance in this run lands just outside its 95% band, as about one estimate in twenty should. An estimate three bands away is a bug, and one that is always *exactly* zero is a bug as well.

```python Reflection principle, and the discretisation bias it exposes
for m in (10, 50, 500):
    _, w = brownian(20000, m, 1.0, rng)
    print(f"{m:4d} steps: P(touch 1.0) = {(w.max(axis=1) >= 1).mean():.4f}    2 P(W_1 >= 1) = 0.3173")
```

The simulated touching probability is too low and creeps up as the grid refines, because a discrete path misses crossings between grid points. The same bias affects simulated barrier options. The model is right and the code is right, and the answer is still wrong until the grid is fine enough or a correction is applied.

## Interpretation | The square root of time in practice

- **Risk scales with $\sqrt T$, expected return scales with $T$.** Over a day, noise swamps drift. With 8% drift and 20% volatility, the daily numbers are 0.03% and 1.26%, a ratio of 1 to 40. Over 20 years they are 160% and 89%.
- **One-day VaR to ten-day VaR** by multiplying by $\sqrt{10}$ is this lesson applied. It is valid only if daily changes are uncorrelated with constant variance.
- **Realised variance** is quadratic variation: summing squared intraday returns estimates the day's variance, and finer sampling improves the estimate until bid-ask bounce contaminates it.

## Limits | Where Brownian motion stops describing markets

- **Jumps.** Continuous paths cannot gap. Prices do, overnight and on news, and a stop-loss at 95 can fill at 88.
- **Constant, independent increments.** The absolute values of S&P 500 daily returns have an autocorrelation of 0.31 at one lag and still 0.23 at twenty. Volatility today predicts volatility next month.
- **Microstructure.** Below a few minutes the bid-ask bounce dominates and variance no longer scales with time.
- **Negative values.** $W$ can go anywhere, including below zero. Prices cannot, so the next step is to put Brownian motion in the *exponent*. To do that properly we need a new calculus.

## Assessment

:::quiz brownian-motion
