---
title: Integration and numerical quadrature
mins: 80
sum: Every price is an integral of a payoff against a density. Change of variables, integration by parts, and how a computer adds up areas.
pre: calculus
out: Evaluate expectations by substitution and by completing the square; Derive the error of the trapezoid and Simpson rules; Choose a quadrature method that respects a payoff's kinks
read: mit1805 ~ The units on continuous random variables and expectation. | grzelak ~ The Fourier pricing lectures, where the ideas on fast quadrature become a pricing method.
---
## Problem | A price is an area

The price of a derivative is a discounted average: $V=e^{-rT}\int g(s)\,q(s)\,\dd s$, the payoff $g$ weighted by the density $q$. When both are simple you can do the integral on paper, and you get a formula such as Black-Scholes. When they are not, a computer adds up thin slices.

How many slices? A careless choice takes a million and still gives four digits. A good one takes twenty and gives ten. The difference is not computing power. It is knowing how the error behaves, and noticing that an option payoff has a corner exactly where you would least like one.

## Mathematics | Three tools for exact integrals

**The fundamental theorem.** If $F'=f$ then $\int_a^bf(x)\,\dd x=F(b)-F(a)$. Integration undoes differentiation.

**Substitution.** With $x=\phi(u)$, $\int f(x)\,\dd x=\int f(\phi(u))\,\phi'(u)\,\dd u$. The factor $\phi'$ measures how the change of variable stretches the axis. For densities this gives an important rule.

:::thm Density of a transformed variable
If $X$ has density $f_X$ and $Y=g(X)$ with $g$ strictly monotone and smooth, then
$$f_Y(y)=f_X\big(g^{-1}(y)\big)\,\Big|\frac{\dd}{\dd y}g^{-1}(y)\Big|.$$
:::

**Integration by parts.** $\int_a^bu\,v'\,\dd x=[uv]_a^b-\int_a^bu'v\,\dd x$. In finance it moves a derivative from one factor to another. For a non-negative variable it gives an identity that prices a whole family of claims:

$$\E[X]=\int_0^\infty\P(X>x)\,\dd x.$$

:::def Quadrature rule
A quadrature rule replaces an integral by a weighted sum, $\int_a^bf(x)\,\dd x\approx\sum_{i=0}^nw_if(x_i)$. Its **order** is the power $p$ in the error $C\,h^p$, where $h$ is the spacing.
:::

## Derivation | Two exact integrals and two error formulas

:::derive The Gaussian integral
-- Square it and use two dimensions
Let $I=\int_{-\infty}^\infty e^{-x^2/2}\,\dd x$. Then $I^2=\iint e^{-(x^2+y^2)/2}\,\dd x\,\dd y$.
-- Change to polar coordinates
$x^2+y^2=r^2$ and the area element is $r\,\dd r\,\dd\theta$. The extra $r$ is what makes the integral possible:
$$I^2=\int_0^{2\pi}\int_0^\infty e^{-r^2/2}\,r\,\dd r\,\dd\theta=2\pi\big[-e^{-r^2/2}\big]_0^\infty=2\pi.$$
-- Conclude
$I=\sqrt{2\pi}$. This is where the constant in the normal density comes from.
:::

:::derive The error of the trapezoid rule
-- Look at one slice
On $[0,h]$ the rule uses $\tfrac h2(f(0)+f(h))$. Expand around 0, with $f(h)=f+f'h+\tfrac12f''h^2+\dots$:
$$\tfrac h2(f(0)+f(h))=fh+\tfrac12f'h^2+\tfrac14f''h^3+\dots$$
-- Integrate the same expansion exactly
$$\int_0^hf\,\dd x=fh+\tfrac12f'h^2+\tfrac16f''h^3+\dots$$
-- Subtract
The error of one slice is $(\tfrac14-\tfrac16)f''h^3=\tfrac1{12}f''h^3$.
-- Add up the slices
There are $(b-a)/h$ of them, and $\sum f''h\approx\int f''=f'(b)-f'(a)$:
$$\text{error}\approx\frac{h^2}{12}\big(f'(b)-f'(a)\big).$$
Second order. And if $f'$ is the same at both ends, or zero at both, the leading error vanishes and the rule becomes far better than expected.
-- Cancel the leading term on purpose
Since $T(h)=I+ch^2+\dots$, the combination $\tfrac13(4T(h/2)-T(h))$ removes $ch^2$. The result is **Simpson's rule**, with weights $1,4,2,4,\dots,4,1$ times $h/3$ and error of order $h^4$.
:::

