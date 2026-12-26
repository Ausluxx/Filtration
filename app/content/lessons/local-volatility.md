---
title: Volatility surfaces and local volatility
mins: 100
sum: A surface that admits no arbitrage, and the unique diffusion that reproduces it. Dupire's formula, its beauty and its misbehaviour.
pre: implied-volatility, finite-difference
out: Check a surface for calendar and butterfly arbitrage; Derive and apply Dupire's formula; Explain why a perfect fit can still hedge badly
read: haugh-ct ~ The notes on local volatility and the volatility surface. | grzelak ~ The lecture on local volatility.
---
## Problem | Two hundred prices and one stock

An index has options for ten maturities and twenty strikes. Black-Scholes needs a different volatility for each of the 200 prices. But there is one index. It cannot have 200 volatilities at the same time.

Is there a single process that reproduces all 200 prices? In 1994 Bruno Dupire showed that the answer is yes, and that among diffusions driven only by price and time it is unique. His formula reads the volatility at every point directly from option prices. It fits today's market perfectly. The interesting question is why traders do not trust what it says about tomorrow.

## Mathematics | Surfaces without arbitrage

Write the surface in **total implied variance** $w(k,T)=\sigma_{imp}^2(k,T)\,T$ with log-moneyness $k=\ln(K/F_T)$. In these units arbitrage conditions are clean.

