---
title: Stochastic volatility and the Heston model
mins: 105
sum: Volatility with a life of its own. The pricing equation in two variables, what each parameter does, and how to simulate a variance that touches zero.
pre: fourier-pricing, sde, greeks-hedging
out: Derive the two-factor pricing equation and explain the volatility risk premium; Relate each Heston parameter to a feature of the smile; Simulate Heston and know the size of the bias
read: heston ~ The original paper of 1993: clear, short and still the reference. | grzelak ~ The lectures on Heston, including efficient simulation.
---
## Problem | The missing second source of risk

On quiet days the S&P 500 moves half a percent, and in March 2020 it moved 9%. Volatility is not constant. It is not a function of price alone either: the index has stood at the same level in calm and in panic. Volatility behaves like a random process that rises quickly, returns slowly, and usually jumps up when prices fall.

If it is random, a hedger with only the stock faces a risk that shares cannot remove. Then the option price is no longer fixed by replication from the stock alone. A second traded option is needed, and a new quantity enters: what the market charges for bearing volatility risk.

## Mathematics | The model

:::def Heston (1993)
Under $\Q$,
$$\dd S=(r-q)S\,\dd t+\sqrt vS\,\dd W^1,\qquad\dd v=\kappa(\theta-v)\,\dd t+\xi\sqrt v\,\dd W^2,\qquad\dd W^1\dd W^2=\rho\,\dd t.$$
:::

| Parameter | Meaning | Effect on the smile |
|---|---|---|
| $v_0$ | variance today | level of short maturities |
| $\theta$ | long-run variance | level of long maturities |
| $\kappa$ | speed of return | how fast short becomes long; flattens long smiles |
| $\xi$ | volatility of variance | curvature |
| $\rho$ | correlation with the price | tilt: negative gives a downward slope |

The variance process is the CIR process from [[lesson-sde|the SDE lesson]]. If $2\kappa\theta\ge\xi^2$ it never reaches zero. Fits to equity markets nearly always violate this.

The expected average variance has a simple form:
$$\bar v(T)=\E\Big[\frac1T\int_0^Tv\,\dd t\Big]=\theta+(v_0-\theta)\frac{1-e^{-\kappa T}}{\kappa T}.$$
Its square root is close to the fair rate of a variance swap, and is a good first guess for at-the-money volatility.

## Derivation | Two factors, one free function

:::derive The pricing equation
-- Hedge option $V$ with stock and a second option $U$
$\Pi=V-\Delta S-hU$. Itô's lemma in two variables, with $\dd S\,\dd v=\rho\xi vS\,\dd t$, gives for each option
$$\dd V=\mathcal LV\,\dd t+V_S\,\dd S+V_v\,\dd v,\quad\mathcal LV=V_t+\tfrac12vS^2V_{SS}+\rho\xi vSV_{Sv}+\tfrac12\xi^2vV_{vv}.$$
-- Remove both sources of risk
$h=V_v/U_v$ removes $\dd v$, and $\Delta=V_S-hU_S$ removes $\dd S$.
-- Demand the riskless rate and separate
Everything about $V$ goes to one side and everything about $U$ to the other:
$$\frac{\mathcal LV+rSV_S-rV}{V_v}=\frac{\mathcal LU+rSU_S-rU}{U_v}.$$
-- Conclude
Two arbitrary options give the same ratio, so it cannot depend on the contract. Call it $-\big(\kappa^P(\theta^P-v)-\lambda(S,v,t)\big)$. No-arbitrage does not determine $\lambda$. It is the **price of volatility risk**, and it must be learned from option prices.
-- Choose its form
Heston takes $\lambda$ proportional to $v$. Then the drift under $\Q$ has the same shape as before, with $\kappa=\kappa^P+\lambda$ and $\theta=\kappa^P\theta^P/\kappa$:
$$V_t+\tfrac12vS^2V_{SS}+\rho\xi vSV_{Sv}+\tfrac12\xi^2vV_{vv}+rSV_S+\kappa(\theta-v)V_v-rV=0.$$
:::

