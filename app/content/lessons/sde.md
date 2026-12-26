---
title: Stochastic differential equations and their simulation
mins: 100
sum: Mean reversion, square-root processes and how to simulate what cannot be solved. Weak and strong error, and schemes that break.
pre: gbm, ito, numerical
out: Solve the Ornstein-Uhlenbeck equation and estimate it from data; Distinguish weak from strong convergence and measure both; Choose a scheme that respects the state space
read: glasserman ~ Chapters 3 and 6, on exact simulation and discretisation. | grzelak ~ The lectures on simulating the CIR and Heston processes.
---
## Problem | A process with a home

Stock prices wander. Interest rates, volatility and the spread between two similar shares do not: when they are high they tend to fall, and when low they tend to rise. Geometric Brownian motion cannot describe that.

The simplest equation with a home level is $\dd X=\kappa(\theta-X)\,\dd t+\sigma\,\dd W$. It has a solution. Change the noise to $\sigma\sqrt X\,\dd W$, so that a rate cannot become negative, and it no longer has a simple one. You then simulate, in small steps, and a new question appears. How wrong are the steps? One popular scheme produces the square root of a negative number within the first hundred paths.

## Mathematics | Equations driven by noise

:::def Stochastic differential equation
$$\dd X_t=a(t,X_t)\,\dd t+b(t,X_t)\,\dd W_t$$
is shorthand for the integral equation $X_t=X_0+\int_0^ta\,\dd s+\int_0^tb\,\dd W_s$. If $a$ and $b$ are Lipschitz in $x$ and grow at most linearly, there is a unique solution that does not explode.
:::

| Model | Equation | Used for |
|---|---|---|
| GBM | $\dd S=\mu S\,\dd t+\sigma S\,\dd W$ | shares |
| Ornstein-Uhlenbeck (Vasicek) | $\dd X=\kappa(\theta-X)\,\dd t+\sigma\,\dd W$ | rates, spreads |
| CIR | $\dd X=\kappa(\theta-X)\,\dd t+\sigma\sqrt X\,\dd W$ | rates, variance |

For CIR the origin cannot be reached if $2\kappa\theta\ge\sigma^2$, the **Feller condition**.

:::def Weak and strong error
For a scheme $\hat X$ with step $h$: the **strong** error $\E|\hat X_T-X_T|$ compares paths driven by the same noise. The **weak** error $|\E f(\hat X_T)-\E f(X_T)|$ compares averages. Pricing a European option needs only weak accuracy. Hedging along a path needs strong accuracy.
:::

## Derivation | Solving, stepping, correcting

:::derive The Ornstein-Uhlenbeck solution
-- Remove the drift with an integrating factor
Let $Y_t=e^{\kappa t}X_t$. By the product rule,
$$\dd Y=\kappa e^{\kappa t}X\,\dd t+e^{\kappa t}\big(\kappa(\theta-X)\,\dd t+\sigma\,\dd W\big)=\kappa\theta e^{\kappa t}\,\dd t+\sigma e^{\kappa t}\,\dd W.$$
The unknown $X$ has disappeared from the right-hand side.
-- Integrate and multiply back
$$X_t=\theta+(X_0-\theta)e^{-\kappa t}+\sigma\int_0^te^{-\kappa(t-s)}\,\dd W_s.$$
-- Read the distribution
The integral of a fixed function against $W$ is normal. By the isometry its variance is
$$\Var X_t=\sigma^2\int_0^te^{-2\kappa(t-s)}\,\dd s=\frac{\sigma^2}{2\kappa}\big(1-e^{-2\kappa t}\big).$$
-- Interpret
Shocks fade with half-life $\ln2/\kappa$. The variance levels off at $\sigma^2/2\kappa$, whereas for Brownian motion it grows for ever.
-- Get an exact scheme
Over a step $h$: $X_{t+h}=\theta+(X_t-\theta)e^{-\kappa h}+\sqrt{\tfrac{\sigma^2}{2\kappa}(1-e^{-2\kappa h})}\;Z$. This is an autoregression, so $\kappa$ can be estimated by regressing $X_{t+h}$ on $X_t$.
:::

