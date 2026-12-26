---
title: Derivatives, Taylor expansion and many variables
mins: 95
sum: How a price reacts to a small change in its inputs, and how large the neglected part is. The language of duration, delta and gamma.
pre: 
out: Differentiate any pricing formula with the chain rule; Write a second-order Taylor expansion and bound its error; Use gradients and Hessians to explain a profit and loss
read: quantecon ~ The introductory lectures, if you want calculus next to code. | hull ~ The chapter on Greek letters, to see every derivative in this lesson used on a trading desk.
---
## Problem | Yields rose one point. What did the book lose?

You hold ten-year bonds with a 5% coupon, priced at 100. Overnight, yields rise from 5% to 6%. You could reprice every bond. A trader wants the answer in five seconds, and wants to know *why*.

The first answer is a slope times a change: the price falls by about 7.79 per point of yield, so the loss is about 7.79. The true loss is 7.44. The slope overstates it by 0.36. For a move of three points the slope says 23.4 and the truth is 20.4. The gap is not random. It is curvature, and it can be computed in advance.

This lesson is about that gap. Every risk number on a trading floor is a derivative, and every surprise in a risk report is a term that someone left out of a Taylor expansion.

## Mathematics | One variable, then many

:::def Derivative
$$f'(x)=\lim_{h\to0}\frac{f(x+h)-f(x)}{h}.$$
It is the slope of the best straight-line approximation at $x$: $f(x+h)=f(x)+f'(x)h+o(h)$, where $o(h)/h\to0$.
:::

You need a short list of rules: the product rule $(fg)'=f'g+fg'$, the **chain rule** $(f(g(x)))'=f'(g(x))\,g'(x)$, and the derivatives of $x^a$, $e^x$ and $\ln x$. Two derivatives recur in this course:

$$\frac{\dd}{\dd x}\ln x=\frac1x\quad\text{(so a small change in }\ln S\text{ is a percentage return)},\qquad\frac{\dd}{\dd x}\Phi(x)=\varphi(x).$$

A function of several variables, such as an option price $V(S,\sigma,t)$, has a **partial derivative** for each input, taken with the others held fixed.

:::def Gradient and Hessian
The gradient $\nabla f$ is the vector of partial derivatives $f_{x_i}$. The Hessian $H$ is the matrix of second partials $f_{x_ix_j}$. If the second derivatives are continuous then $f_{x_ix_j}=f_{x_jx_i}$, so $H$ is symmetric.
:::

If the inputs all depend on one variable, the **total derivative** adds the channels: $\frac{\dd f}{\dd t}=\sum_if_{x_i}\frac{\dd x_i}{\dd t}$. An option desk's daily profit is one long total derivative.

## Derivation | Taylor's theorem, with an honest error

