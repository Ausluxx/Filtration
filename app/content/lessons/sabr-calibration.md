---
title: SABR and the art of calibration
mins: 100
sum: A formula for the smile that traders use every day, and how to fit any model to market prices without fooling yourself.
pre: heston, optimisation
out: Explain and apply the SABR formula; Set up a calibration with sensible weights, bounds and starting points; Diagnose parameters that the data cannot identify
read: quantlib ~ The SABR and Heston calibration examples, to compare your numbers. | grzelak ~ The lecture on SABR and on calibration.
---
## Problem | Fit in the morning, hedge all day

A desk has twelve quotes for one maturity. Clients will ask for strikes in between, and for risk numbers. The desk needs a curve through the quotes that is smooth, free of arbitrage, and moves sensibly when the market moves. It has to be refitted hundreds of times a day.

SABR was designed for this in 2002. It is a small stochastic volatility model for one forward price with an approximate formula for implied volatility. Its four parameters can be fitted in milliseconds. This lesson uses it to study calibration in general: what to minimise, how to start, and how to tell when a parameter means something.

## Mathematics | The model and its formula

:::def SABR (Hagan, Kumar, Lesniewski, Woodward, 2002)
$$\dd F=\alpha F^\beta\,\dd W^1,\qquad\dd\alpha=\nu\alpha\,\dd W^2,\qquad\dd W^1\dd W^2=\rho\,\dd t.$$
:::

$\alpha$ sets the level, $\rho$ and $\beta$ the slope, $\nu$ the curvature. $\beta=1$ makes the forward lognormal and $\beta=0$ normal.

At the money the expansion is easy to read:

$$\sigma_{ATM}\approx\frac{\alpha}{F^{1-\beta}}\Big[1+\Big(\frac{(1-\beta)^2}{24}\frac{\alpha^2}{F^{2-2\beta}}+\frac{\rho\beta\nu\alpha}{4F^{1-\beta}}+\frac{2-3\rho^2}{24}\nu^2\Big)T\Big].$$

:::def Calibration
Given market values $y_i$ with uncertainties $s_i$ and a model $f(x_i;\theta)$, find
$$\hat\theta=\arg\min_{\theta\in\Theta}\ \sum_i\Big(\frac{y_i-f(x_i;\theta)}{s_i}\Big)^2+\text{penalty}(\theta).$$
:::

Four decisions hide in this line. **What** to compare: prices, or implied volatilities. **Weights:** bid-ask spreads are a natural $s_i$. **Bounds** on parameters. And a **penalty** that keeps today close to yesterday or to a prior belief.

## Derivation | Slope, curvature and what can be known

:::derive The smile near the money
-- Expand the formula for small $k=\ln(K/F)$
To second order, for $\beta$ near 1 and small $T$,
$$\sigma(k)\approx\frac\alpha{F^{1-\beta}}\Big[1-\tfrac12\big(1-\beta-\rho\zeta\big)k+\tfrac1{12}\big((1-\beta)^2+(2-3\rho^2)\zeta^2\big)k^2\Big],\qquad\zeta=\frac{\nu}{\alpha}F^{1-\beta}.$$
-- Read the slope
Two different things tilt the smile: $\beta<1$ and $\rho<0$. One slope cannot determine both.
-- Conclude
$\beta$ and $\rho$ are almost interchangeable within one maturity. Practitioners fix $\beta$ by convention, or from the way at-the-money volatility moves with the forward, and fit the other three.
:::

:::derive Uncertainty from the Jacobian
-- Linearise the residuals at the optimum
$r(\theta)\approx r(\hat\theta)+J(\theta-\hat\theta)$, with $J$ scaled by the $s_i$.
-- Covariance of the estimate
$$\Cov(\hat\theta)\approx(J^\top J)^{-1}.$$
-- Use the singular values
$J=U\,\operatorname{diag}(d)\,V^\top$. A direction $v_j$ in parameter space has standard error $1/d_j$. A tiny $d_j$ marks a combination of parameters that the data cannot see.
-- Act on it
Fix a parameter, add instruments, or add a penalty, which adds a constant to every $d_j^2$ and removes the blind direction.
:::

## Worked example | Level first

A forward stands at 100, and the one-year at-the-money volatility is 20%. Choose $\beta=1$, $\rho=-0.5$, $\nu=0.6$. What is $\alpha$?

