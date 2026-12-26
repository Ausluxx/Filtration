---
title: Numbers in a computer and root finding
mins: 85
sum: Why 0.1 + 0.2 is not 0.3, how much accuracy a formula loses, and how to invert a price for a yield or a volatility without ever failing.
pre: calculus
out: Predict rounding and truncation errors and balance them; Rewrite formulas that lose digits; Implement bisection, Newton and a safeguarded hybrid
read: quantecon ~ The lectures on root finding and optimisation in Python. | quantlib ~ Look at how a production library wraps its solvers, after you have written your own.
---
## Problem | A smaller step made it worse

You estimate an option's delta by bumping the price: $(V(S+h)-V(S))/h$. With $h=0.01$ the error is visible. You make $h$ smaller and the error falls, as calculus promises. At $h=10^{-11}$ the answer is worse than where you began.

Two errors are fighting. **Truncation** comes from stopping a limit early and shrinks with $h$. **Rounding** comes from storing numbers with 16 digits and grows as $h$ shrinks. Every numerical method in this course lives between them. This lesson shows where the balance is and how to solve equations such as "which volatility gives this price?" reliably.

## Mathematics | Floating-point numbers and conditioning

A double-precision number has the form $\pm m\times2^e$ with 53 binary digits. The gap between 1 and the next number is $\varepsilon=2^{-52}\approx2.2\times10^{-16}$. So every stored result carries a relative error of up to about $10^{-16}$.

Most decimals cannot be stored exactly, just as $\tfrac13$ cannot be written in decimal. In Python `0.1 + 0.2 - 0.3` gives `5.55e-17`. Never test floating-point numbers for equality.

:::def Cancellation
Subtracting two nearly equal numbers keeps the absolute error and removes most of the size, so the *relative* error explodes. If two numbers agree in 10 of 16 digits, their difference has about 6 correct digits.
:::

:::def Conditioning and stability
A **problem** is ill-conditioned if small changes of the input change the exact answer a lot. An **algorithm** is unstable if it adds large errors of its own. A bad result can come from either, and only the second can be cured by better code.
:::

For root finding, the condition is a slope. If $f(x)=0$ and $f$ is known with error $\delta$, then $x$ is known with error about $\delta/|f'(x)|$. An implied volatility divides the price error by vega. Deep out of the money vega is tiny, and a perfectly good price implies a nearly arbitrary volatility.

## Derivation | The best step, and Newton's method