:::derive The characteristic function
-- Guess an exponential of a linear function
For $x=\ln(S/F)$ try $\phi(u)=\E[e^{iux_T}]=\exp\big(iux+C(\tau)+D(\tau)v\big)$.
-- Insert it into the pricing equation
All terms are either free of $v$ or proportional to $v$. Collecting them gives two ordinary equations:
$$D'=\tfrac12\xi^2D^2+(\rho\xi iu-\kappa)D-\tfrac12(u^2+iu),\qquad C'=\kappa\theta D,\qquad C(0)=D(0)=0.$$
-- Solve
The first is a Riccati equation with constant coefficients. With $d=\sqrt{(\rho\xi iu-\kappa)^2+\xi^2(u^2+iu)}$ and $g=\frac{\kappa-\rho\xi iu-d}{\kappa-\rho\xi iu+d}$,
$$D=\frac{\kappa-\rho\xi iu-d}{\xi^2}\,\frac{1-e^{-d\tau}}{1-ge^{-d\tau}},$$
and $C$ follows by integration. This version, with $e^{-d\tau}$, avoids the jumps of the complex logarithm.
-- See why it works
The model is **affine**: drift and variance are linear in the state. Every affine model leads to such equations.
:::

## Worked example | Reading parameters

Take $v_0=0.04$, $\theta=0.06$, $\kappa=2$, $\xi=0.6$, $\rho=-0.7$.

- Volatility today is 20%, and the long-run level is $\sqrt{0.06}=24.5\%$.
- Half-life of a shock: $\ln2/2=0.35$ years, about four months.
- Expected average variance over one year: $0.06-0.02\times\frac{1-e^{-2}}2=0.06-0.00865=0.05135$, or 22.7%.
- Feller: $2(2)(0.06)=0.24<0.36$. Violated.
- When the stock falls by one standard deviation in a day, variance is expected to rise by 0.7 of its own daily standard deviation, $0.6\sqrt{0.04}/\sqrt{252}=0.0076$, so by 0.0053. Volatility goes from 20% to about 21.3%.

## Experiment | One parameter at a time

:::fig heston-smile

Move $\rho$, then $\xi$, then $\kappa$. Notice that a large $\kappa$ and a small $\xi$ produce nearly the same smile. This is why calibrations struggle to tell them apart.

## Python | Price, smile, paths

```python Smiles from the library formula
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
base = dict(kappa=2., theta=.06, xi=.6, rho=-.7, v0=.04)
def smile(T, k, **p):
    q = {**base, **p}; K = 100*np.exp(k); c = fl.heston_call(100, K, T, 0, **q)
    return np.array([fl.implied_vol(a if x >= 100 else a - 100 + x, 100, x, T, 0, "call" if x >= 100 else "put") for a, x in zip(c, K)])
k = np.linspace(-.35, .25, 25)
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2), sharey=True)
for a, name, vals in ((ax[0], "rho", (-.9, -.5, 0)), (ax[1], "xi", (.2, .6, 1.)), (ax[2], "kappa", (.5, 2, 6))):
    for v in vals: a.plot(k, 100*smile(1., k, **{name: v}), label=f"{name}={v}")
    a.legend(); a.set_xlabel("log-moneyness")
ax[0].set_title("One-year implied volatility, %");
```

```python Simulation: full truncation against the formula
def simulate(T, n, m, seed=0, kappa=2., theta=.06, xi=.6, rho=-.7, v0=.04):
    rng = np.random.default_rng(seed); h = T/n; x = np.zeros(m); v = np.full(m, v0)
    for _ in range(n):
        z1 = rng.standard_normal(m); z2 = rho*z1 + np.sqrt(1-rho**2)*rng.standard_normal(m); p = np.maximum(v, 0)
        x += -.5*p*h + np.sqrt(p*h)*z1; v += kappa*(theta-p)*h + xi*np.sqrt(p*h)*z2
    return 100*np.exp(x)
K = np.array([80, 100, 120.]); ref = fl.heston_call(100, K, 1., 0, **base)
print("formula        ", ref.round(4))
for n in (10, 50, 250):
    S = simulate(1., n, 200_000); y = np.maximum(S[:, None] - K, 0)
    print(f"{n:4d} steps bias", (y.mean(0) - ref).round(4), "  2 se", (2*y.std(0)/len(S)**.5).round(4), "  mean of S", S.mean().round(3))
```

## Validation | Limits, bounds, and an independent route