With $\beta=1$ the at-the-money formula becomes $\sigma=\alpha\big[1+(\tfrac{\rho\nu\alpha}4+\tfrac{2-3\rho^2}{24}\nu^2)T\big]$.

- Start with $\alpha=0.20$: the bracket is $1+(-0.015+\tfrac{1.25}{24}(0.36))=1+(-0.015+0.01875)=1.00375$.
- So $\alpha=0.20/1.00375=0.19925$. One more pass changes nothing in the fifth digit.

The parameter $\alpha$ is almost the at-the-money volatility. Many desks solve for it exactly from the at-the-money quote, and calibrate only $\rho$ and $\nu$. A three-parameter fit has become a two-parameter fit that always hits the most liquid price.

## Experiment | Fit it by hand

:::fig sabr-fit

Try to get the error below 1.2 points with $\beta=1$. Then set $\beta=0.5$ and do it again. Both work. Which one is right?

## Python | Calibrate to SPY, and question the result

```python SABR on real quotes
import numpy as np, matplotlib.pyplot as plt
from scipy.optimize import least_squares
import filtration as fl
o = fl.load("spy_options"); o = o[(o.expiry == "2021-01-15") & (o.bid > 0)]
F, T, D = 311.05, 197/365, 1.0
o = o[((o.type == "call") & (o.strike >= F)) | ((o.type == "put") & (o.strike < F))]; o = o[(o.strike > 180) & (o.strike < 420) & (o.strike % 5 == 0)].sort_values("strike")
iv = lambda p: np.array([fl.implied_vol(x, F, K, T, 0, t) for x, K, t in zip(p, o.strike, o.type)])
mid, lo, hi = iv(o.mid), iv(o.bid), iv(o.ask); K = o.strike.values; s = np.maximum((hi - lo)/2, .0005)
def fit(beta, start=(.25, -.5, 1.), w=s):
    f = lambda p: (fl.sabr_vol(F, K, T, p[0]*F**(1-beta), beta, p[1], p[2]) - mid)/w
    return least_squares(f, start, bounds=([.01, -.999, .01], [2, .999, 5]), x_scale=[.1, .5, 1])
for b in (1., .5, 0.):
    r = fit(b); e = fl.sabr_vol(F, K, T, r.x[0]*F**(1-b), b, *r.x[1:]) - mid
    print(f"beta={b:3.1f}  level {r.x[0]:.4f}  rho {r.x[1]:6.3f}  nu {r.x[2]:.3f}   rms error {100*np.sqrt((e**2).mean()):.3f} points")
r = fit(1.); plt.errorbar(K, 100*mid, yerr=100*s, fmt=".", ms=4, lw=.8, label="SPY quotes, bid to ask"); plt.plot(K, 100*fl.sabr_vol(F, K, T, r.x[0], 1., *r.x[1:]), label="SABR"); plt.legend(); plt.title("Six-month smile, 2 July 2020, %");
```

Three values of $\beta$, three different correlations, and nearly the same quality of fit. The smile alone does not know $\beta$. None of them fits perfectly: the largest misses, in the far wings, are bigger than the bid-ask spread. A three-parameter curve cannot say everything about a real smile.

```python What does each beta say about tomorrow?
dF = 3.11                                                     # the forward rises by 1%
for b in (1., .5, 0.):
    p = fit(b).x; vol = lambda f, k: float(fl.sabr_vol(f, k, T, p[0]*F**(1-b), b, p[1], p[2]))
    c = lambda f: fl.bs_price(f, F, T, 0, vol(f, F)); a = p[0]*F**(1-b)
    plain = (c(F+dF) - c(F-dF))/(2*dF)
    da = p[1]*p[2]*a/(a*F**b)                                 # expected change of alpha per unit change of F
    full = lambda f: fl.bs_price(f, F, T, 0, float(fl.sabr_vol(f, F, T, a + da*(f-F), b, p[1], p[2])))
    print(f"beta={b:3.1f}  delta with alpha fixed {plain:.4f}   delta including the co-move of alpha {(full(F+dF)-full(F-dF))/(2*dF):.4f}")
```

The naive deltas depend on the arbitrary choice of $\beta$. Once the expected movement of $\alpha$ is included (Bartlett, 2006), the disagreement almost disappears. A risk number that depends on a convention is a warning.

## Validation | Synthetic data first, always