:::thm No static arbitrage
1. **Calendar:** $w(k,T)$ does not decrease with $T$ for fixed $k$.
2. **Butterfly:** the implied density is non-negative, which holds when
$$g(k)=\Big(1-\frac{k\,w'}{2w}\Big)^2-\frac{w'^2}4\Big(\frac1w+\frac14\Big)+\frac{w''}2\ge0.$$
3. **Wings:** $w$ grows at most linearly in $|k|$, with slope at most 2 (Lee's moment formula).
:::

:::def SVI
Gatheral's **stochastic volatility inspired** form for one maturity:
$$w(k)=a+b\Big(\rho(k-m)+\sqrt{(k-m)^2+s^2}\Big).$$
Five parameters with a clear meaning: level, slope of the wings, tilt, position and roundness of the vertex. Its wings are linear, as Lee's result requires.
:::

:::def Local volatility model
$$\frac{\dd S_t}{S_t}=(r-q)\,\dd t+\sigma_{loc}(S_t,t)\,\dd W_t.$$
Volatility is random only through the price itself. The market stays complete, and every claim can be hedged with the stock alone, *if the model is right*.
:::

## Derivation | Dupire's formula

:::derive From the density to local volatility
-- Write the forward equation for the density $p(s,T)$ of $S_T$ (take $r=q=0$)
Mass moves by diffusion only:
$$\frac{\partial p}{\partial T}=\frac12\frac{\partial^2}{\partial s^2}\big(\sigma_{loc}^2(s,T)\,s^2\,p\big).$$
This is the Fokker-Planck equation. It runs forwards, whereas the pricing equation runs backwards.
-- Differentiate the call price in maturity
$C(K,T)=\int(s-K)^+p\,\dd s$, so
$$\frac{\partial C}{\partial T}=\int(s-K)^+\,\frac12\frac{\partial^2}{\partial s^2}\big(\sigma^2s^2p\big)\,\dd s.$$
-- Integrate by parts twice
The second derivative of $(s-K)^+$ is a point mass at $K$. The boundary terms vanish:
$$\frac{\partial C}{\partial T}=\tfrac12\sigma_{loc}^2(K,T)\,K^2\,p(K,T).$$
-- Replace the density
By Breeden-Litzenberger $p(K,T)=\partial^2C/\partial K^2$. Therefore
$$\boxed{\ \sigma_{loc}^2(K,T)=\frac{\partial C/\partial T}{\tfrac12K^2\,\partial^2C/\partial K^2}\ }$$
-- Read it as trades
The numerator is a calendar spread and the denominator a butterfly. Local variance is the price of one divided by the price of the other: the market's expected variance *given* that the price is at $K$ at time $T$.
:::

:::derive In terms of implied variance
-- Insert Black-Scholes with $w(k,T)$ and simplify
$$\sigma_{loc}^2=\frac{\partial_Tw}{g(k)},$$
with $g$ from the butterfly condition. Both no-arbitrage conditions appear: a non-negative numerator and a positive denominator are exactly what makes local variance exist.
-- Look near the money
For a smile that is nearly linear in $k$, local volatility has about **twice the slope** of implied volatility. Implied volatility averages local volatility along the way from the spot to the strike.
:::

## Worked example | One point by hand

Call prices with $S=100$ and zero rates:

| | $K=95$ | $K=100$ | $K=105$ |
|---|---|---|---|
| $T=0.50$ | | 5.64 | |
| $T=0.55$ | 8.70 | 5.91 | 3.76 |
| $T=0.60$ | | 6.17 | |

- Calendar: $\partial_TC\approx(6.17-5.64)/0.10=5.30$.
- Butterfly: $\partial^2_KC\approx(8.70-2(5.91)+3.76)/25=0.0256$.
- $\sigma_{loc}^2=\dfrac{5.30}{0.5\times10{,}000\times0.0256}=0.0414$, so $\sigma_{loc}\approx20.3\%$.

Now suppose that the middle quote is wrong by 0.05: 5.96 and not 5.91. The butterfly becomes 0.0216 and local volatility 22.2%. An error of one bid-ask spread moves the result by two points. Dupire's formula differentiates market noise twice.

## Experiment | Implied against local

:::fig svi-local

Tilt the smile with $\rho$ and compare the slopes. Then make the wings steep until $g$ becomes negative: the density has a hole and local volatility ceases to exist.

## Python | From a surface to a process and back

```python An arbitrage-free surface, Dupire, and a repricing test
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
from scipy.linalg import solve_banded
def svi(k, a, b, rho, m, s): return a + b*(rho*(k-m) + np.sqrt((k-m)**2 + s*s))
def w(k, T):                                                      # total variance: grows with T at every k
    return T*svi(k, .022, .060*np.exp(-.35*T) + .02, -.62, .02, .18)
def g(k, T, h=1e-4):
    v, d1, d2 = w(k, T), (w(k+h, T)-w(k-h, T))/(2*h), (w(k+h, T)-2*w(k, T)+w(k-h, T))/h**2
    return (1 - k*d1/(2*v))**2 - d1**2/4*(1/v + .25) + d2/2
def local_var(k, T, h=1e-5): return (w(k, T+h) - w(k, np.maximum(T-h, 1e-8)))/(T + h - np.maximum(T-h, 1e-8))/g(k, T)
k = np.linspace(-.5, .4, 181)
print("smallest g:", min(g(k, T).min() for T in (.1, .5, 1, 2)).round(3), "  smallest dw/dT:", min((w(k, T+.01)-w(k, T)).min() for T in (.1, .5, 1, 2)).round(5))
for T in (.25, 1): plt.plot(k, 100*np.sqrt(w(k, T)/T), label=f"implied, {T} y"); plt.plot(k, 100*np.sqrt(local_var(k, T)), "--", label=f"local, {T} y")
plt.legend(); plt.xlabel("log-moneyness"); plt.title("Local volatility is steeper than implied, %");
```

```python Price with the local volatility on a grid (rates zero)
def lv_calls(T, m=600, n=400, width=1.6):
    """All strikes at once: the forward equation dC/dT = 1/2 lv(K,T) K^2 C_KK, starting from the payoff in K."""
    x = np.linspace(-width, width, m+1); dx = x[1]-x[0]; K = np.exp(x); C = np.maximum(1 - K, 0.); dt = T/n
    for i in range(n):
        th = 1.0 if i < 4 else .5; t = (i + .5)*dt
        lv = local_var(np.clip(x, -1.2, 1.2), t); a = .5*lv/dx**2; b = -.25*lv/dx               # K^2 C_KK = C_xx - C_x
        A = lambda c: (a[1:-1] - b[1:-1])*c[:-2] - 2*a[1:-1]*c[1:-1] + (a[1:-1] + b[1:-1])*c[2:]
        rhs = C.copy(); rhs[1:-1] += (1-th)*dt*A(C)
        ab = np.zeros((3, m+1)); ab[1] = 1; ab[1, 1:-1] += 2*th*dt*a[1:-1]; ab[0, 2:] = -th*dt*(a[1:-1]+b[1:-1]); ab[2, :-2] = -th*dt*(a[1:-1]-b[1:-1])
        C = solve_banded((1, 1), ab, rhs)
    return x, C
x, C = lv_calls(1.0)
for q in (-.3, -.15, 0, .15, .3):
    K = np.exp(q); c = np.interp(q, x, C); iv = fl.implied_vol(c, 1, K, 1.0, 0)
    print(f"k={q:5.2f}  target implied {np.sqrt(w(q, 1.)):.4%}   from local volatility {iv:.4%}")
```

The round trip closes to within a few hundredths of a point. One process reproduces the whole surface.

## Validation | Limits and noise

```python Flat surface, twice the slope, and noisy quotes
flat = lambda k, T: .04*T + 0*k; save = w; w = flat
print("flat surface gives local volatility", np.sqrt(local_var(np.array([-.3, 0, .3]), 1.)).round(6)); w = save
h = .01; imp = (np.sqrt(w(h, .02)/.02) - np.sqrt(w(-h, .02)/.02))/(2*h); loc = (np.sqrt(local_var(h, .02)) - np.sqrt(local_var(-h, .02)))/(2*h)
print("slope at the money, short maturity: implied", imp.round(4), " local", loc.round(4), " ratio", (loc/imp).round(2))
rng = np.random.default_rng(0); K = np.arange(80, 121, 2.5); P = lambda T: fl.bs_price(100, K, T, 0, np.sqrt(w(np.log(K/100), T)/T))
c0, c1, c2 = P(.95), P(1.), P(1.05); noisy = lambda c: np.round(c + rng.normal(0, .01, len(K)), 2)
for name, f in (("exact prices ", lambda c: c), ("1-cent noise ", noisy)):
    a, b, c = f(c0), f(c1), f(c2); lv = ((c - a)/.1)[1:-1]/(.5*K[1:-1]**2*(b[2:] - 2*b[1:-1] + b[:-2])/2.5**2); print(name, 100*np.sqrt(np.where(lv > 0, lv, np.nan)).round(4)[::3])
```

One cent of noise is enough to spoil the result. In practice you first fit a smooth arbitrage-free surface, such as SVI for each maturity, and differentiate that.

## Interpretation | A perfect fit and a wrong forecast

- **What local volatility says about the future.** As time passes, the model's smile flattens and moves *against* the spot: if the index rises, the model predicts that the smile shifts in the opposite direction to what is observed. Hagan and co-authors showed in 2002 that this makes its deltas wrong, sometimes worse than those of Black-Scholes.
- **So why use it?** It is consistent with all vanilla prices. For products that depend mainly on final distributions, such as many structured notes, this matters more than dynamics.
- **Practice** mixes local and stochastic volatility, and weighs them with the prices of barrier options.

## Limits | Handle with care

- **Extrapolation.** Outside quoted strikes the surface is an assumption, and local volatility there depends entirely on it.
- **Short maturities.** Local volatility must explode near today to create a short-dated skew.
- **Overfitting.** A model that fits everything explains nothing about change.

## Assessment

:::quiz local-volatility

=== questions
?mc lv1 1 no-arbitrage
Total implied variance at a fixed log-moneyness is 0.040 at six months and 0.036 at one year. This is
* a calendar arbitrage
- normal, because long-dated volatility is lower
- a butterfly arbitrage
- a sign of negative interest rates
> Implied volatility may fall with maturity (from 28.3% to 19%), but total variance must not.
?mc lv2 1 local volatility
Dupire's local variance at $(K,T)$ is best described as
* the expected instantaneous variance at $T$, given that the price is then at $K$
- the implied variance of the option with strike $K$ and maturity $T$
- the average variance between today and $T$
- the historical variance when the price was at $K$
> It is a conditional expectation under $\Q$. Any stochastic volatility model has a matching local volatility in this sense (Gyöngy's theorem).
?mc lv3 1 dynamics
Two models reproduce today's surface exactly. Their barrier prices differ because
* they imply different future smiles and different joint behaviour of price and volatility
- one of them must violate no-arbitrage
- they use different interest rates
- barrier options depend only on the final distribution
> Vanilla prices fix the distribution at each date, and not the path between dates.
?num lv4 Dupire | sqrt(4/(0.5*100**2*0.02)) | 0.002
At $K=100$ with zero rates, $\partial C/\partial T=4$ and $\partial^2C/\partial K^2=0.02$. What is the local volatility?
> $\sigma^2=4/(0.5\times10{,}000\times0.02)=0.04$, so 20%.
?num lv5 forward variance | sqrt((0.22**2*1-0.25**2*0.5)/0.5) | 0.001
At-the-money implied volatility is 25% for six months and 22% for one year. What volatility does the market imply between six months and one year?
> $\sqrt{(0.0484-0.03125)/0.5}=18.5\%$.
?expr lv6 butterflies | a,b,c,h | (a-2*b+c)/h^2
Calls with strikes $K-h,K,K+h$ cost $a,b,c$. Approximate $\partial^2C/\partial K^2$.
> The price of a butterfly, divided by $h^2$.
?code lv7 3 arbitrage checks | Scan a surface for arbitrage
Write `scan(K, T, C)` with zero rates: `C[i, j]` is the call price for maturity `T[i]` and equally spaced strike `K[j]`. Return `(calendar, butterfly)`: the number of adjacent maturity pairs, over all strikes, in which the price *falls* with maturity, and the number of interior strikes, over all maturities, at which the butterfly is negative. Ignore violations smaller than 1e-9.
```starter
import numpy as np

def scan(K, T, C):
    # your code here
    ...
```
```tests
import numpy as np, filtration as fl
K = np.arange(80., 121, 5); T = np.array([.25, .5, 1.]); C = np.array([fl.bs_price(100, K, t, 0, .2) for t in T])
def test_clean():
    "A Black-Scholes surface is clean"
    assert tuple(scan(K, T, C)) == (0, 0), scan(K, T, C)
def test_calendar():
    "Finds one calendar violation"
    X = C.copy(); X[1, 8] = X[0, 8] - .001; c, b = scan(K, T, X); assert c == 1, f"calendar {c}"
def test_butterfly():
    "Finds the bump and nothing else"
    X = C.copy(); X[2, 4] += 1.; c, b = scan(K, T, X); assert (c, b) == (0, 1), (c, b)
def test_types():
    "Returns integers"
    assert all(float(x).is_integer() for x in scan(K, T, C))
```
```sol
import numpy as np

def scan(K, T, C):
    C = np.asarray(C, float)
    calendar = (np.diff(C, axis=0) < -1e-9).sum()
    butterfly = (C[:, :-2] - 2 * C[:, 1:-1] + C[:, 2:] < -1e-9).sum()
    return int(calendar), int(butterfly)
```
! `np.diff` along the maturities, and a second difference along the strikes.
?open lv8 model governance
Your team wants to use local volatility for barrier options because "it fits the market perfectly". Write a memo with your concerns and a proposal.
* Explains that fitting vanillas does not determine barrier prices
* Describes the wrong smile dynamics and the consequence for deltas
* Proposes comparing with a stochastic volatility model calibrated to the same surface
* Proposes a reserve or limit based on the difference
* Proposes testing hedges on history, not only prices
> The vanilla surface fixes the distribution at each date and leaves the joint behaviour between dates open. A barrier depends on exactly that. Local volatility also moves the smile the wrong way when the spot moves, so its delta is biased. Proposal: calibrate a stochastic volatility model to the same surface, price the whole barrier book under both, and take the range as a measure of model uncertainty. Hold a reserve proportional to it and limit positions where it exceeds a set share of value. Then hedge a sample of past trades with each model and compare the variance of hedged profits. Use traded barrier quotes, where they exist, to choose the mix.
?card
State Dupire's formula for zero rates and read it as two trades.
> $\sigma_{loc}^2=\dfrac{C_T}{\frac12K^2C_{KK}}$: a calendar spread divided by a butterfly.
?card
Two static no-arbitrage conditions on a surface.
> Total variance does not decrease with maturity at fixed log-moneyness, and butterflies are non-negative.
?card
How do the slopes of local and implied volatility compare near the money?
> Local volatility is about twice as steep. Implied is an average along the way.
?recall Derive Dupire's formula
From memory: derive local volatility from call prices with zero rates, using the forward equation for the density.
* States the Fokker-Planck equation for a driftless diffusion
* Differentiates the call price in $T$ under the integral
* Integrates by parts twice, so that the payoff becomes a point mass
* Replaces the density by $C_{KK}$ and solves
> $p_T=\frac12(\sigma^2s^2p)_{ss}$. $C_T=\int(s-K)^+p_T\dd s=\frac12\int(s-K)^+(\sigma^2s^2p)_{ss}\dd s$. Two integrations by parts leave $\frac12\sigma^2(K,T)K^2p(K,T)$, since $((s-K)^+)''=\delta_K$. With $p=C_{KK}$, $\sigma^2=C_T/(\frac12K^2C_{KK})$.