:::derive The optimal bump size
-- Write both errors of a central difference
$$\frac{f(x+h)-f(x-h)}{2h}-f'(x)\approx\underbrace{\tfrac{h^2}6f'''}_{\text{truncation}}+\underbrace{\frac{\varepsilon|f|}{h}}_{\text{rounding}}.$$
-- Minimise the sum
Setting the derivative in $h$ to zero gives $h^3\sim3\varepsilon|f|/|f'''|$, so $h\sim\varepsilon^{1/3}\approx6\times10^{-6}$ times the scale of $x$.
-- Read off the accuracy
The best error is of order $\varepsilon^{2/3}\approx10^{-11}$. For a forward difference, truncation is $\tfrac h2f''$, the best $h$ is about $\varepsilon^{1/2}\approx10^{-8}$, and the best error only $10^{-8}$. Central differences deserve the extra evaluation.
-- Second derivatives are worse
$(f(x+h)-2f(x)+f(x-h))/h^2$ divides the rounding error by $h^2$. The best $h$ is near $\varepsilon^{1/4}\approx10^{-4}$, and gamma by bumping has at most about eight good digits.
:::

:::derive Newton's method converges quadratically
-- Linearise
Near a guess $x_n$, $0=f(x)\approx f(x_n)+f'(x_n)(x-x_n)$. Solve for $x$:
$$x_{n+1}=x_n-\frac{f(x_n)}{f'(x_n)}.$$
-- Expand around the root
Let $e_n=x_n-x^*$. By Taylor, $0=f(x^*)=f(x_n)-f'(x_n)e_n+\tfrac12f''(\xi)e_n^2$.
-- Divide by $f'(x_n)$
$$e_{n+1}=e_n-\frac{f(x_n)}{f'(x_n)}=\frac{f''(\xi)}{2f'(x_n)}\,e_n^2.$$
The number of correct digits doubles at every step, *if* you start close enough and the slope is not small.
-- Compare with bisection
Bisection halves an interval that is known to contain the root. It gains one binary digit per step, about 50 steps for full precision, and cannot fail. Good software combines the two.
:::

## Worked example | Implied volatility in three steps

A six-month call with strike 105 on a stock at 100, rate 3%, trades at 6.00. Start Newton at $\sigma_0=0.30$.

| Step | $\sigma$ | Price error |
|---|---|---|
| 0 | 0.3000000000 | 9.8e−1 |
| 1 | 0.2651350346 | 1.0e−3 |
| 2 | 0.2650987226 | 1.7e−9 |
| 3 | 0.2650987225 | −7.1e−15 |

The errors go $10^0,10^{-3},10^{-9},10^{-15}$: the exponent roughly doubles until rounding stops it. This works so well because the price is almost linear in volatility near the money.

## Experiment | Two errors, one valley

:::fig step-valley

The left branch is rounding and the right branch truncation. Switch between the methods and find the best step for each.

## Python | Methods that lose digits, and methods that do not

```python Cancellation, and two cures
import numpy as np
x = 1e-8
print("1-cos(x) over x^2, directly :", (1 - np.cos(x))/x**2)
print("the same by 2 sin^2(x/2)    :", 2*np.sin(x/2)**2/x**2, "  (true value 0.5)")
r = 1e-12
print("exp(r)-1, directly          :", np.exp(r) - 1, "   np.expm1:", np.expm1(r))

big = np.array([1e16, 1.0, -1e16])
print("sum in two orders           :", big[0]+big[1]+big[2], big[0]+big[2]+big[1])
```

```python A root finder that cannot fail
def solve(f, lo, hi, df=None, tol=1e-12, itmax=200):
    """Newton inside a bracket: take the Newton step if it stays inside, otherwise bisect."""
    flo, fhi = f(lo), f(hi)
    if flo*fhi > 0: raise ValueError("no sign change: the root is not bracketed")
    x = .5*(lo+hi)
    for k in range(1, itmax+1):
        fx = f(x)
        if fx == 0: return x, k
        if flo*fx < 0: hi = x
        else: lo, flo = x, fx
        d = df(x) if df else 0.0
        new = x - fx/d if d else np.inf
        if not lo < new < hi: new = .5*(lo+hi)
        if abs(new - x) < tol: return new, k
        x = new
    return x, itmax

import filtration as fl
S, T, r = 100, .5, .03
for K, sig in ((105, .265), (180, .30), (60, .45)):
    kind = "call" if K > S else "put"
    p = fl.bs_price(S, K, T, r, sig, kind)
    f = lambda s: fl.bs_price(S, K, T, r, s, kind) - p
    v, n = solve(f, 1e-4, 5, lambda s: fl.bs_greeks(S, K, T, r, s, kind)["vega"])
    print(f"K={K:4d} price {p:9.6f}  implied {v:.10f}  true {sig}  steps {n}")
```

## Validation | Stress the solver

```python Random tests and an honest accuracy limit
rng = np.random.default_rng(0); worst = 0; most = 0
for _ in range(2000):
    K, T, sig = rng.uniform(60, 160), rng.uniform(.02, 3), rng.uniform(.08, .9)
    kind = "call" if K > 100 else "put"
    p, vega = fl.bs_price(100, K, T, r, sig, kind), fl.bs_greeks(100, K, T, r, sig, kind)["vega"]
    if vega < 1e-4: continue
    v, n = solve(lambda s: fl.bs_price(100, K, T, r, s, kind) - p, 1e-4, 5, lambda s: fl.bs_greeks(100, K, T, r, s, kind)["vega"])
    worst = max(worst, abs(v - sig)); most = max(most, n)
print("largest error", worst, " most steps", most)
K, sig = 200, .15                                  # a hopeless case
p = fl.bs_price(100, K, .1, r, sig); vega = fl.bs_greeks(100, K, .1, r, sig)["vega"]
print("deep out of the money: price", p, " vega", vega, " volatility error from one cent of price:", .01/max(vega, 1e-300))
```

In the last case the solver is not at fault. A one-cent rounding of the quoted price corresponds to an absurd range of volatilities. The problem is ill-conditioned, and the right response is not to compute that implied volatility at all.

## Interpretation | What to carry into every project

- **Know your floor.** A bumped delta has 8 to 11 good digits, and a bumped gamma 6 to 8. A test that demands more will fail for the wrong reason.
- **Rearrange before you refine.** Put-call parity replaces a deep in-the-money price, large and insensitive, by an out-of-the-money one, small and informative.
- **Bracket first, then accelerate.** A yield solver that fails once a year fails on the day you need it.

## Limits | Beyond the simple picture

- **Simulation noise is much larger than rounding.** Bumping a Monte Carlo price needs common random numbers and a much larger step.
- **Newton in many dimensions** needs a Jacobian and a line search, and can converge to a point that is not a solution.
- **Accuracy is not correctness.** Sixteen digits of the wrong model are still wrong.

## Assessment

:::quiz numerical

=== questions
?mc nu1 1 finite differences
You halve an already very small bump and the error of a finite-difference delta doubles. The dominant error is
* rounding, which grows like $1/h$
- truncation, which shrinks like $h^2$
- a mistake in the pricing formula
- the convexity of the option
> Truncation error would have fallen. An error that doubles when $h$ halves is proportional to $1/h$.
?mc nu2 1 conditioning
A deep out-of-the-money option gives an implied volatility that jumps from 40% to 55% when the quote moves by one tick. The main reason is that
* vega is tiny, so the inverse problem is ill-conditioned
- Newton's method has not converged
- the quote violates put-call parity
- floating-point numbers have only 16 digits
> The error in volatility is the price error divided by vega. No solver can repair that.
?mc nu3 1 root finding
Which statement about bisection is true?
* It always converges if the function is continuous and changes sign on the interval
- It converges faster than Newton's method near the root
- It needs the derivative of the function
- It may leave the initial interval
> It halves the bracket each time: slow, certain, and derivative-free.
?num nu4 bisection | ceil(log(4.99/1e-6)/log(2)) | 0.5
How many bisection steps shrink the interval [0.01, 5] to a width below $10^{-6}$?
> $4.99/2^n<10^{-6}$ gives $n>\log_2(4.99\times10^6)=22.25$, so 23 steps.
?num nu5 Newton's method | 1.5-(1.5**2-2)/(2*1.5) | 0.0005
Apply one Newton step to $f(x)=x^2-2$ from $x_0=1.5$.
> $1.5-0.25/3=1.41667$. The next step gives 1.414216, already correct to five decimals.
?expr nu6 Newton's method | x,a | (x+a/x)/2
Write the Newton iteration for $f(x)=x^2-a$ as a single expression for the next value.
> $x-\frac{x^2-a}{2x}=\tfrac12(x+a/x)$. This is the ancient method for square roots.
?code nu7 4 root finding | Debug: a yield solver that sometimes explodes
This Newton solver finds the yield of a bond. It works for ordinary bonds and returns nonsense for a 30-year zero-coupon bond at a low price. Make it reliable for every price between 0.5 and 300, without changing its interface.
```starter
import numpy as np

def bond_yield(price, coupon, years):
    """Annual coupon, face 100, annually compounded yield."""
    t = np.arange(1, years + 1); cf = np.full(years, 100*coupon); cf[-1] += 100
    y = 0.05
    for _ in range(50):
        pv = (cf * (1 + y)**-t).sum() - price
        dpv = (-t * cf * (1 + y)**(-t - 1)).sum()
        y = y - pv / dpv
    return y
```
```tests
import numpy as np
def P(y, c, n): t = np.arange(1, n+1); cf = np.full(n, 100*c); cf[-1] += 100; return (cf*(1+y)**-t).sum()
def test_ordinary():
    "An ordinary bond"
    assert abs(bond_yield(P(.07, .05, 10), .05, 10) - .07) < 1e-9
def test_cheap_zero():
    "A 30-year zero at a price of 1"
    y = bond_yield(1., 0, 30); assert np.isfinite(y) and abs(P(y, 0, 30) - 1) < 1e-8, f"got {y}"
def test_many():
    "Every combination of coupon, maturity and price"
    for c in (0, .02, .1):
        for n in (1, 5, 30):
            for p in (.5, 20, 100, 300):
                y = bond_yield(p, c, n); assert np.isfinite(y) and abs(P(y, c, n) - p) < 1e-6, f"coupon {c}, {n} years, price {p}: got {y}"
```
```sol
import numpy as np

def bond_yield(price, coupon, years):
    t = np.arange(1, years + 1); cf = np.full(years, 100*coupon); cf[-1] += 100
    f = lambda y: (cf * (1 + y)**-t).sum() - price
    lo, hi = -0.9, 1.0
    while f(hi) > 0: hi *= 2                      # the price falls as the yield rises: widen until bracketed
    y = 0.05
    for _ in range(300):
        v = f(y)
        if v > 0: lo = y
        else: hi = y
        new = y - v / (-t * cf * (1 + y)**(-t - 1)).sum()
        if not lo < new < hi: new = .5*(lo + hi)  # Newton left the bracket: bisect
        if abs(new - y) < 1e-14: break
        y = new
    return new
```
! Keep an interval that must contain the yield. Use the Newton step only when it lands inside.
?open nu8 testing numerical code
A test compares a finite-difference gamma with the closed form and requires agreement to $10^{-10}$. It fails. A colleague raises the tolerance to $10^{-2}$ and it passes. Criticise both choices and propose a proper test.
* Explains that the rounding error of a second difference limits accuracy to roughly $10^{-6}$ to $10^{-8}$
* Says that $10^{-2}$ would let real errors pass
* Chooses the step from the balance of errors
* Derives a tolerance from the expected error, relative to the size of gamma
* Suggests testing the order of convergence as well
> A second difference divides rounding noise of about $10^{-15}|V|$ by $h^2$, so $10^{-10}$ is out of reach for any $h$. A tolerance of $10^{-2}$ is as large as gamma itself and would accept a formula that returns zero. Choose $h$ near $\varepsilon^{1/4}$ times the spot, estimate truncation as $\tfrac{h^2}{12}V''''$ and rounding as $4\varepsilon|V|/h^2$, and set the tolerance to a few times their sum, relative to gamma. Then compute the difference at several larger $h$ and check that the error falls as $h^2$. A coding error in the formula leaves a gap that does not shrink.
?card
Best bump sizes for forward, central and second differences?
> About $\varepsilon^{1/2}\approx10^{-8}$, $\varepsilon^{1/3}\approx10^{-5}$ and $\varepsilon^{1/4}\approx10^{-4}$, times the scale of the input.
?card
Error of Newton's method from one step to the next.
> $e_{n+1}\approx\frac{f''}{2f'}e_n^2$: the number of correct digits doubles.
?card
Why can a deep out-of-the-money implied volatility be meaningless even with a perfect solver?
> The volatility error equals the price error divided by vega, and vega is close to zero.
?recall The optimal finite-difference step
From memory: derive the best step for a central difference in double precision, and the accuracy it gives.
* Writes truncation $\tfrac{h^2}6f'''$ and rounding of order $\varepsilon|f|/h$
* Minimises the sum to get $h\sim\varepsilon^{1/3}$
* States the resulting accuracy, about $\varepsilon^{2/3}$
* Compares with a forward difference or a second derivative
> Total error $\approx\tfrac{h^2}6|f'''|+\varepsilon|f|/h$. Its minimum is where $\tfrac h3|f'''|=\varepsilon|f|/h^2$, so $h\sim\varepsilon^{1/3}\approx6\times10^{-6}$, and the error is of order $\varepsilon^{2/3}\approx4\times10^{-11}$. A forward difference has first-order truncation, so $h\sim\varepsilon^{1/2}$ and only about eight digits.