```python Four checks
print("1 xi -> 0 gives Black-Scholes:", abs(fl.heston_call(100, 105., 1, .02, 2., .04, 1e-4, 0., .04) - fl.bs_price(100, 105, 1, .02, .2)) < 1e-4)
print("2 martingale, phi(-i) = 1   :", abs(fl.heston_cf(np.array([-1j + 1e-12]), 1., **base)[0] - 1) < 1e-9)
f = lambda T: base["theta"] + (base["v0"]-base["theta"])*(1-np.exp(-2*T))/(2*T)              # variance swap from the option strip
ks = np.exp(np.linspace(-6, 3, 6001)); c = fl.heston_call(1., ks, 1., 0, **base, umax=400, n=8000); otm = np.where(ks < 1, c - 1 + ks, c)
strip = 2*np.sum(.5*(otm[1:]/ks[1:]**2 + otm[:-1]/ks[:-1]**2)*np.diff(ks))
print("3 strip of options", strip.round(5), " expected average variance", round(f(1.), 5))
def cos_heston(K, T, N=256, L=14):
    c1, c2 = -.5*f(T)*T, f(T)*T*1.6; a, b = c1 - L*c2**.5, c1 + L*c2**.5; j = np.arange(N); om = j*np.pi/(b-a); d = np.log(K/100)
    chi = ((np.cos((d-a)*om)*np.exp(d) - np.exp(a)) + om*np.sin((d-a)*om)*np.exp(d))/(1+om**2); psi = np.where(j == 0, d-a, np.sin((d-a)*om)/np.where(j == 0, 1, om))
    A = np.real(fl.heston_cf(om + 0j, T, **base)*np.exp(-1j*om*a)); A[0] *= .5; return (2/(b-a)*(K*psi - 100*chi)*A).sum() + 100 - K
print("4 COS against Lewis:", max(abs(cos_heston(x, 1.) - y) for x, y in zip(K, ref)))
```

Test 3 is remarkable. The option strip, which knows nothing about Heston, returns the model's expected variance to four digits.

## Interpretation | What changes for a trader

- **Delta.** The total sensitivity to a move of the stock includes the associated move of volatility: $V_S+\rho\frac{\xi}{S}V_v$. With $\rho<0$ this hedge holds *fewer* shares for a call than Black-Scholes says.
- **Vega hedging is part of the model** and not a patch: a second option is needed.
- **The volatility risk premium.** Index options have on average cost more than their hedged payoff. In the model, $\theta$ under $\Q$ exceeds $\theta$ under $\P$: people pay to be protected from rising volatility.

## Limits | Where Heston falls short

- **Short maturities.** A diffusion needs time to build skew. One-week smiles are too flat. Jumps help.
- **Parameters that move.** Recalibrated daily, "constants" wander. This is a sign of a wrong model.
- **Time near zero.** With Feller violated, variance spends much of its time near zero, which looks unlike real volatility.

## Assessment

:::quiz heston

