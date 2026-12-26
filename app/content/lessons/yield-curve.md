---
title: Spot rates, forward rates and the yield curve
mins: 95
sum: One rate for every maturity. Bootstrapping, implied forwards, what moves the curve, and why interpolation is a modelling decision.
pre: bonds, linear-algebra
out: Bootstrap a zero curve from par yields; Derive forward rates by no-arbitrage and interpret them; Judge an interpolation method by its forwards
read: mit18642 ~ The lectures on fixed income and on HJM. | rateslib ~ The curve-building guide, when you want swaps and several curves.
---
## Problem | One bond, thirty interest rates

A five-year bond pays in five different years. Discounting all payments at one yield is like charging every parcel the same price whatever the distance. On 24 December 2026 the US Treasury curve stood at 4.77% for one year and 5.43% for thirty. The market plainly has a different price for each distance.

The curve contains more than discount factors. If you know what money costs for one year and for two years, you also know the price *today* of borrowing for the second year. That is a forward rate. It cannot differ from what the curve implies without giving someone a free profit.

## Mathematics | Three views of one curve

:::def Discount factor, zero rate, forward rate
$D(T)$ is today's price of one unit at $T$.
The continuously compounded **zero rate** (spot rate): $z(T)=-\dfrac{\ln D(T)}T$.
The simple **forward rate** for $[T_1,T_2]$: $F=\dfrac{1}{T_2-T_1}\Big(\dfrac{D(T_1)}{D(T_2)}-1\Big)$.
The **instantaneous forward**: $f(T)=-\dfrac{\dd}{\dd T}\ln D(T)$.
:::

They carry the same information in different forms. From $\ln D(T)=-Tz(T)$,

$$f(T)=z(T)+T\,z'(T),\qquad z(T)=\frac1T\int_0^Tf(s)\,\dd s.$$

The zero rate is the *average* of the forwards up to $T$. So when zero rates rise with maturity, forwards lie above them, for the same reason that a rising average needs new marks above the average.

The **par yield** $c(T)$ is the coupon that makes a bond worth exactly 100. Official curves are usually published in this form, and must be unwrapped before use.

## Derivation | Bootstrapping and implied forwards

:::derive Unwrapping par yields
-- Write the definition for annual coupons
A par bond maturing at $n$ satisfies $1=c_n\sum_{k=1}^nD_k+D_n$.
-- Isolate the unknown
If $D_1,\dots,D_{n-1}$ are known,
$$D_n=\frac{1-c_n\sum_{k<n}D_k}{1+c_n}.$$
-- Start and repeat
$D_1=1/(1+c_1)$, then $D_2$, and so on. This is [[lesson-linear-algebra|forward substitution]] in a triangular system.
:::

:::derive The forward rate by replication
-- Build a loan for the future
Sell $D(T_1)/D(T_2)$ zero-coupon bonds maturing at $T_2$. This raises exactly $D(T_1)$.
-- Buy one bond maturing at $T_1$
It costs $D(T_1)$. The total cost today is zero.
-- Read the cash flows
You receive 1 at $T_1$ and pay $D(T_1)/D(T_2)$ at $T_2$. You have borrowed 1 from $T_1$ to $T_2$, with today's rate locked in:
$$1+F\,(T_2-T_1)=\frac{D(T_1)}{D(T_2)}.$$
-- Conclude
Any other quoted forward rate allows a riskless profit between the quote and this package.
:::

:::derive Is the forward a forecast?
-- Compare two strategies for two years
Buy the two-year bond, or roll one-year bonds. The first locks in the forward $F$ for the second year. The second earns the unknown future rate $R$.
-- Suppose that investors are risk-neutral and rates are not correlated with anything
Then $F\approx\E[R]$, the **expectations hypothesis**.
-- Add compensation
If investors want a reward for holding long bonds, $F=\E[R]+\text{term premium}$. The two parts cannot be read off the curve separately. Empirically, forwards have been poor forecasts of future short rates.
:::

## Worked example | From par yields to forwards

Annual par yields for one to five years: 4.00%, 4.30%, 4.55%, 4.70%, 4.80%.

- $D_1=1/1.04=0.961538$.
- $D_2=(1-0.043\times0.961538)/1.043=0.919131$.
- $D_3=(1-0.0455\times1.880670)/1.0455=0.874634$.
- Continuing, $D_4=0.831424$ and $D_5=0.789921$.

| Year | Par yield | Zero rate (annual) | One-year forward |
|---|---|---|---|
| 1 | 4.00% | 4.000% | 4.000% |
| 2 | 4.30% | 4.306% | 4.614% |
| 3 | 4.55% | 4.566% | 5.088% |
| 4 | 4.70% | 4.724% | 5.197% |
| 5 | 4.80% | 4.829% | 5.254% |