```python Recover known parameters, with noise, from many starts
true = (.21, -.62, 1.1); rng = np.random.default_rng(0)
clean = fl.sabr_vol(F, K, T, true[0], 1., true[1], true[2]); est = []
for i in range(100):
    y = clean + rng.normal(0, .001, len(K)); f = lambda p: (fl.sabr_vol(F, K, T, p[0], 1., p[1], p[2]) - y)/.001
    st = (rng.uniform(.05, .6), rng.uniform(-.9, .9), rng.uniform(.1, 3)); q = least_squares(f, st, bounds=([.01, -.999, .01], [2, .999, 5]), x_scale=[.1, .5, 1]); est.append(q.x)
est = np.array(est); cov = np.linalg.inv(q.jac.T @ q.jac)
print("true      ", true); print("mean      ", est.mean(0).round(4)); print("spread    ", est.std(0).round(4)); print("from J'J  ", np.sqrt(np.diag(cov)).round(4))
f4 = lambda p: (fl.sabr_vol(F, K, T, p[0]*F**(1-p[3]), p[3], p[1], p[2]) - clean)/.001           # now with beta free
J = least_squares(f4, (.2, -.5, 1., .7), bounds=([.01, -.999, .01, 0], [2, .999, 5, 1])).jac; d = np.linalg.svd(J, compute_uv=False)
print("singular values with beta free:", d.round(2), "  ratio", (d[0]/d[-1]).round(0))
```

The order is always the same. First recover parameters that you planted. Then add realistic noise. Only then touch market data. If step one fails, the fault is in your code.

## Interpretation | A checklist for any calibration

1. Compare **volatilities**, weighted by spread. Squared price errors are dominated by expensive in-the-money options.
2. Start from yesterday. Once a week start from many random points.
3. Report **errors per instrument** and not only one total.
4. Look at the **singular values**. Which combination of parameters is guesswork?
5. Judge by **stability and hedging**, since every flexible model fits.

## Limits | The formula is an approximation

- **Small strikes and long maturities.** Hagan's expansion can imply a negative density there. Check butterflies before use.
- **One maturity at a time.** SABR says nothing about how maturities relate.
- **Negative rates** needed a shift: $F+s$ in place of $F$.

## Assessment

:::quiz sabr-calibration