=== questions
?mc he1 1 incomplete markets
Why does the Heston price need information beyond the stock's dynamics?
* Volatility risk cannot be hedged with the stock, so its price must come from other options
- The characteristic function has no closed form
- The interest rate becomes random
- The model allows arbitrage when Feller is violated
> With two sources of risk and one traded asset, no-arbitrage leaves a free function: the price of volatility risk.
?mc he2 1 parameters
Which parameter mainly controls the *slope* of the smile?
* $\rho$
- $\theta$
- $v_0$
- $\kappa$
> Negative correlation makes low prices coincide with high volatility, which fattens the left tail.
?mc he3 1 simulation
Raising the number of paths from 100,000 to 10 million while keeping 10 time steps
* reduces the noise and leaves the discretisation bias unchanged
- reduces both noise and bias
- reduces the bias only
- has no effect on accuracy
> More paths converge to the *wrong* number more precisely. Bias falls only with smaller steps.
?num he4 mean reversion | sqrt(0.04+(0.09-0.04)*(1-exp(-3*0.5))/(3*0.5)) | 0.001
$v_0=0.09$, $\theta=0.04$, $\kappa=3$. What is the square root of the expected average variance over six months?
> $0.04+0.05\times\frac{1-e^{-1.5}}{1.5}=0.0659$, and the root is 25.7%.
?num he5 Feller condition | sqrt(2*1.5*0.05) | 0.002
For $\kappa=1.5$ and $\theta=0.05$, what is the largest $\xi$ that satisfies the Feller condition?
> $\xi^2\le2\kappa\theta=0.15$, so $\xi\le0.387$.
?expr he6 variance dynamics | v,k,m,T | m+(v-m)*exp(-k*T)
Give the expected variance $\E[v_T]$ with current value $v$, speed $k$ and long-run level $m$.
> The diffusion term has mean zero, so $\frac{\dd}{\dd t}\E v=\kappa(\theta-\E v)$.
?code he7 4 simulation | Debug: a biased Heston simulator
The simulated mean of $S_T$ should be 100 with zero rates. It is not. The code contains **two** errors, one of which affects only the smile. Find and correct both.
```starter
import numpy as np

def heston_paths(T, n, m, kappa, theta, xi, rho, v0, seed=0):
    """Terminal prices, S0 = 100, zero rates, full truncation."""
    rng = np.random.default_rng(seed); h = T/n
    x, v = np.zeros(m), np.full(m, v0)
    for _ in range(n):
        z1 = rng.standard_normal(m)
        z2 = rho*z1 + (1 - rho)*rng.standard_normal(m)
        p = np.maximum(v, 0)
        x += np.sqrt(p*h)*z1
        v += kappa*(theta - p)*h + xi*np.sqrt(p*h)*z2
    return 100*np.exp(x)
```
```tests
import numpy as np, filtration as fl
P = dict(kappa=2., theta=.06, xi=.6, rho=-.7, v0=.04)
def test_martingale():
    "The mean of S_T is 100"
    S = heston_paths(1., 100, 100000, **P); assert abs(S.mean()-100) < 4*S.std()/1e5**.5+.03, f"mean {S.mean():.3f}"
def test_noise():
    "The variance noise has unit variance: check the spread of the smile"
    S = heston_paths(1., 200, 100000, **P); 
    for K in (80., 120.):
        y = np.maximum(S-K, 0) if K > 100 else np.maximum(K-S, 0); r = fl.heston_call(100, K, 1., 0, **P) - (0 if K > 100 else 100-K); assert abs(y.mean()-r) < 4*y.std()/1e5**.5+.04, f"strike {K:.0f}: {y.mean():.3f}, expected {float(r):.3f}"
```
```sol
import numpy as np

def heston_paths(T, n, m, kappa, theta, xi, rho, v0, seed=0):
    rng = np.random.default_rng(seed); h = T/n
    x, v = np.zeros(m), np.full(m, v0)
    for _ in range(n):
        z1 = rng.standard_normal(m)
        z2 = rho*z1 + np.sqrt(1 - rho**2)*rng.standard_normal(m)   # keeps unit variance
        p = np.maximum(v, 0)
        x += -0.5*p*h + np.sqrt(p*h)*z1                            # Ito correction for the log price
        v += kappa*(theta - p)*h + xi*np.sqrt(p*h)*z2
    return 100*np.exp(x)
```
! Which drift does $\ln S$ have? And what is the variance of $\rho Z_1+(1-\rho)Z$?
?open he8 identification
You calibrate Heston each day for a month. $\kappa$ jumps between 1 and 8, $\xi$ between 0.5 and 1.6, and the fit is always good. Explain, and say how you would obtain stable hedges.
* Explains that $\kappa$ and $\xi$ compensate each other, especially if maturities span a narrow range
* Suggests fixing $\kappa$, or penalising changes from day to day
* Suggests adding instruments that separate them, such as long maturities or variance swaps
* Suggests examining the sensitivity of hedge ratios and not of parameters
* Mentions weights by bid-ask spread
> Curvature of the smile is roughly governed by $\xi^2/\kappa$ for maturities longer than $1/\kappa$, so a fast, wild variance and a slow, calm one look the same. The data choose between them by noise. Remedies: fix $\kappa$ at a value estimated from the term structure over a long history, penalise deviations from yesterday, or include maturities from one month to three years, which carry separate information about speed. Then measure what matters: how much delta and vega of the actual book change from day to day, and whether the hedged profit has a lower variance than with Black-Scholes. If hedges are stable, wandering parameters are a cosmetic problem.
?card
Write the Heston dynamics.
> $\dd S=rS\dd t+\sqrt vS\dd W^1$, $\dd v=\kappa(\theta-v)\dd t+\xi\sqrt v\dd W^2$, $\dd W^1\dd W^2=\rho\dd t$.
?card
Which Heston parameter does what to the smile?
> $v_0$ short-end level, $\theta$ long-end level, $\kappa$ speed between them, $\xi$ curvature, $\rho$ slope.
?card
Why is there a "price of volatility risk"?
> Variance is not traded, so hedging needs a second option, and no-arbitrage only fixes the ratio common to all options. That ratio must be calibrated.
?recall Derive the two-factor pricing argument
From memory: explain how to hedge an option when volatility is random and where the undetermined function comes from.
* Portfolio with the stock and a second option
* Removes $\dd v$ and $\dd S$ by choosing two hedge ratios
* Separates into a ratio that is equal for all options
* Interprets the common ratio as the risk-adjusted drift of variance, to be calibrated
> $\Pi=V-\Delta S-hU$ with $h=V_v/U_v$ and $\Delta=V_S-hU_S$ has no random term, so it earns $r$. Rearranging, $\frac{\mathcal LV+rSV_S-rV}{V_v}$ equals the same expression for $U$. Since $U$ is arbitrary, the ratio is a function of $(S,v,t)$ only: minus the drift of variance under $\Q$. It contains the market price of volatility risk, which the stock alone cannot reveal.