The forward for year two: $0.961538/0.919131-1=4.614\%$. With an upward-sloping curve, par lies below zero and zero below forward.

## Experiment | Three curves from one

:::fig curve-three

Give the curve a hump and look at the forwards. They react about $T$ times as strongly as the zero rate, because of the term $Tz'(T)$. Forwards are the microscope for a curve.

## Python | Build, interpolate, inspect

```python Bootstrap and forwards
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
par = np.array([.04, .043, .0455, .047, .048])
D = np.zeros(5)
for n, c in enumerate(par): D[n] = (1 - c*D[:n].sum())/(1 + c)
t = np.arange(1, 6)
zero = D**(-1/t) - 1
fwd = np.r_[1/D[0] - 1, D[:-1]/D[1:] - 1]
for k in range(5): print(t[k], f"D {D[k]:.6f}  zero {zero[k]:.3%}  forward {fwd[k]:.3%}")
```

```python Same points, three interpolations, three sets of forwards
from scipy.interpolate import CubicSpline, PchipInterpolator
T = np.array([1/12, .25, .5, 1, 2, 3, 5, 7, 10, 20, 30])
z = np.array([4.30, 4.38, 4.45, 4.55, 4.40, 4.38, 4.45, 4.58, 4.75, 5.15, 5.05])/100    # a curve with a dip
x = np.linspace(T[0], 30, 2000)
methods = {"linear in zero rate": np.interp(x, T, z)*x,
           "linear in log discount": np.interp(x, T, z*T),
           "monotone cubic": PchipInterpolator(T, z*T)(x)}
fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.5))
for name, zt in methods.items():
    ax[0].plot(x, 100*zt/x, label=name); ax[1].plot(x, 100*np.gradient(zt, x), label=name)
    print(f"{name:24s} forward range {100*np.gradient(zt, x).min():.2f}% to {100*np.gradient(zt, x).max():.2f}%")
ax[0].plot(T, 100*z, "ko", ms=4); ax[0].set_title("Zero rates, %"); ax[1].set_title("Instantaneous forwards, %"); ax[0].legend();
```

The zero curves look the same. The forwards do not. Linear interpolation of zero rates gives forwards that jump at each node, and any product that depends on a forward rate inherits those jumps.

## Validation | A curve must return its own inputs

```python Reprice, check positivity, compare with the library
reprice = [par[n]*D[:n+1].sum() + D[n] for n in range(5)]
print("par bonds reprice to 1:", np.round(reprice, 12))
print("discount factors fall :", bool((np.diff(np.r_[1, D]) < 0).all()))
tt, DD, zz = fl.bootstrap_par([1, 2, 3, 4, 5], par, 1)
print("library agrees        :", np.abs(DD - D).max())
print("average of forwards   :", np.allclose(np.cumsum(np.log1p(fwd))/t, np.log1p(zero)))
flat = fl.bootstrap_par([1, 5], [.05, .05], 1)
print("flat par = flat zero  :", np.ptp(np.exp(flat[2]) - 1) < 1e-12)
```

## Interpretation | Reading a curve

- **Level, slope, curvature.** These three movements explain nearly all changes of government curves. They are the first three principal components.
- **An inverted curve** has forwards below today's short rate. The market prices cuts, a negative term premium, or both.
- **Riding the curve.** If the curve is steep and stays put, a five-year bond becomes a four-year bond with a lower yield and gains in price. You are paid for the risk that the curve does not stay put.

## Limits | One curve is no longer enough

- **Credit and collateral.** Since 2008, discounting and forecasting use different curves. Swaps are discounted at overnight rates.
- **Missing maturities.** Between twenty and thirty years there may be one liquid bond. The interpolation is then an opinion.
- **Liquidity.** Recently issued bonds trade at lower yields than old ones with the same cash flows.

## Assessment

:::quiz yield-curve

