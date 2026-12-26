---
title: Exotic derivatives
mins: 90
sum: Digitals, barriers, Asians, lookbacks and what they really cost to hedge. Static replication, reflection and the danger of discontinuities.
pre: monte-carlo, american-trees, girsanov
out: Replicate digitals and European payoffs with vanilla options; Derive a barrier price by reflection; Judge which exotic risks a price does not show
read: grzelak ~ The lectures on exotic derivatives. | glasserman ~ The sections on barrier and Asian options, for efficient simulation.
---
## Problem | The option that cannot be hedged at the end

A client buys a digital call: it pays 1,000,000 if the index closes above 5,000 in three months, and nothing otherwise. Its value is easy, $e^{-rT}\Phi(d_2)$ times the payment. An hour before expiry the index stands at 4,999.80. A move of 0.20 is worth a million. To be hedged you would need thousands of times the usual number of futures, and must sell them all if the index falls by a point.

The formula was right. The *product* was dangerous. Exotic derivatives are the best teachers of the difference between a price and a hedge.

## Mathematics | A short catalogue

| Contract | Payoff | Depends on |
|---|---|---|
| Digital call | $\mathbf 1_{\{S_T>K\}}$ | the end point |
| Knock-out call | $(S_T-K)^+\mathbf 1_{\{\min S>B\}}$ | end point and minimum |
| Asian call | $\big(\tfrac1n\sum S_{t_i}-K\big)^+$ | the average |
| Lookback call | $S_T-\min S$ | end point and minimum |
| Basket or best-of | function of several prices | correlation |

:::thm Static replication (Breeden-Litzenberger, Carr-Madan)
Any twice differentiable payoff $g(S_T)$ is a portfolio of a bond, a forward and options of every strike:
$$g(S_T)=g(F)+g'(F)(S_T-F)+\int_0^Fg''(K)(K-S_T)^+\dd K+\int_F^\infty g''(K)(S_T-K)^+\dd K.$$
:::

So a European exotic has a price that does not depend on a model, only on the market prices of vanilla options. Path-dependent contracts have no such shield: two models that agree on all vanillas can disagree on a barrier option by a large margin.

## Derivation | Digital, barrier, geometric average

:::derive A digital is a very tight spread
-- Build a spread
Buy $\tfrac1\varepsilon$ calls with strike $K-\varepsilon$ and sell $\tfrac1\varepsilon$ with strike $K$. The payoff rises from 0 to 1 over a width $\varepsilon$.
-- Let $\varepsilon\to0$
$$D(K)=-\frac{\partial C}{\partial K}.$$
-- Differentiate with a smile
Market prices are $C(K)=C_{BS}(K,\sigma(K))$, so by the chain rule
$$D=e^{-rT}\Phi(d_2)-\text{vega}\cdot\frac{\dd\sigma}{\dd K}.$$
With a downward-sloping smile the second term is **positive**: the digital is worth more than Black-Scholes with the same volatility suggests. For a six-month index option this is often several percent of the payment.
-- Hedge conservatively
Dealers price the finite spread that lies above the digital. The width $\varepsilon$ is chosen so that the final position can be managed.
:::

:::derive A down-and-out call by reflection
-- Start without drift in the right variable
For Brownian motion, paths from $x$ that touch $b$ and end at $y>b$ are as numerous as paths that end at the mirror image $2b-y$. (This is the [[lesson-brownian-motion|reflection principle]].)
-- Correct for drift with a change of measure
$\ln S$ has drift $\nu=r-\tfrac12\sigma^2$. The [[lesson-girsanov|Girsanov]] weight turns the mirror image into a factor $(B/S)^{2\nu/\sigma^2}$.
-- Subtract the paths that touched
For $B\le K$,
$$C_{do}=C(S,K)-\Big(\frac BS\Big)^{2r/\sigma^2-1}C\Big(\frac{B^2}S,K\Big).$$
-- Check two limits
As $B\to0$ the second term vanishes. At $S=B$ the two terms are equal and the value is zero.
:::

