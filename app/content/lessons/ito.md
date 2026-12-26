## Problem | Your profit is a function of a path with no slope

You hold an option whose value $V(t,S)$ depends on the stock. The stock moves. How much did you make? With ordinary calculus you would write $\dd V=V_t\,\dd t+V_S\,\dd S$ and stop. Do that and a delta-hedged book appears to earn nothing from movement. Real books do earn or lose from movement, every day, in proportion to the *square* of the move.

The missing term exists because Brownian paths are so rough that second-order terms do not vanish. Kiyosi Itô worked out the correct calculus in the 1940s. This lesson derives his formula and uses it. Everything in continuous-time finance, starting with the Black-Scholes equation, is an application.

## Mathematics | Integrals against a random path

We want to give meaning to $\int_0^T H_t\,\dd W_t$. Read it as a trading profit: $H_t$ is the number of units held and $\dd W_t$ is the price change that follows. On a grid,

$$I_n=\sum_{i=0}^{n-1}H_{t_i}\,(W_{t_{i+1}}-W_{t_i}).$$

Notice **where $H$ is evaluated**: at the *left* end, before the move. For a smooth integrator the choice would not matter in the limit. For Brownian motion it does. In finance the left end is forced on us, because you must choose the position before you see the price change. Evaluating at the midpoint would mean trading on information you do not have.

:::def Itô integral
For an adapted process $H$ with $\E\int_0^TH_t^2\,\dd t<\infty$, the Itô integral $\int_0^TH_t\,\dd W_t$ is the mean-square limit of the left-endpoint sums $I_n$. It satisfies

$$\E\Big[\int_0^TH_t\,\dd W_t\Big]=0,\qquad \E\Big[\Big(\int_0^TH_t\,\dd W_t\Big)^2\Big]=\E\int_0^TH_t^2\,\dd t.$$
:::

The first property says that no adapted strategy makes money on average by trading a driftless asset. The second, the **Itô isometry**, converts the variance of a trading profit into an ordinary integral.

An **Itô process** has a predictable part and a random part:

$$\dd X_t=\mu_t\,\dd t+\sigma_t\,\dd W_t\quad\text{short for}\quad X_t=X_0+\int_0^t\mu_s\,\dd s+\int_0^t\sigma_s\,\dd W_s.$$

## Derivation | Itô's lemma from a Taylor expansion

:::derive Itô's lemma
-- Expand to second order
For a smooth $f(t,x)$ and a small step,
$$\Delta f=f_t\,\Delta t+f_x\,\Delta X+\tfrac12f_{xx}(\Delta X)^2+f_{tx}\,\Delta t\,\Delta X+\tfrac12f_{tt}(\Delta t)^2+\cdots$$
-- Work out the size of $(\Delta X)^2$
With $\Delta X=\mu\,\Delta t+\sigma\,\Delta W$ and $\Delta W\sim\sqrt{\Delta t}$,
$$(\Delta X)^2=\underbrace{\sigma^2(\Delta W)^2}_{\text{order }\Delta t}+\underbrace{2\mu\sigma\,\Delta t\,\Delta W}_{\text{order }\Delta t^{3/2}}+\underbrace{\mu^2(\Delta t)^2}_{\text{order }\Delta t^2}.$$
-- Keep only what survives the sum
There are $T/\Delta t$ steps. Terms of order $\Delta t$ add up to something finite. Terms of order $\Delta t^{3/2}$ or higher add up to zero in the limit. So $f_{tx}$, $f_{tt}$ and the last two pieces above disappear.
-- Replace $(\Delta W)^2$ by $\Delta t$
Each $(\Delta W_i)^2-\Delta t$ has mean 0 and variance $2(\Delta t)^2$. Summed over $n$ steps the total variance is of order $1/n$, so the weighted sum converges to zero in mean square. This is the quadratic variation result from the last lesson, now earning its keep.
-- State the result
$$\boxed{\ \dd f=\Big(f_t+\mu f_x+\tfrac12\sigma^2f_{xx}\Big)\dd t+\sigma f_x\,\dd W\ }$$
The extra term $\tfrac12\sigma^2f_{xx}\,\dd t$ is not random. Curvature in a noisy environment produces a predictable drift. This is Jensen's inequality, one instant at a time.
:::

A practical way to remember it is the multiplication table $\dd W\cdot\dd W=\dd t$, $\ \dd W\cdot\dd t=0$, $\ \dd t\cdot\dd t=0$, applied to a second-order Taylor expansion.

:::derive Two integrals you can now do
-- Apply the lemma to $f(x)=x^2$ with $X=W$
Here $\mu=0$, $\sigma=1$, $f_x=2x$, $f_{xx}=2$:
$$\dd(W^2)=\dd t+2W\,\dd W.$$
-- Integrate and rearrange
$$\int_0^TW_t\,\dd W_t=\tfrac12W_T^2-\tfrac12T.$$
Ordinary calculus would give $\tfrac12W_T^2$. That answer has expectation $T/2$, which contradicts the zero-mean property. The correction repairs it.
-- Apply it to $f(x)=x^4$ to get a moment
$\dd(W^4)=4W^3\,\dd W+6W^2\,\dd t$. Take expectations, and the $\dd W$ term drops out:
$$\E[W_T^4]=6\int_0^T\E[W_t^2]\,\dd t=6\int_0^Tt\,\dd t=3T^2.$$
Turning an expectation into an ordinary integral is one of the most useful tricks in the subject.
:::

For two processes the **product rule** has a correction too: $\dd(XY)=X\,\dd Y+Y\,\dd X+\dd X\,\dd Y$, where $\dd W^1\dd W^2=\rho\,\dd t$ for correlated Brownian motions.

## Worked example | The gamma in a hedged option position