:::derive Euler and Milstein
-- Freeze the coefficients (Euler)
$\hat X_{n+1}=\hat X_n+a\,h+b\,\Delta W$. The error comes mostly from freezing $b$ during the step.
-- Expand $b$ inside the step
$b(X_s)\approx b(X_n)+b'(X_n)\,b(X_n)\,(W_s-W_n)$.
-- Integrate the correction
$\int_{t_n}^{t_{n+1}}(W_s-W_n)\,\dd W_s=\tfrac12\big((\Delta W)^2-h\big)$, the integral from [[lesson-ito|Itô calculus]].
-- Add it (Milstein)
$$\hat X_{n+1}=\hat X_n+a\,h+b\,\Delta W+\tfrac12bb'\big((\Delta W)^2-h\big).$$
-- State the orders
Strong error: Euler $h^{1/2}$, Milstein $h$. Weak error: $h$ for both. If $b$ is constant, the two coincide.
:::

## Worked example | A spread trade

A spread between two shares follows OU with $\theta=0$, $\kappa=6$ per year and $\sigma=0.12$. Today it is at $0.05$.

- Half-life: $\ln2/6=0.1155$ years, about 29 trading days.
- Long-run standard deviation: $0.12/\sqrt{12}=0.0346$. Today's spread is 1.44 standard deviations wide.
- Expected level in one month ($t=1/12$): $0.05e^{-0.5}=0.0303$. The expected gain from a short position is 0.0197.
- Standard deviation in one month: $\sqrt{0.0012(1-e^{-1})}=0.0275$.

The ratio of expected gain to risk over the month is 0.72. That looks excellent, if $\kappa$ is really 6. The next section shows how uncertain that is.

## Experiment | Euler, Milstein, exact

:::fig sde-schemes

All three use the same noise. Reduce the number of steps to 4 and see which approximation leaves the true path first.

## Python | Simulate and measure the error

```python Strong and weak order for GBM
import numpy as np
rng = np.random.default_rng(0)
mu, sig, X0, T, paths = .1, .5, 1., 1., 40_000
fine = 512; dW = rng.standard_normal((paths, fine))*np.sqrt(T/fine)
exact = X0*np.exp((mu - sig**2/2)*T + sig*dW.sum(1))
print("steps  strong Euler  strong Milstein   weak Euler")
rows = []
for n in (8, 16, 32, 64, 128):
    h = T/n; w = dW.reshape(paths, n, -1).sum(2); e = np.full(paths, X0); m = e.copy()
    for i in range(n):
        e = e*(1 + mu*h + sig*w[:, i])
        m = m*(1 + mu*h + sig*w[:, i] + .5*sig**2*(w[:, i]**2 - h))
    weak = X0*(1 + mu*h)**n - X0*np.exp(mu*T)                          # E[Euler] is known exactly here
    rows.append([abs(e - exact).mean(), abs(m - exact).mean(), abs(weak)])
    print(f"{n:5d} {rows[-1][0]:12.5f} {rows[-1][1]:15.5f} {rows[-1][2]:13.6f}")
print("measured orders", np.log2(np.array(rows)[:-1]/np.array(rows)[1:]).mean(0).round(2))
```

```python A square-root process that must not go negative
kappa, theta, s, v0 = 1.5, .04, .6, .04                               # Feller fails: 2*1.5*.04 < .36
n = 200; h = 1/n
def cir(scheme, paths=50_000, seed=1):
    r = np.random.default_rng(seed); v = np.full(paths, v0); neg = 0
    for i in range(n):
        z = r.standard_normal(paths)
        if scheme == "absorb": v = np.maximum(v, 0); v = v + kappa*(theta - v)*h + s*np.sqrt(v*h)*z
        if scheme == "full truncation": p = np.maximum(v, 0); v = v + kappa*(theta - p)*h + s*np.sqrt(p*h)*z
        neg += (v < 0).sum()
    return np.maximum(v, 0), neg/(paths*n)
def cir_exact(paths=50_000, seed=1):
    r = np.random.default_rng(seed); c = s*s*(1 - np.exp(-kappa))/(4*kappa); d = 4*kappa*theta/s**2
    return c*r.noncentral_chisquare(d, v0*np.exp(-kappa)/c, paths)
print("true mean", theta + (v0 - theta)*np.exp(-kappa))
for name in ("absorb", "full truncation"):
    v, neg = cir(name); print(f"{name:16s} mean {v.mean():.5f}  steps below zero {neg:.1%}  E[sqrt v] {np.sqrt(v).mean():.4f}")
x = cir_exact(); print(f"{'exact':16s} mean {x.mean():.5f}{'':28s}E[sqrt v] {np.sqrt(x).mean():.4f}")
```