:::derive The geometric average is lognormal
-- Take logarithms
$\ln G=\frac1n\sum\ln S_{t_i}$ is an average of jointly normal variables, hence normal.
-- Compute its variance
With $t_i=iT/n$, $\Var\ln G=\sigma^2T\,\dfrac{(n+1)(2n+1)}{6n^2}\to\tfrac13\sigma^2T$.
-- Use it twice
A geometric Asian option has a Black-Scholes-type formula. The arithmetic one does not, but the two payoffs have correlation above 0.99. The geometric option is a near-perfect [[lesson-monte-carlo|control variate]].
:::

## Worked example | The price of a slope

A six-month digital call pays 100 if $S_T>100$. $S=100$, $r=2\%$, at-the-money volatility 20%, and the smile slopes by $-0.10$ volatility points per point of strike, $\dd\sigma/\dd K=-0.001$.

- $d_1=\dfrac{(0.02+0.02)0.5}{0.2\sqrt{0.5}}=0.1414$, $d_2=0$, so $e^{-0.01}\Phi(0)=0.4950$: flat-smile value 49.50.
- Vega is $100\,\varphi(0.1414)\sqrt{0.5}=27.93$ per unit of volatility.
- Correction: $+27.93\times0.001=0.0279$ per unit payment, or 2.79.
- Price with smile: 52.29. A dealer who ignores the slope sells it 5% too cheap.

## Experiment | The barrier and the date

:::fig barrier-value

Move the spot towards the barrier with one week left. Value falls to zero over a very short distance and gamma changes sign.

## Python | Price them, then doubt them

```python Digital: formula, spread and smile
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
S, T, r = 100., .5, .02
smile = lambda K: .20 - .001*(np.asarray(K) - 100)
C = lambda K, s: fl.bs_price(S, K, T, r, s)
flat = (C(100-1e-3, .2) - C(100+1e-3, .2))/2e-3
skew = (C(100-1e-3, smile(100-1e-3)) - C(100+1e-3, smile(100+1e-3)))/2e-3
print(f"digital, flat smile {100*flat:.2f}   with smile {100*skew:.2f}")
for w in (5, 2, 1): print(f"  spread of width {w}: {100*(C(100-w, smile(100-w)) - C(100, .2))/w:.2f}")
```

```python Barrier: continuous formula against daily monitoring
def down_out(S, K, B, T, r, sig):
    return np.where(np.asarray(S) <= B, 0, fl.bs_price(S, K, T, r, sig) - (B/np.asarray(S))**(2*r/sig**2 - 1)*fl.bs_price(B*B/np.asarray(S), K, T, r, sig))
K, B, sig = 100, 90, .25; rng = np.random.default_rng(0)
def mc(n, m=100_000):
    x = np.zeros(m); low = np.zeros(m); dt = T/n
    for _ in range(n): x += (r - sig**2/2)*dt + sig*np.sqrt(dt)*rng.standard_normal(m); low = np.minimum(low, x)
    y = np.exp(-r*T)*np.maximum(S*np.exp(x) - K, 0)*(S*np.exp(low) > B); return y.mean(), 2*y.std()/m**.5
print("continuous barrier:", down_out(S, K, B, T, r, sig).round(4), "   no barrier:", round(C(100, sig), 4))
for n in (6, 26, 126):
    p, e = mc(n); shifted = down_out(S, K, B*np.exp(-.5826*sig*np.sqrt(T/n)), T, r, sig)
    print(f"{n:4d} dates: simulated {p:.4f} +- {e:.4f}   formula with shifted barrier {shifted:.4f}")
```

The constant 0.5826 comes from Broadie, Glasserman and Kou (1997). Moving the barrier outwards by $0.5826\,\sigma\sqrt{\Delta t}$ corrects the continuous formula for discrete dates almost perfectly.

```python Asian option with a near-perfect control
n, m = 50, 40_000; z = rng.standard_normal((m, n)); dt = T/n
P = S*np.exp(((r - sig**2/2)*dt + sig*np.sqrt(dt)*z).cumsum(1)); D = np.exp(-r*T)
A, G = D*np.maximum(P.mean(1) - K, 0), D*np.maximum(np.exp(np.log(P).mean(1)) - K, 0)
mu = np.log(S) + (r - sig**2/2)*T*(n+1)/(2*n); v2 = sig**2*T*(n+1)*(2*n+1)/(6*n*n)
from scipy.stats import norm
d2 = (mu - np.log(K))/v2**.5; exactG = D*(np.exp(mu + v2/2)*norm.cdf(d2 + v2**.5) - K*norm.cdf(d2))
b = np.cov(A, G)[0, 1]/G.var(); Y = A - b*(G - exactG)
print(f"plain {A.mean():.4f} +- {2*A.std()/m**.5:.4f}   with control {Y.mean():.5f} +- {2*Y.std()/m**.5:.5f}   correlation {np.corrcoef(A, G)[0,1]:.5f}")
```