## Worked example | From two slices to seven digits

Compute $\Phi(1)-\Phi(0)=\int_0^1\varphi(x)\,\dd x=0.3413447$. With two slices the points are $0,\tfrac12,1$ and $\varphi=0.39894,\,0.35207,\,0.24197$.

- Trapezoid: $\tfrac12\big(\tfrac{0.39894}2+0.35207+\tfrac{0.24197}2\big)=0.33626$. Error $-0.0051$.
- Error predicted by the formula: $\tfrac{h^2}{12}(\varphi'(1)-\varphi'(0))=\tfrac{0.25}{12}(-0.24197)=-0.0050$. The formula predicts its own mistake.
- Simpson: $\tfrac{0.5}{3}(0.39894+4(0.35207)+0.24197)=0.34153$. Error $+0.00018$ from the same three evaluations.

| Slices | Trapezoid error | Simpson error |
|---|---|---|
| 2 | −5.1e−3 | 1.8e−4 |
| 4 | −1.3e−3 | 1.1e−5 |
| 8 | −3.2e−4 | 6.6e−7 |
| 16 | −7.9e−5 | 4.1e−8 |

Each doubling divides the first column by 4 and the second by 16.

## Experiment | Put a grid point on the kink

:::fig quad-kink

Slide the strike. The error of Simpson's rule jumps about, because a slice that contains the kink is treated as a parabola. When a grid point lands on the strike, the error drops by orders of magnitude.

## Python | An option price by adding slices

```python Pricing a call with 200 numbers
import numpy as np
import filtration as fl
S, K, T, r, sig = 100, 110, 1.0, 0.03, 0.2
phi = lambda z: np.exp(-z*z/2)/np.sqrt(2*np.pi)
m = (r - sig**2/2)*T; v = sig*np.sqrt(T)

def simpson(f, a, b, n):
    """n must be even."""
    x = np.linspace(a, b, n+1); w = np.ones(n+1); w[1:-1:2] = 4; w[2:-1:2] = 2
    return (b-a)/n/3 * (w*f(x)).sum()

payoff = lambda z: np.exp(-r*T)*np.maximum(S*np.exp(m + v*z) - K, 0)*phi(z)
z0 = (np.log(K/S) - m)/v                                  # where the payoff starts
exact = fl.bs_price(S, K, T, r, sig)
for n in (20, 40, 80, 160):
    naive = simpson(payoff, -8, 8, n)                     # ignores the kink
    split = simpson(payoff, z0, 8, n)                     # starts at the kink
    print(f"n={n:4d}  naive error {naive-exact:10.2e}   split error {split-exact:10.2e}")
```

```python The tail formula for an expectation
from scipy.integrate import quad
from scipy.stats import lognorm
X = lognorm(s=0.4, scale=np.exp(0.1))
direct = quad(lambda x: x*X.pdf(x), 0, np.inf)[0]
tail = quad(lambda x: X.sf(x), 0, np.inf)[0]              # E[X] = integral of P(X > x)
print(direct, tail, np.exp(0.1 + 0.08))
```

The second formula says that a call is a strip of digital options: $C(K)=e^{-rT}\int_K^\infty\Q(S_T>x)\,\dd x$.

## Validation | Measure the order

```python Observed order, smooth and kinked integrands
def order(f, a, b, exact, ns=(16, 32, 64, 128)):
    e = np.array([abs(simpson(f, a, b, n) - exact) for n in ns])
    return np.log2(e[:-1]/e[1:]).round(2)
print("smooth, phi on [0,1]  ", order(phi, 0, 1, 0.3413447460685429))
print("call, from the kink   ", order(payoff, z0, 8, exact))
print("call, kink inside grid", order(payoff, -8, 8, exact))
```