An option has $\Delta=0.457$, $\Gamma=0.0255$ and $\Theta=-7.80$ per year, with $S=100$ and volatility 22%. You own it and are short 0.457 shares.

Over one day ($\Delta t=1/252$) the hedged position changes by

$$\Delta\Pi\approx\Theta\,\Delta t+\tfrac12\Gamma(\Delta S)^2.$$

| Stock move | $\Theta\,\Delta t$ | $\tfrac12\Gamma(\Delta S)^2$ | Net per option |
|---|---|---|---|
| 0.00 | −0.031 | 0.000 | −0.031 |
| ±1.00 | −0.031 | +0.013 | −0.018 |
| ±1.386 (one sd) | −0.031 | +0.024 | −0.006 |
| ±3.00 | −0.031 | +0.115 | +0.084 |

The direction of the move is irrelevant and the size is what matters. Itô's lemma replaces $(\Delta S)^2$ by its typical size $\sigma^2S^2\Delta t$, which for a one-standard-deviation day is $1.386^2$. The small remaining loss of 0.006 is interest: shorting the shares raised about 41 more than the option cost, and a day's interest on that cash at 4% makes up the difference. [[lesson-black-scholes|The lesson on Black-Scholes]] turns this table into an equation.

## Experiment | Left, middle, right

:::fig ito-sum

The three sums differ by an amount that does **not** shrink as you refine the grid. The gap between right and left is $\sum(\Delta W)^2\to T$. If a backtest accidentally uses the closing price to decide the position held *during* that day, it is computing the right-hand sum, and its profit is inflated by the quadratic variation of the asset. Look-ahead bias is a stochastic calculus error.

## Python | Verifying the lemma numerically

```python Ito's correction appears in every path
import numpy as np
rng = np.random.default_rng(7)
T, n, paths = 1.0, 2000, 20000
dW = rng.standard_normal((paths, n)) * np.sqrt(T/n)
W = np.hstack([np.zeros((paths, 1)), dW.cumsum(axis=1)])

ito = (W[:, :-1] * dW).sum(axis=1)                      # position chosen before the move
mid = (0.5*(W[:, :-1] + W[:, 1:]) * dW).sum(axis=1)     # uses half of the future move
print("mean of left-point sum ", ito.mean().round(4), "  theory 0")
print("mean of midpoint sum   ", mid.mean().round(4), "  theory", T/2)
print("largest gap to (W_T^2 - T)/2 :", np.abs(ito - 0.5*(W[:, -1]**2 - T)).max().round(4))
print("variance of the integral", ito.var().round(4), "  isometry says", T**2/2)
```

The third line is a *pathwise* check. It compares the integral with the closed form on each of the 20,000 paths, not only on average.

```python Solving a general Ito process with Euler's scheme
def euler(mu, sigma, x0, T, n, paths, rng):
    """dX = mu(t,x)dt + sigma(t,x)dW. Coefficients are evaluated at the start of each step."""
    dt = T / n
    x = np.full(paths, float(x0))
    for i in range(n):
        x = x + mu(i*dt, x) * dt + sigma(i*dt, x) * np.sqrt(dt) * rng.standard_normal(paths)
    return x

# mean-reverting rate: dr = 0.8(0.05 - r)dt + 0.01 dW, with known mean and variance
x = euler(lambda t, r: 0.8*(0.05 - r), lambda t, r: 0.01, 0.02, 2.0, 200, 50000, rng)
mean = 0.05 + (0.02 - 0.05)*np.exp(-1.6)
sd = 0.01*np.sqrt((1 - np.exp(-3.2)) / 1.6)
print(f"mean {x.mean():.5f} (exact {mean:.5f})   sd {x.std():.5f} (exact {sd:.5f})")
```

## Validation | How fast does the discrete sum converge?

```python Error against grid size
for n in (25, 100, 400, 1600):
    dW = rng.standard_normal((5000, n)) * np.sqrt(1/n)
    W = np.hstack([np.zeros((5000, 1)), dW.cumsum(axis=1)])
    err = (W[:, :-1]*dW).sum(axis=1) - 0.5*(W[:, -1]**2 - 1)
    print(f"n={n:5d}  rms error {np.sqrt((err**2).mean()):.4f}   theory {np.sqrt(0.5/n):.4f}")
```

The error equals $\tfrac12(T-Q_n)$, half the gap between quadratic variation and its limit, so its standard deviation is $\tfrac12\sqrt{2T^2/n}=T/\sqrt{2n}$. Quadrupling the grid halves the error. Predicting the size of an error *before* measuring it is a much stronger test than observing that the error is small.

## Interpretation | What the correction means for money

- **Convexity earns, and time pays for it.** For a long option $V_{SS}>0$, so movement adds value. A fair price therefore must lose value when nothing moves. Gamma and theta are two sides of one term.
- **Volatility reduces compound growth.** Applied to $\ln S$, the lemma produces a drift of $\mu-\tfrac12\sigma^2$. [[lesson-gbm|The next lesson]] measures it.
- **No free lunch from timing.** $\E\int H\,\dd W=0$ for any admissible rule $H$, however clever. If a strategy profits on a driftless asset in simulation, look for a peek at the future.

## Limits | Assumptions hiding in the notation

- **Smoothness of $f$.** The lemma needs $f_{xx}$. Option payoffs have a kink at the strike, so the formula holds before expiry and needs care at expiry, exactly where hedging is hardest.
- **Continuous paths.** With jumps there is an additional term for the finite change at each jump.
- **Continuous trading.** The replacement $(\Delta W)^2\to\Delta t$ is a limit. Re-hedging daily leaves a random residual with standard deviation proportional to $1/\sqrt n$.

## Assessment

:::quiz ito