:::derive Taylor's theorem to second order
-- Start from the fundamental theorem of calculus
$$f(x+h)=f(x)+\int_0^hf'(x+s)\,\dd s.$$
-- Integrate by parts
Take $u=f'(x+s)$ and $v=-(h-s)$, so that $\dd v=\dd s$:
$$f(x+h)=f(x)+f'(x)h+\int_0^h(h-s)f''(x+s)\,\dd s.$$
This is exact. Nothing has been dropped.
-- Do it once more
$$f(x+h)=f(x)+f'(x)h+\tfrac12f''(x)h^2+\underbrace{\int_0^h\tfrac12(h-s)^2f'''(x+s)\,\dd s}_{R_2}.$$
-- Bound the remainder
If $|f'''|\le M$ between $x$ and $x+h$, then $|R_2|\le\tfrac16M|h|^3$. Halving the move divides the error by eight.
:::

:::derive Duration and convexity
-- Write the price
A bond pays $c_k$ at $t_k$. With a continuously compounded yield $y$, $P(y)=\sum_kc_ke^{-yt_k}$.
-- Differentiate twice
$P'=-\sum t_kc_ke^{-yt_k}$ and $P''=\sum t_k^2c_ke^{-yt_k}$.
-- Divide by the price
$$D=-\frac{P'}{P}=\sum_kt_k\frac{c_ke^{-yt_k}}{P},\qquad C=\frac{P''}{P}.$$
Duration $D$ is a weighted average of payment times. The weights are shares of present value.
-- Expand
$$\frac{\Delta P}{P}\approx-D\,\Delta y+\tfrac12C(\Delta y)^2.$$
Because $C>0$, the true price is always above the straight line. A holder gains more when yields fall than is lost when they rise by the same amount.
:::

:::derive The second-order expansion in many variables
-- Reduce it to one variable
Let $g(s)=f(x+s\,h)$ for a vector move $h$. By the chain rule $g'(s)=\nabla f\cdot h$ and $g''(s)=h^\top Hh$.
-- Apply the one-variable result at $s=1$
$$f(x+h)\approx f(x)+\nabla f\cdot h+\tfrac12h^\top Hh.$$
The off-diagonal terms are the **cross effects**. In an option book $V_{S\sigma}\,\Delta S\,\Delta\sigma$ says that delta changes when volatility does.
:::

## Worked example | Explaining a bond's loss

The ten-year 5% bond with semi-annual coupons has price 100, modified duration 7.7946 and convexity 73.63.

| Yield change | Slope term | Curvature term | Sum | True change |
|---|---|---|---|---|
| +0.10% | −0.7795 | +0.0037 | −0.7758 | −0.7758 |
| +1% | −7.795 | +0.368 | −7.426 | −7.439 |
| +3% | −23.38 | +3.31 | −20.07 | −20.39 |
| −3% | +23.38 | +3.31 | +26.70 | +27.07 |

The first term alone is wrong by 0.36 for a one-point move. Two terms are wrong by 0.012. For three points the remaining error is about $3^3=27$ times larger, 0.32, just as the cubic remainder predicts.

**Two inputs at once.** An option has $\Delta=0.55$, $\Gamma=0.04$, vega 20 per unit of volatility and cross derivative $V_{S\sigma}=-0.3$. The stock falls 3 and volatility rises 0.05. Then
$$\Delta V\approx0.55(-3)+20(0.05)+\tfrac12(0.04)(9)+(-0.3)(-3)(0.05)=-1.65+1.00+0.18+0.045=-0.43.$$

## Experiment | One, two, three terms

:::fig taylor-bond

Increase the maturity. Long bonds bend more, so the straight line fails sooner.

## Python | Derivatives by formula, by difference, by algebra

```python A profit-and-loss explanation
import numpy as np
import filtration as fl
S, K, T, r, sig = 100, 100, 0.5, 0.02, 0.25
P = lambda S, sig, T: fl.bs_price(S, K, T, r, sig)
g = fl.bs_greeks(S, K, T, r, sig)
dS, dsig, dt = -3.0, 0.02, 1/252                 # one bad day
true = P(S+dS, sig+dsig, T-dt) - P(S, sig, T)
terms = {"delta": g["delta"]*dS, "gamma": 0.5*g["gamma"]*dS**2, "vega": g["vega"]*dsig, "theta": g["theta"]*dt}
h, k = 0.01, 1e-4                                # cross derivative by central differences
vanna = (P(S+h, sig+k, T) - P(S-h, sig+k, T) - P(S+h, sig-k, T) + P(S-h, sig-k, T)) / (4*h*k)
terms["vanna"] = vanna*dS*dsig
for n, v in terms.items(): print(f"{n:6s} {v:8.4f}")
print(f"sum    {sum(terms.values()):8.4f}\ntrue   {true:8.4f}\nunexplained {true - sum(terms.values()):.4f}")
```

A risk system does exactly this every evening. The "unexplained" line is watched closely: when it grows, either a term is missing or a price is wrong.

```python Exact derivatives with symbolic algebra
import sympy as sp
y, c, n = sp.symbols("y c n", positive=True)
annuity = c*(1 - (1+y)**-n)/y                    # present value of n payments of c
d = sp.simplify(sp.diff(annuity, y))
print(d)
print(d.subs({c: 5, n: 10, y: sp.Rational(5, 100)}).evalf(8))
f = lambda y: 5*(1 - (1+y)**-10)/y
print((f(.05+1e-5) - f(.05-1e-5))/2e-5)          # check against a difference
```

## Validation | Does the error shrink at the predicted rate?

```python The order of each approximation
price = lambda y: fl.bond_price(100, .05, y, 10)
R = fl.bond_risk(100, .05, .05, 10)
print("  move     error of 1 term   error of 2 terms")
prev = None
for h in (.02, .01, .005, .0025):
    t = price(.05+h) - 100
    e1 = t - (-R["modified"]*100*h)
    e2 = e1 - .5*R["convexity"]*100*h**2
    note = "" if prev is None else f"   ratios {prev[0]/e1:.2f} {prev[1]/e2:.2f}"
    print(f"{h:7.4f} {e1:14.6f} {e2:18.6f}{note}"); prev = (e1, e2)
```

The ratios approach 4 and 8. A coded convexity with a wrong factor would still look plausible in a table of prices, but its ratio would drop to 4. Test the *rate*, not only the size.

## Interpretation | Reading a derivative as a position

- **First derivatives are hedge ratios.** To neutralise $f_S$, hold $-f_S$ units of $S$.
- **Second derivatives are the cost or benefit of being slow.** A hedge set once drifts at a speed given by gamma or convexity.
- **Sign beats size.** Positive curvature means that surprises help on average. Someone must be paid for giving it to you, which is why convex bonds yield slightly less.

## Limits | When the expansion misleads

- **Large moves.** The remainder grows with $h^3$. In a crash, reprice in full.
- **Kinks.** An option at expiry has no second derivative at the strike. Near expiry gamma is huge and useless.
- **Which input is held fixed?** $V_S$ at constant volatility differs from $V_S$ when volatility moves with the stock. Both are called delta.

## Assessment

:::quiz calculus

=== questions
?mc ca1 1 Taylor expansion
A risk report uses only first derivatives. For a portfolio with positive curvature and a large move in either direction, the estimated change is
* too pessimistic in both directions
- too pessimistic for gains only
- too optimistic in both directions
- correct on average, because errors cancel
> The missing term is $\tfrac12f''h^2>0$, whatever the sign of $h$. The true value lies above the tangent line on both sides.
?mc ca2 1 cross derivatives
The Hessian of an option price has a non-zero entry $V_{S\sigma}$. In practice this means that
* the delta hedge must change when volatility changes, even if the stock does not
- the option's value depends on volatility
- volatility and the stock price are correlated
- the option has positive gamma
> $V_{S\sigma}$ is the derivative of delta with respect to volatility. It is a property of the price function, and says nothing about how the two inputs co-move.
?mc ca3 2 remainder
A second-order expansion has an error of 0.08 for a move of 2. What is a good estimate of the error for a move of 1?
* 0.01
- 0.02
- 0.04
- 0.08
> The remainder is of third order, so halving the move divides it by $2^3=8$.
?num ca4 duration and convexity | 100*(-8*0.015 + 0.5*90*0.015**2) | 0.02
A bond priced at 100 has modified duration 8 and convexity 90. Yields rise by 1.5 percentage points. Estimate the change in price with two terms.
> $100(-8(0.015)+\tfrac12(90)(0.015)^2)=100(-0.12+0.010125)=-10.99$.
?expr ca5 chain rule | S,K,s,T | 1/(S*s*T^0.5)
With $d_1=\dfrac{\ln(S/K)+(r+\frac12s^2)T}{s\sqrt T}$, find $\partial d_1/\partial S$.
> Only $\ln S$ depends on $S$, and its derivative is $1/S$. So $\partial d_1/\partial S=1/(Ss\sqrt T)$. The strike does not appear.
?expr ca6 second derivatives | x,m | 6*m*x
Let $f(x)=mx^3$. Give the coefficient $f''(x)$.
> $f'=3mx^2$ and $f''=6mx$.
?code ca7 3 finite differences | A gradient and Hessian for any function
Write `grad_hess(f, x, h=1e-3)` using central differences. `f` takes a NumPy vector and returns a float. Return `(g, H)` with `H` symmetric.
```starter
import numpy as np

def grad_hess(f, x, h=1e-3):
    x = np.asarray(x, float); n = len(x)
    g, H = np.zeros(n), np.zeros((n, n))
    # your code here
    return g, H
```
```tests
import numpy as np
A = np.array([[2., .5, 0], [.5, 1., -.3], [0, -.3, 3.]]); b = np.array([1., -2., .5])
def test_quadratic():
    "Exact for a quadratic form"
    g, H = grad_hess(lambda x: .5*x@A@x + b@x, [1., 2., -1.]); assert np.allclose(g, A@np.array([1,2,-1.])+b, atol=1e-7), f"gradient {g}"; assert np.allclose(H, A, atol=1e-5), f"Hessian\n{H}"
def test_cross():
    "Finds the cross derivative of x*y^2"
    g, H = grad_hess(lambda v: v[0]*v[1]**2, [3., 2.]); assert np.allclose(H, [[0, 4], [4, 6]], atol=1e-5), f"Hessian\n{H}"
def test_input_not_changed():
    "Does not modify the input vector"
    x = np.array([1., 1.]); grad_hess(lambda v: v@v, x); assert np.allclose(x, 1)
```
```sol
import numpy as np

def grad_hess(f, x, h=1e-3):
    x = np.asarray(x, float); n = len(x); E = np.eye(n) * h; f0 = f(x)
    g = np.array([(f(x + e) - f(x - e)) / (2*h) for e in E])
    H = np.zeros((n, n))
    for i in range(n):
        H[i, i] = (f(x + E[i]) - 2*f0 + f(x - E[i])) / h**2
        for j in range(i):
            H[i, j] = H[j, i] = (f(x + E[i] + E[j]) - f(x + E[i] - E[j]) - f(x - E[i] + E[j]) + f(x - E[i] - E[j])) / (4*h*h)
    return g, H
```
! For the cross term evaluate the four corners $(\pm h,\pm h)$ and divide by $4h^2$.
?open ca8 profit and loss explanation
A desk's P&L explanation leaves 40% of yesterday's result unexplained, although it usually leaves 2%. List what you would check, in order, and say which derivative each check relates to.
* Asks first how large the market moves were, and whether a full revaluation agrees
* Checks curvature terms (gamma, convexity) after a large move
* Checks cross terms and changes in volatility or the shape of the curve
* Checks time decay, new trades and data errors such as a stale or wrong price
* Proposes a full step-by-step revaluation, moving one input at a time
> Start with size: the remainder grows with the cube of the move, so on a violent day the expansion fails legitimately. Compare with full revaluation. If that matches the books, the missing part is higher order: gamma and convexity first, then cross terms such as vanna, then changes in skew or curve shape that a single volatility or yield number cannot show. If full revaluation also disagrees, the inputs are wrong: a bad mark, a trade missing from the position file, or a dividend. Moving inputs one at a time from yesterday to today attributes the whole result without any expansion. The order matters slightly, and that difference is the cross effect.
?card
Taylor's theorem to second order, with the size of the remainder.
> $f(x+h)=f+f'h+\tfrac12f''h^2+R$, with $|R|\le\tfrac16\max|f'''|\,|h|^3$.
?card
Relate $\Delta P/P$ to duration and convexity. Which sign does the curvature term have?
> $\Delta P/P\approx-D\Delta y+\tfrac12C(\Delta y)^2$. The curvature term is positive for a plain bond, whichever way yields move.
?card
Second-order expansion in many variables.
> $f(x+h)\approx f+\nabla f\cdot h+\tfrac12h^\top Hh$. Off-diagonal entries of $H$ are cross effects.
?recall Derive duration and convexity
From memory: start from the price of a bond as a sum of discounted payments and derive the two-term approximation for a yield change. Interpret both coefficients.
* Writes $P(y)=\sum c_ke^{-yt_k}$ or the discrete version
* Differentiates twice
* Divides by $P$ and interprets duration as a present-value-weighted average time
* Writes the expansion with $+\tfrac12C(\Delta y)^2$ and says why curvature helps the holder
> $P'=-\sum t_kc_ke^{-yt_k}$ and $P''=\sum t_k^2c_ke^{-yt_k}$. So $D=-P'/P$ averages the payment times with present-value weights, and $C=P''/P>0$. Then $\Delta P/P\approx-D\Delta y+\tfrac12C(\Delta y)^2$. The second term is positive for either sign of $\Delta y$.