## Validation | Relations that must hold

```python In-out parity, limits and replication
ki = fl.bs_price(S, K, T, r, sig) - down_out(S, K, B, T, r, sig)
print("knock-in is positive and below the vanilla:", 0 < ki < fl.bs_price(S, K, T, r, sig))
print("barrier far away gives the vanilla:", abs(down_out(S, K, 1e-6, T, r, sig) - fl.bs_price(S, K, T, r, sig)) < 1e-10)
s = np.linspace(91, 130, 5); h = .01; f = lambda x, t: down_out(x, K, B, t, r, sig)      # does the formula satisfy the PDE?
pde = -(f(s, T+1e-4) - f(s, T-1e-4))/2e-4 + .5*sig**2*s**2*(f(s+h, T)-2*f(s, T)+f(s-h, T))/h**2 + r*s*(f(s+h, T)-f(s-h, T))/(2*h) - r*f(s, T)
print("PDE residual:", np.abs(pde).max().round(6))
F = S*np.exp(r*T); ks = np.linspace(20, 400, 3801); dk = ks[1]-ks[0]                      # replicate the log contract
g2 = 1/ks**2; opt = np.where(ks < F, fl.bs_price(S, ks, T, r, sig, "put"), fl.bs_price(S, ks, T, r, sig))
print("variance from a strip of options:", (2*np.exp(r*T)*(g2*opt).sum()*dk/T)**.5, " true volatility", sig)
```

The last line is how the VIX works: a strip of options with weights $1/K^2$ replicates realised variance, without any model of volatility beyond continuity.

## Interpretation | What the buyer pays for

- **Cheaper means narrower.** A knock-out costs less because it fails in some states. Ask in which ones, and whether you would then still need protection.
- **Averages reduce volatility** to about $\sigma/\sqrt3$ and remove the incentive to push the closing price.
- **Discontinuities are paid for** by the party that has to hedge them.

## Limits | Model risk is largest here

- **Barriers depend on the path of volatility.** Local and stochastic volatility models fitted to the same smile can give knock-out prices that differ by 10 to 20%.
- **Correlation products** depend on a number with no liquid market.
- **Closing-price manipulation** and disputes over whether a barrier was touched are legal risks, and not mathematics.

## Assessment

:::quiz exotics