=== questions
?mc sc1 1 identification
Fits with $\beta=0$ and $\beta=1$ describe one smile equally well. This means that
* one maturity's smile cannot tell $\beta$ from $\rho$
- the model is wrong
- the optimiser found a local minimum
- $\beta$ has no influence on any risk number
> Both tilt the smile. They differ in what they say about moves of the forward, and hence about delta.
?mc sc2 1 objective functions
Why is it unwise to minimise the sum of squared *price* errors over all strikes?
* Expensive options dominate, although their relative information about volatility is small
- Prices are not observable
- Squared errors do not have a minimum
- Prices of puts and calls have different signs
> A one-cent error means very different volatility errors at different strikes. Use volatilities or divide by vega, and weight by spread.
?mc sc3 1 testing a calibration
The first test of a new calibration routine should be to
* recover known parameters from prices that the model itself generated
- fit yesterday's market data
- compare parameters with a colleague's
- increase the number of iterations
> Without a known answer, you cannot separate a bad model from a bad routine.
?num sc4 at-the-money SABR | 0.3*(1+(2/24*0.8**2)*0.5) | 0.0005
For $\beta=1$, $\rho=0$, $\nu=0.8$, $\alpha=0.30$ and $T=0.5$, what is the at-the-money volatility?
> $0.30\,[1+\tfrac{2}{24}(0.64)(0.5)]=0.308$.
?num sc5 precision | 1/sqrt(16*4) | 0.0005
Sixteen quotes, each with error standard deviation 1, depend on one parameter with sensitivity 2 each. What is the standard error of the parameter?
> $J^\top J=16\times4=64$, so $1/8=0.125$.
?expr sc6 penalties | a,b,w | (a+w*b)/(1+w)
Minimise $(x-a)^2+w(x-b)^2$ over $x$.
> A weighted average: the penalty pulls the estimate $a$ towards the prior $b$.
?code sc7 3 calibration | Calibrate with an exact at-the-money fit
Write `calibrate(F, K, T, vol, atm)` for $\beta=1$. For each trial $(\rho,\nu)$ solve for $\alpha$ so that `fl.sabr_vol(F, F, T, alpha, 1, rho, nu)` equals `atm`, then fit $\rho,\nu$ by least squares to `vol`. Return `(alpha, rho, nu)`.
```starter
import numpy as np
from scipy.optimize import least_squares, brentq
import filtration as fl

def calibrate(F, K, T, vol, atm):
    # your code here
    ...
```
```tests
import numpy as np, filtration as fl
K = np.array([70, 80, 90, 100, 110, 120.]); F, T = 100., .75
def test_recovers():
    "Recovers planted parameters"
    a = calibrate(F, K, T, fl.sabr_vol(F, K, T, .22, 1., -.4, .7), float(fl.sabr_vol(F, F, T, .22, 1., -.4, .7))); assert np.allclose(a, (.22, -.4, .7), atol=1e-3), f"got {np.round(a, 4)}"
def test_atm_exact():
    "Hits the at-the-money quote even with noisy wings"
    v = fl.sabr_vol(F, K, T, .22, 1., -.4, .7) + np.array([.01, -.01, .005, -.004, .006, -.01]); a = calibrate(F, K, T, v, .215); assert abs(float(fl.sabr_vol(F, F, T, a[0], 1., a[1], a[2])) - .215) < 1e-8
def test_bounds():
    "Parameters stay admissible"
    v = np.array([.4, .33, .27, .22, .19, .18]); a = calibrate(F, K, T, v, .22); assert a[0] > 0 and abs(a[1]) < 1 and a[2] > 0
```
```sol
import numpy as np
from scipy.optimize import least_squares, brentq
import filtration as fl

def calibrate(F, K, T, vol, atm):
    def alpha(rho, nu):
        return brentq(lambda a: float(fl.sabr_vol(F, F, T, a, 1.0, rho, nu)) - atm, 1e-4, 3 * atm, xtol=1e-14)
    res = least_squares(lambda p: fl.sabr_vol(F, np.asarray(K, float), T, alpha(*p), 1.0, *p) - vol,
                        (-0.3, 0.5), bounds=([-.99, .01], [.99, 4]))
    rho, nu = res.x
    return alpha(rho, nu), float(rho), float(nu)
```
! Nest the solvers: `brentq` for $\alpha$ inside the residual function of `least_squares`.
?open sc8 calibration policy
Write the calibration policy for a desk that uses a five-parameter model: objective, data filters, starting values, safeguards, and the reports that a risk manager should see each day.
* Defines the objective in volatility with weights by spread
* Filters quotes: positive bids, maximum spread, arbitrage checks, time stamps
* Starts from yesterday, with a regular global restart
* Adds a penalty or fixes the unidentified parameter, with justification
* Reports errors by instrument, parameter changes, singular values and hedging performance
> Objective: weighted squared errors in implied volatility, weights one over half-spread squared, with a floor. Data: quotes with positive bid, relative spread below a limit, same time stamp, and passing calendar and butterfly checks. Start from the previous close and add a small penalty on changes, scaled by the typical daily variation. Every Friday, restart from 50 random points and compare. The speed of mean reversion is fixed and reviewed quarterly, since daily data do not identify it. Daily report: fit error by strike and maturity against the bid-ask, changes in parameters, condition number, changes in delta and vega of the book that are due to recalibration alone, and the variance of hedged profits over 60 days against Black-Scholes. An alert goes out when the error exceeds the spread at more than three liquid points.
?card
Write the SABR dynamics and the role of each parameter.
> $\dd F=\alpha F^\beta\dd W^1$, $\dd\alpha=\nu\alpha\dd W^2$, correlation $\rho$. $\alpha$ level, $\nu$ curvature, $\rho$ and $\beta$ slope.
?card
How do you find out which parameters a calibration cannot identify?
> Small singular values of the scaled Jacobian. The corresponding direction has standard error $1/d$.
?card
What is the first test of any calibration code?
> Recover planted parameters from synthetic, noise-free prices.
?recall The calibration recipe
From memory: write the objective function of a calibration, justify each choice in it, and describe how you measure the uncertainty of the parameters.
* Weighted squared differences in implied volatility
* Weights from the bid-ask spread, and why not prices
* Bounds and a penalty, with their purpose
* Covariance $(J^\top J)^{-1}$ and the meaning of small singular values
> $\min\sum((\sigma_i^{mkt}-\sigma_i(\theta))/s_i)^2+\text{penalty}$. Volatilities put strikes on one scale, and $s_i$, half the spread, says how much each quote knows. Bounds keep parameters admissible. The penalty pins down directions that data leave open. Near the optimum $\Cov\hat\theta=(J^\top J)^{-1}$ with scaled $J$, and a singular value $d$ gives a standard error $1/d$ in its direction.