Setting negative values to zero before each step adds a little variance every time, and the mean drifts up. The full-truncation scheme lets the hidden variable go below zero and only cleans what enters the square root. Its bias is much smaller.

## Validation | Recover the parameters

```python How well can mean reversion be estimated?
def ou(x0, k, th, s, h, n, paths, rng):
    a, b = np.exp(-k*h), s*np.sqrt((1 - np.exp(-2*k*h))/(2*k)); x = np.empty((paths, n+1)); x[:, 0] = x0
    for i in range(n): x[:, i+1] = th + (x[:, i] - th)*a + b*rng.standard_normal(paths)
    return x
h = 1/252
for years in (2, 10, 40):
    X = ou(0, 6, 0, .12, h, int(252*years), 400, rng)
    x, y = X[:, :-1], X[:, 1:]; xm, ym = x.mean(1, keepdims=True), y.mean(1, keepdims=True)
    phi = ((x-xm)*(y-ym)).sum(1)/((x-xm)**2).sum(1); k = -np.log(phi)/h
    print(f"{years:2d} years of daily data: estimated kappa has median {np.median(k):5.2f}, 5% to 95% range {np.quantile(k, .05):5.2f} to {np.quantile(k, .95):5.2f}   (truth 6)")
```

The estimate is biased **upwards** in short samples: mean reversion always looks faster than it is. A pair trader who trusts two years of data will expect profits that arrive too late.

## Interpretation | What to choose

- **Exact simulation first**, when the distribution is known. No step size, no bias.
- **Euler with small steps** for pricing smooth payoffs. Milstein when paths matter.
- **Transform before you step.** Simulating $\ln S$ for GBM makes Euler exact.

## Limits | Where simulation misleads

- **Barriers.** A path checked daily misses crossings between dates. The error is of order $\sqrt h$, whatever the scheme.
- **Stiffness.** If $\kappa h>2$, Euler oscillates and explodes.
- **Two noises.** Milstein in several dimensions needs correlated double integrals that are hard to simulate.

## Assessment

:::quiz sde