=== questions
?mc ex1 1 digitals
With a downward-sloping smile, a digital call compared with its flat-volatility value is worth
* more, because of the term $-\text{vega}\cdot\dd\sigma/\dd K$
- less, because low strikes have higher volatility
- the same, because it pays a fixed amount
- more or less, depending on the interest rate
> $D=-\dd C/\dd K$, and the total derivative includes the change of volatility with strike.
?mc ex2 1 barriers
Daily monitoring instead of continuous monitoring makes a knock-out option
* more valuable, because some crossings are missed
- less valuable, because the barrier is checked fewer times
- equal in value, if the barrier is far away or close
- more valuable only for puts
> A path that crosses and returns between dates survives.
?mc ex3 1 model dependence
Which contract can be priced without a model, given vanilla prices for all strikes at its maturity?
* A contract paying $S_T^2$
- A down-and-out call
- An Asian option
- A one-touch option
> $S_T^2$ depends only on the final price, so it is a portfolio of options with weights $g''(K)=2$.
?num ex4 digitals | (6.1-5.5)/2 | 0.002
Calls with strikes 99 and 101 cost 6.10 and 5.50. Estimate the value of a digital call paying 1 if $S_T>100$.
> $-\dd C/\dd K\approx(6.10-5.50)/2=0.30$.
?num ex5 averaging | 0.3/sqrt(3) | 0.001
A stock has volatility 30%. What is the effective annualised volatility of the logarithm of its continuous geometric average over one year?
> $\sigma/\sqrt3=17.3\%$.
?expr ex6 in-out parity | V,O | V-O
A vanilla option costs $V$ and the matching knock-out costs $O$. What does the knock-in cost (no rebates)?
> One of the two is always alive at the end, so together they are the vanilla.
?code ex7 3 static replication | Replicate a payoff with vanillas
Write `replicate(g, strikes, F)`. For a payoff `g` return `(bond, forward, w)`: the amount of a unit bond, the number of forwards struck at `F`, and weights `w` on out-of-the-money options at the equally spaced `strikes` (puts below `F`, calls above) so that the package approximates $g(S_T)$. Use central differences for the derivatives.
```starter
import numpy as np

def replicate(g, strikes, F):
    # your code here
    ...
```
```tests
import numpy as np
K = 1.05 + .1*np.arange(2990); F = 100.            # F lies midway between two strikes
def package(g, s): b, f, w = replicate(g, K, F); return b + f*(s-F) + (np.where(K < F, np.maximum(K-s, 0), np.maximum(s-K, 0))*w).sum()
def test_square():
    "Replicates the square"
    for s in (60., 100., 150.): assert abs(package(lambda x: x*x, s)-s*s) < 1.5, f"at {s}: {package(lambda x: x*x, s):.2f}, expected {s*s}"
def test_log():
    "Replicates the logarithm"
    for s in (70., 130.): assert abs(package(np.log, s)-np.log(s)) < 2e-3
def test_linear():
    "A linear payoff needs no options"
    b, f, w = replicate(lambda x: 3*x+2, K, F); assert abs(b-302) < 1e-6 and abs(f-3) < 1e-6 and np.abs(w).max() < 1e-5
```
```sol
import numpy as np

def replicate(g, strikes, F):
    K = np.asarray(strikes, float); dK = K[1] - K[0]; h = 1e-2
    bond, fwd = g(F), (g(F + h) - g(F - h)) / (2 * h)
    w = (g(K + h) - 2 * g(K) + g(K - h)) / h**2 * dK          # weight g''(K) dK on each strike
    return float(bond), float(fwd), w
```
! The formula has three parts: $g(F)$, $g'(F)$ and the density $g''(K)\,\dd K$ over strikes.
?open ex8 product review
A bank sells retail investors a note: 8% coupon a year for three years, but if the worst of three shares ever falls below 60% of its start, the investor receives that worst share in place of the capital. Explain which options the investor has sold, what drives the value, and what you would show the client.
* Identifies a short down-and-in put on the worst of three
* Says that value depends on volatility, skew and correlation, with the sign for the investor
* Explains that low correlation raises the chance that one share fails
* Shows scenario outcomes or probabilities under real-world assumptions, not only the coupon
* Mentions issuer credit risk and the bank's margin
> The coupon is the premium for a knock-in put on the worst performer, sold by the investor. It is worth more to the bank when volatility is high, when the skew is steep, and when correlation is *low*, because with three independent shares the chance that at least one falls 40% is much larger. The client sees 8% and thinks of the average share, but is exposed to the worst. Show the distribution of outcomes from simulation with a realistic premium and fat tails: the probability of loss, the average loss when it occurs, and the same investment in a deposit plus an index fund. Disclose the fair value against the issue price, and that the promise is only as good as the bank.
?card
Digital call price from call prices, and its smile correction.
> $D=-\partial C/\partial K=e^{-rT}\Phi(d_2)-\text{vega}\,\sigma'(K)$.
?card
State the static replication formula in words.
> A bond worth $g(F)$, $g'(F)$ forwards, and $g''(K)\,\dd K$ out-of-the-money options at each strike.
?card
Why are barrier options more model-dependent than digitals?
> Their value depends on the path. Models that agree on every final distribution can differ on the probability of touching the barrier.
?recall The digital and its smile term
From memory: derive the price of a digital call from call spreads and include the effect of a smile. State the sign for an equity index.
* Constructs the spread with $1/\varepsilon$ units
* Takes the limit to $-\partial C/\partial K$
* Applies the chain rule with $\sigma(K)$
* Concludes that a downward slope raises the value of the digital call
> $\frac1\varepsilon[C(K-\varepsilon)-C(K)]\to-\frac{\dd C}{\dd K}$. With $C(K)=C_{BS}(K,\sigma(K))$, $-\frac{\dd C}{\dd K}=e^{-rT}\Phi(d_2)-\text{vega}\,\sigma'(K)$. Equity index smiles slope down, $\sigma'<0$, so the correction is positive.