=== questions
?mc yc1 1 forward rates
Zero rates rise with maturity. Forward rates are then
* above the zero rates, because the zero rate is an average of forwards
- below the zero rates, because forwards are discounted
- equal to the zero rates at every maturity
- unrelated, because forwards depend on expectations
> $f(T)=z(T)+Tz'(T)>z(T)$ when $z'>0$.
?mc yc2 1 expectations hypothesis
The one-year rate is 4% and the one-year forward for next year is 5%. The safest statement is that
* today you can lock in 5% for next year
- the market expects a rate of 5% next year
- rates will rise by one point
- the term premium is one point
> Only the lock-in follows from no-arbitrage. The gap mixes expectations and a term premium.
?mc yc3 1 interpolation
Two curves pass through the same zero rates and give very different forwards. The reason is that
* forwards depend on the slope of the curve, which interpolation determines
- one of them must contain an arbitrage
- forwards are not determined by no-arbitrage
- one of them uses the wrong discount factors at the nodes
> $f=z+Tz'$. Between nodes, the slope is a modelling choice.
?num yc4 bootstrapping | (1-0.05*(1/1.04))/1.05 | 0.0002
Annual par yields are 4% for one year and 5% for two years. What is the two-year discount factor?
> $D_1=0.96154$, $D_2=(1-0.05\times0.96154)/1.05=0.90659$.
?num yc5 forward rates | 1.05**2/1.04-1 | 0.0002
The one-year zero rate is 4% and the two-year zero rate is 5%, both annual. What is the forward rate for the second year, as a decimal?
> $1.05^2/1.04-1=0.0601$.
?expr yc6 instantaneous forwards | a,b,T | a+2*b*T
The zero curve is $z(T)=a+bT$. Find the instantaneous forward rate $f(T)$.
> $f=z+Tz'=a+bT+bT$.
?code yc7 3 bootstrapping | A bootstrap with semi-annual coupons
Write `bootstrap(par, freq=2)`: `par[i]` is the par yield for maturity `(i+1)/freq` years, with coupons paid `freq` times a year. Return `(D, z)`: discount factors and continuously compounded zero rates.
```starter
import numpy as np

def bootstrap(par, freq=2):
    # your code here
    ...
```
```tests
import numpy as np, filtration as fl
def test_reprice():
    "Every par bond is worth one"
    p = np.array([.03, .032, .035, .036, .04, .041]); D, z = bootstrap(p); assert all(abs(p[n]/2*D[:n+1].sum()+D[n]-1) < 1e-12 for n in range(6))
def test_library():
    "Agrees with the library"
    p = np.linspace(.02, .05, 20); D, z = bootstrap(p); t, d, zz = fl.bootstrap_par((np.arange(20)+1)/2, p); assert np.allclose(D, d) and np.allclose(z, zz)
def test_annual():
    "Works for annual coupons"
    D, z = bootstrap([.04, .043, .0455], freq=1); assert np.allclose(D, [.96153846, .9191312, .8746337])
def test_negative():
    "Negative yields give discount factors above one"
    D, z = bootstrap([-.005, -.004]); assert D[0] > 1 and z[0] < 0
```
```sol
import numpy as np

def bootstrap(par, freq=2):
    c = np.asarray(par, float) / freq
    D = np.zeros(len(c))
    for n in range(len(c)):
        D[n] = (1 - c[n] * D[:n].sum()) / (1 + c[n])
    t = np.arange(1, len(c) + 1) / freq
    return D, -np.log(D) / t
```
! The coupon per period is `par/freq`. Otherwise the recursion is the annual one.
?open yc8 curve interpretation
The curve is inverted: 5.2% at three months, 4.1% at ten years. A newspaper writes "the bond market predicts a recession". Write a careful paragraph that explains what the curve does and does not say.
* States what is locked in: forwards below today's short rate
* Separates expected rate cuts from the term premium
* Notes that cuts may follow lower inflation and not only recession
* Mentions the historical association and its small number of observations
* Says what further evidence would help
> The curve says that one can lock in future short rates below today's. That can reflect expected cuts, a low or negative term premium because long bonds are wanted as a hedge or by regulation, or both. Expected cuts themselves can follow from falling inflation in a healthy economy. In the United States inversions have preceded most recessions since the 1960s, but that is fewer than ten episodes with long and variable delays. Surveys of rate expectations and estimates of the term premium help to separate the explanations.
?card
Define zero rate and instantaneous forward through $D(T)$, and relate them.
> $z=-\ln D/T$, $f=-(\ln D)'$, $f=z+Tz'$. The zero rate is the average of the forwards.
?card
Bootstrap step for annual par yields.
> $D_n=(1-c_n\sum_{k<n}D_k)/(1+c_n)$.
?card
Replicate a forward loan from $T_1$ to $T_2$.
> Buy one $T_1$ zero and sell $D(T_1)/D(T_2)$ zeros maturing at $T_2$: zero cost today, 1 in at $T_1$, $D(T_1)/D(T_2)$ out at $T_2$.
?recall Forward rates by replication
From memory: construct a zero-cost portfolio that locks in a loan from $T_1$ to $T_2$, derive the forward rate, and say what a different quote would allow.
* Buys one bond maturing at $T_1$ and sells the right number maturing at $T_2$
* Shows zero cost today
* Reads off $1+F(T_2-T_1)=D(T_1)/D(T_2)$
* Describes the arbitrage if a quoted rate is higher or lower
> Sell $D(T_1)/D(T_2)$ zeros of maturity $T_2$ and use the proceeds $D(T_1)$ to buy one zero of maturity $T_1$. You receive 1 at $T_1$ and pay $D(T_1)/D(T_2)$ at $T_2$. If a bank lends forward at a higher rate, lend to its clients at that rate and fund yourself with the package. If lower, borrow from the bank and lend through the package.