=== questions
?mc sd1 1 mean reversion
Which statement about an Ornstein-Uhlenbeck process is true?
* Its variance approaches a finite limit
- Its variance grows in proportion to time
- It can never become negative
- Its mean equals its starting value at all times
> The limit is $\sigma^2/2\kappa$. The process is normal and can take any sign.
?mc sd2 1 weak and strong error
You price a European call by simulating many paths. Which error matters?
* The weak error, because only the distribution at maturity enters
- The strong error, because each path must be right
- Neither, because averages remove discretisation error
- Only the statistical error
> Averages do not remove bias. But the bias of the *average* is the weak error.
?mc sd3 1 schemes
Milstein and Euler give the same path when
* the diffusion coefficient does not depend on the state
- the drift is zero
- the step size is below one day
- the process is a martingale
> The correction is $\tfrac12bb'((\Delta W)^2-h)$, which is zero when $b'=0$.
?num sd4 half-life | log(2)/4*252 | 0.5
Mean reversion speed is 4 per year. What is the half-life in trading days (252 per year)?
> $\ln2/4=0.1733$ years, or 43.7 days.
?num sd5 stationary variance | 0.02/sqrt(2*0.5) | 0.0003
A rate follows OU with $\sigma=0.02$ and $\kappa=0.5$. What is its long-run standard deviation?
> $\sigma/\sqrt{2\kappa}=0.02$.
?expr sd6 conditional mean | x,k,m,t | m+(x-m)*exp(-k*t)
Write $\E[X_t\mid X_0=x]$ for an OU process with speed $k$ and level $m$.
> The stochastic integral has mean zero.
?code sd7 3 exact simulation | Exact Ornstein-Uhlenbeck paths
Write `ou_paths(x0, kappa, theta, sigma, T, n, paths, seed)` that returns an array of shape (paths, n+1) with the exact transition distribution at every step, so that the result is right even for `n=1`.
```starter
import numpy as np

def ou_paths(x0, kappa, theta, sigma, T, n, paths, seed=0):
    # your code here
    ...
```
```tests
import numpy as np
A = (0.10, 2.0, 0.04, 0.05, 1.5)
def test_shape():
    "Shape and starting value"
    X = ou_paths(*A, 6, 100); assert X.shape == (100, 7) and np.allclose(X[:, 0], .10)
def test_one_step():
    "One big step already has the right mean and variance"
    X = ou_paths(*A, 1, 200000)[:, -1]; m = .04+.06*np.exp(-3); v = .0025/4*(1-np.exp(-6)); assert abs(X.mean()-m) < 4*(v/2e5)**.5, f"mean {X.mean():.5f}, expected {m:.5f}"; assert abs(X.var()/v-1) < .015
def test_many_steps():
    "Ten steps give the same distribution"
    X = ou_paths(*A, 10, 200000)[:, -1]; v = .0025/4*(1-np.exp(-6)); assert abs(X.var()/v-1) < .015
def test_correlation():
    "Correlation between dates fades at the right speed"
    X = ou_paths(.04, 2., .04, .05, 10, 100, 40000); c = np.corrcoef(X[:, 60], X[:, 65])[0, 1]; assert abs(c-np.exp(-1.)) < .02, f"correlation {c:.3f}, expected {np.exp(-1):.3f}"
```
```sol
import numpy as np

def ou_paths(x0, kappa, theta, sigma, T, n, paths, seed=0):
    rng = np.random.default_rng(seed); h = T / n
    a = np.exp(-kappa * h); b = sigma * np.sqrt((1 - a * a) / (2 * kappa))
    X = np.empty((paths, n + 1)); X[:, 0] = x0
    for i in range(n):
        X[:, i + 1] = theta + (X[:, i] - theta) * a + b * rng.standard_normal(paths)
    return X
```
! Use $e^{-\kappa h}$ and the exact variance $\frac{\sigma^2}{2\kappa}(1-e^{-2\kappa h})$, not $1-\kappa h$ and $\sigma^2h$.
?open sd8 pairs trading
You estimate a half-life of 12 days for a spread from two years of data and plan to trade it. List the statistical reasons to be careful, and design a check that uses simulation.
* Mentions the downward bias of the estimated half-life in short samples
* Mentions selection: this pair was chosen from many because it looked mean-reverting
* Considers that the spread may be a random walk, and how often that looks mean-reverting
* Proposes simulating random walks or slow processes of the same length and repeating the whole selection
* Includes costs or the time that capital is tied up
> With two years of data the regression overstates the speed. A process without any mean reversion also shows a positive estimate, since a finite sample always returns to its own average. If I examined 500 pairs and kept the fastest, the bias is larger still. Check: simulate 500 pairs of independent random walks with realistic volatility, run my full selection procedure, and record the best half-life and its backtest profit. Repeat 1,000 times. If my result lies well inside that distribution there is no evidence. Then estimate on the first year, trade the second, and subtract costs for each round trip.
?card
Solution, mean and variance of an OU process.
> $X_t=\theta+(X_0-\theta)e^{-\kappa t}+\sigma\int_0^te^{-\kappa(t-s)}\dd W_s$. Variance $\frac{\sigma^2}{2\kappa}(1-e^{-2\kappa t})$.
?card
Strong and weak orders of Euler and Milstein?
> Strong: $\tfrac12$ and $1$. Weak: $1$ and $1$.
?card
What is the Feller condition, and what does it guarantee?
> $2\kappa\theta\ge\sigma^2$: the square-root process never reaches zero.
?recall Solve the Ornstein-Uhlenbeck equation
From memory: solve $\dd X=\kappa(\theta-X)\dd t+\sigma\dd W$ and find the mean, the variance and the half-life.
* Uses the integrating factor $e^{\kappa t}$ with the product rule
* Integrates and multiplies back
* Applies the isometry to get the variance
* States the long-run variance and the half-life $\ln2/\kappa$
> $\dd(e^{\kappa t}X)=\kappa\theta e^{\kappa t}\dd t+\sigma e^{\kappa t}\dd W$, so $X_t=\theta+(X_0-\theta)e^{-\kappa t}+\sigma\int_0^te^{-\kappa(t-s)}\dd W_s$. The mean decays to $\theta$ with half-life $\ln2/\kappa$, and the variance $\frac{\sigma^2}{2\kappa}(1-e^{-2\kappa t})$ tends to $\sigma^2/2\kappa$.