The first two settle at 4. The third jumps around. A formula with order 4 on paper delivers its order only if the integrand has four derivatives.

## Interpretation | What integration means for pricing

- **Linearity.** Integrals add, so the price of a portfolio is the sum of prices, and any payoff can be cut into simpler ones.
- **Prices depend on the whole density, but mostly where payoff times density is large.** Put your grid points there.
- **Dimension is the enemy.** With $n$ points per variable, a five-asset option needs $n^5$ evaluations. Beyond three or four dimensions simulation wins, because its error does not depend on dimension.

## Limits | Things that quietly go wrong

- **Truncation.** Cutting an infinite range at $\pm8$ standard deviations is harmless for a normal density. For a fat-tailed one it is not.
- **Oscillation.** Fourier integrands swing. The grid must resolve the swings.
- **Convergence is not proof.** Two grids that agree can both miss a narrow spike.

## Assessment

:::quiz integration

=== questions
?mc in1 1 quadrature error
Simpson's rule on an option payoff converges erratically when the strike lies between grid points because
* the payoff has no derivative at the strike, so the smoothness that the error formula needs is missing
- the density is not normalised on a finite range
- rounding errors accumulate near the strike
- option prices are expectations and not integrals
> The fourth-order error formula assumes four continuous derivatives. Splitting the integral at the kink restores them on each side.
?mc in2 1 change of variables
$X$ is standard normal and $Y=e^X$. Why does the density of $Y$ contain a factor $1/y$?
* Because the map stretches the axis, and probability must be conserved
- Because $Y$ cannot be negative
- Because the lognormal has a fatter tail
- Because the mean of $Y$ exceeds its median
> $f_Y(y)\,\dd y=f_X(x)\,\dd x$ and $\dd x=\dd y/y$.
?mc in3 1 dimension
A payoff depends on eight assets. Which method is the natural first choice?
* Monte Carlo, because its error rate does not depend on dimension
- Simpson's rule in each dimension, because its order is four
- The trapezoid rule, because its weights are simple
- Integration by parts, because it reduces dimension
> Twenty points per dimension means $20^8\approx2.6\times10^{10}$ evaluations. Monte Carlo's $1/\sqrt n$ is slow and dimension-free.
?num in4 integration by parts | 2 | 0.001
Compute $\int_0^\infty x^2e^{-x}\,\dd x$.
> By parts twice: $\int x^2e^{-x}=2\int xe^{-x}=2\int e^{-x}=2$.
?num in5 Simpson's rule | (1/6)*(1+4*exp(0.5)+exp(1)) | 0.0005
Approximate $\int_0^1e^x\,\dd x$ with Simpson's rule on two slices.
> $\tfrac{0.5}{3}(1+4e^{0.5}+e)=1.71886$, against the exact $1.71828$.
?expr in6 tail formula | l,K | exp(-l*K)/l
$X$ is exponential with $\P(X>x)=e^{-lx}$. Find $\E[(X-K)^+]$ for $K>0$, using $\int_K^\infty\P(X>x)\,\dd x$.
> $\int_K^\infty e^{-lx}\,\dd x=e^{-lK}/l$.
?code in7 3 quadrature | A pricer for any payoff
Write `price(payoff, S, T, r, sigma, kinks=(), n=400)`: the Black-Scholes value of a European claim paying `payoff(s)`. Integrate over the standard normal variable on [-8, 8] with Simpson's rule and split the range at the values of $z$ that correspond to the prices listed in `kinks`.
```starter
import numpy as np

def price(payoff, S, T, r, sigma, kinks=(), n=400):
    # your code here
    ...
```
```tests
import numpy as np, filtration as fl
def test_call():
    "A call, with the kink at the strike, to 1e-7"
    got = price(lambda s: np.maximum(s-110, 0), 100, 1, .03, .2, [110]); ex = fl.bs_price(100, 110, 1, .03, .2); assert got is not None and abs(got-ex) < 1e-7, f"got {got}, expected {ex:.8f}"
def test_bond():
    "A payoff of 1 is worth the discount factor"
    assert abs(price(lambda s: 0*s+1., 100, 2, .05, .3) - np.exp(-.1)) < 1e-10
def test_butterfly():
    "A butterfly with three kinks"
    f = lambda s: np.maximum(s-90,0)-2*np.maximum(s-100,0)+np.maximum(s-110,0); ex = sum(w*fl.bs_price(100,k,.5,.01,.25) for w,k in ((1,90),(-2,100),(1,110)))
    assert abs(price(f, 100, .5, .01, .25, [90,100,110]) - ex) < 1e-7
def test_forward():
    "The discounted stock is worth the stock"
    assert abs(price(lambda s: s, 100, 1, .03, .2) - 100) < 1e-7
```
```sol
import numpy as np

def price(payoff, S, T, r, sigma, kinks=(), n=400):
    m, v = (r - sigma**2/2)*T, sigma*np.sqrt(T)
    f = lambda z: payoff(S*np.exp(m + v*z)) * np.exp(-z*z/2) / np.sqrt(2*np.pi)
    cuts = [-8.0] + sorted((np.log(k/S) - m)/v for k in kinks) + [8.0]
    w = np.ones(n+1); w[1:-1:2] = 4; w[2:-1:2] = 2
    total = 0.0
    for a, b in zip(cuts[:-1], cuts[1:]):
        x = np.linspace(a, b, n+1)
        total += (b-a)/n/3 * (w*f(x)).sum()
    return np.exp(-r*T) * total
```
! The price $s$ corresponds to $z=(\ln(s/S)-m)/v$. Use that for the cut points and integrate each piece separately.
?open in8 method choice
You must price one product two million times a night. A colleague proposes 5,000-point trapezoid integration "to be safe". Suggest a better design and say how you would prove it good enough.
* Identifies the smooth regions and the kinks of the payoff
* Suggests a higher-order rule or Gaussian nodes with splits at the kinks
* Sets an accuracy target in money terms before choosing the number of points
* Validates against closed forms or a very fine grid over the whole range of inputs
* Tests extreme inputs such as short maturity and very low volatility
> Split at the kinks and use a high-order rule on each smooth piece. Often 20 to 60 points give eight digits, a hundred times faster. Set the tolerance first, for example 0.01 basis points of notional. Compare with a reference on a fine grid, over random inputs drawn from the whole nightly range and with extremes added: a one-day option, 3% volatility, deep strikes. Record the largest error and not only the average. Keep the slow version as an automated weekly check.
?card
What is the order of the trapezoid rule and of Simpson's rule, and what do they assume?
> Two and four. They assume that the integrand has two and four continuous derivatives inside each slice.
?card
Express $\E[X]$ for $X\ge0$ through tail probabilities. What does it say about calls?
> $\E[X]=\int_0^\infty\P(X>x)\,\dd x$. A call is a continuous strip of digital options with strikes above $K$.
?card
Density of $Y=g(X)$ for monotone $g$?
> $f_Y(y)=f_X(g^{-1}(y))\,|(g^{-1})'(y)|$.
?recall Derive the trapezoid error
From memory: derive the leading error of the trapezoid rule and show how Simpson's rule follows by extrapolation.
* Expands the rule and the exact integral on one slice in powers of $h$
* Finds $\tfrac1{12}f''h^3$ per slice
* Sums over slices to $\tfrac{h^2}{12}(f'(b)-f'(a))$
* Combines $T(h)$ and $T(h/2)$ as $(4T(h/2)-T(h))/3$ and says what order results
> On one slice the rule gives $fh+\tfrac12f'h^2+\tfrac14f''h^3$ and the integral $fh+\tfrac12f'h^2+\tfrac16f''h^3$. The difference is $\tfrac1{12}f''h^3$, which sums to $\tfrac{h^2}{12}(f'(b)-f'(a))$. Halving $h$ divides this by four, so $(4T(h/2)-T(h))/3$ cancels it and leaves an $h^4$ error.
