---
title: SciPy, simulation tools and honest charts
mins: 75
sum: The library that solves, integrates, optimises and tests, and the craft of drawing results so that a reader cannot be misled, including you.
pre: numpy, numerical, inference
out: Choose the right SciPy routine and check its answer; Draw the four charts that expose bad data and bad models; Show uncertainty as well as a line
read: quantecon ~ The SciPy and Matplotlib lectures. | mit18642 ~ Any problem set, to practise presenting a result in one figure.
---
## Problem | The fit was perfect until someone drew it

A colleague reports a regression with $R^2=0.67$ and moves on. You draw the points and see one outlier and a curve. The number was correct and the conclusion was not. Statistician Francis Anscombe built four datasets in 1973 with identical means, variances, correlations and regression lines. Only a picture shows how different they are.

Computing and looking belong together. SciPy gives you tested algorithms for most of the mathematics in Course 1. A small set of charts then tells you whether to believe the output.

## Mathematics | A map of the toolbox

| Task | Routine | What you must supply |
|---|---|---|
| Root of $f(x)=0$ | `optimize.brentq` | an interval where the sign changes |
| Minimum, many variables | `optimize.minimize` | a start, ideally a gradient, a sensible scale |
| Least-squares fit | `optimize.least_squares` | residuals, not their sum of squares |
| Integral | `integrate.quad` | known kinks through `points` |
| Differential equation | `integrate.solve_ivp` | tolerances |
| Distributions and tests | `stats` | attention to parameter conventions |
| Smooth curve through points | `interpolate.CubicSpline`, `PchipInterpolator` | a decision on shape |
| Linear algebra | `linalg` | structure: symmetric, banded, triangular |

:::def Residual diagnostics
For a model $y=f(x;\theta)+\varepsilon$ the residuals $e_i=y_i-f(x_i;\hat\theta)$ should show no pattern against $x$, against time, or against the fitted value, and their quantiles should match the assumed distribution. Any pattern is structure that the model missed.
:::

:::def Quantile-quantile plot
Plot sorted data against the quantiles $F^{-1}\big(\tfrac{i-0.5}{n}\big)$ of a reference distribution. If the reference is right the points lie on a line. Tails that bend away show too much, or too little, weight in the extremes.
:::

## Derivation | Fitting a curve, and what least squares assumes

:::derive From normal errors to least squares
-- Write the likelihood
If $y_i=f(x_i;\theta)+\varepsilon_i$ with independent $\varepsilon_i\sim\N(0,\sigma^2)$, then
$$\ell(\theta)=-\tfrac n2\ln(2\pi\sigma^2)-\frac1{2\sigma^2}\sum(y_i-f(x_i;\theta))^2.$$
-- Maximise over $\theta$
Only the sum of squares depends on $\theta$. Maximum likelihood *is* least squares when errors are normal with equal variance.
-- Allow unequal variances
If $\Var(\varepsilon_i)=\sigma_i^2$, the sum becomes $\sum(y_i-f_i)^2/\sigma_i^2$. Weight each residual by its precision. For option quotes a natural $\sigma_i$ is the bid-ask spread.
-- Allow fat tails
If errors have Laplace tails, the likelihood contains $\sum|y_i-f_i|$, and one outlier pulls much less. The choice of loss is a statement about the errors, whether you make it consciously or not.
:::

:::derive The error band of a fitted curve
-- Linearise the model in its parameters
$f(x;\hat\theta)\approx f(x;\theta)+g(x)^\top(\hat\theta-\theta)$ with $g=\partial f/\partial\theta$.
-- Propagate the variance
$$\Var f(x;\hat\theta)\approx g(x)^\top\,\Cov(\hat\theta)\,g(x).$$
-- Use it
This **delta method** turns parameter uncertainty into a band around the curve. Draw the band. A line without one claims certainty.
:::

## Worked example | Four points on a QQ plot

A sample of five standardised returns, sorted: $-2.4,\,-0.5,\,0.1,\,0.4,\,0.9$. The probabilities $(i-0.5)/5$ are $0.1,0.3,0.5,0.7,0.9$. The normal quantiles are $-1.28,\,-0.52,\,0,\,0.52,\,1.28$. The middle three points are close to the diagonal. The first lies far below it: the worst day was nearly twice as bad as a normal sample of five would suggest. With five points that proves nothing. With five thousand it is the signature of a fat left tail.

## Experiment | What does a bad fit look like?

:::fig residual-lab

Each data set has nearly the same $R^2$. Decide which model is acceptable from the residual plot alone.

## Python | Solve, fit, draw

```python A fitted curve with its uncertainty
import numpy as np, matplotlib.pyplot as plt
from scipy import optimize, stats
import filtration as fl
t = np.array([.25, .5, 1, 2, 3, 5, 7, 10, 20, 30])
rng = np.random.default_rng(2)
true = (4.8, -.9, -1.5, 2.0)
y = fl.nelson_siegel(t, *true) + rng.normal(0, .04, len(t))
fit = optimize.least_squares(lambda p: fl.nelson_siegel(t, *p) - y, [4, 0, 0, 1.5], bounds=([0, -10, -10, .3], [15, 10, 10, 10]))
dof = len(t) - 4; cov = np.linalg.inv(fit.jac.T @ fit.jac)*(fit.fun @ fit.fun)/dof
print("estimates", fit.x.round(3), "\ntrue     ", true, "\nstd errs ", np.sqrt(np.diag(cov)).round(3))
x = np.linspace(.25, 30, 200); g = np.array([(fl.nelson_siegel(x, *(fit.x + d)) - fl.nelson_siegel(x, *(fit.x - d)))/2e-4 for d in np.eye(4)*1e-4])
band = stats.t.ppf(.975, dof)*np.sqrt(np.einsum("ix,ij,jx->x", g, cov, g))
m = fl.nelson_siegel(x, *fit.x)
plt.fill_between(x, m-band, m+band, alpha=.2); plt.plot(x, m); plt.plot(t, y, "ko", ms=4); plt.xlabel("maturity, years"); plt.title("A yield curve fit with a 95% band for the curve, in percent");
```

```python Four charts for any return series
f = fl.load("french_monthly"); r = f.MktRF.values; z = (r - r.mean())/r.std(); n = len(z)
fig, ax = plt.subplots(2, 2, figsize=(9, 5.6))
yr = f.index.year + f.index.month/12
ax[0,0].plot(yr, r, lw=.6); ax[0,0].set_title("1 Over time: outliers, regimes")
q = stats.norm.ppf((np.arange(1, n+1) - .5)/n)
ax[0,1].plot(q, np.sort(z), ".", ms=3); ax[0,1].plot([-4, 4], [-4, 4], "k--", lw=1); ax[0,1].set_title("2 QQ plot: tails")
ax[1,0].bar(range(1, 25), fl.autocorr(r, 24)[1:]); ax[1,0].bar(range(1, 25), fl.autocorr(abs(z), 24)[1:], alpha=.45)
ax[1,0].axhline(1.96/n**.5, color="k", ls="--", lw=1); ax[1,0].set_title("3 Memory: returns, and absolute returns (pale)")
ax[1,1].plot(yr, np.log10((1 + r + f.RF.values).cumprod())); ax[1,1].set_title("4 Growth of 1, log10 scale")
plt.tight_layout();
```

Make these four before any model. They catch wrong units, missing months, splits that were not adjusted, and volatility that moves.

## Validation | Check the library, too

```python Two routines, one answer
from scipy import integrate
f_ = lambda x: np.exp(-x*x/2)/np.sqrt(2*np.pi)
print("quad vs cdf      ", integrate.quad(f_, -1.3, 2)[0] - (stats.norm.cdf(2) - stats.norm.cdf(-1.3)))
A = rng.normal(size=(60, 3)); b = A @ [1, -2, .5] + rng.normal(size=60)
ls = optimize.least_squares(lambda p: A @ p - b, np.zeros(3)).x
print("fit vs algebra   ", np.abs(ls - np.linalg.lstsq(A, b, rcond=None)[0]).max())
s = stats.t(df=5); print("a Student t with 5 df has variance", s.var(), " and not 1: rescale by sqrt(3/5)")
# parameter recovery: does the 95% interval contain the truth 95% of the time?
hits = 0
for k in range(300):
    yy = fl.nelson_siegel(t, *true) + rng.normal(0, .04, len(t))
    q = optimize.least_squares(lambda p: fl.nelson_siegel(t, *p) - yy, true)
    C = np.linalg.inv(q.jac.T @ q.jac)*(q.fun @ q.fun)/dof
    hits += abs(q.x[0] - 4.8) < stats.t.ppf(.975, dof)*C[0, 0]**.5
print("coverage of the long-rate interval", hits/300)
```

## Interpretation | Rules for a chart that a sceptic would accept

- **State the finding in the title** and the units on the axes.
- **Start bars at zero.** Lines may start elsewhere, but say so.
- **Use a log scale for growth.** On a linear scale only the last decade is visible.
- **Show the noise.** Intervals, or the spread of simulated outcomes under "no effect".
- **Never use two different vertical axes.** Any two series can be made to look related.

## Limits | What tools cannot decide

- **Convergence messages.** `success=True` means that the stopping rule was met.
- **Default tolerances** suit problems of size one. Scale prices, rates and variances first.
- **Splines extrapolate wildly.** Do not evaluate them outside the data.

## Assessment

:::quiz scipy-visual

=== questions
?mc sv1 1 QQ plots
In a normal QQ plot of daily returns, the lower-left points fall below the line and the upper-right points rise above it. This shows
* fatter tails than a normal distribution on both sides
- negative skewness only
- thinner tails than a normal distribution
- autocorrelation in the returns
> Extreme observations are more extreme than the normal quantiles for their rank. The plot ignores order in time, so it says nothing about autocorrelation.
?mc sv2 1 loss functions
Minimising the sum of *absolute* errors, and not squared errors, corresponds to assuming that errors are
* Laplace distributed, with fatter tails than a normal
- normal with unequal variances
- uniform on an interval
- independent but skewed
> $-\ln$ of a Laplace density is proportional to $|e|$. The fit is less sensitive to outliers.
?mc sv3 1 residual diagnostics
A model has $R^2=0.98$, and its residuals form a clear wave against $x$. You should
* change the model, because the residuals still contain structure
- accept it, because $R^2$ is high
- remove the observations with the largest residuals
- add observations until the wave disappears
> The pattern is systematic. More data would make it clearer.
?num sv4 weighting | (10/1+12/4)/(1/1+1/4) | 0.01
Two quotes for one quantity are 10 with error variance 1 and 12 with error variance 4. What is the precision-weighted estimate?
> $\dfrac{10/1+12/4}{1+1/4}=\dfrac{13}{1.25}=10.4$.
?num sv5 delta method | 0.02*100*exp(-0.05*10)*10/100 | 0.002
A zero-coupon bond price is $100e^{-10y}$ with $y$ estimated as 0.05 and standard error 0.002. What is the standard error of the price? (Use the delta method.)
> $|\dd P/\dd y|=10\times100e^{-0.5}=606.5$. Times 0.002 gives 1.213.
?code sv6 3 curve fitting | A robust fit with a clear conscience
Write `fit_line(x, y, sigma)`: weighted least squares for $y=a+bx$ with known error standard deviations `sigma`. Return `(a, b, se_a, se_b)`, where the standard errors use the given `sigma` and are not rescaled by the residuals.
```starter
import numpy as np

def fit_line(x, y, sigma):
    # your code here
    ...
```
```tests
import numpy as np
def test_exact():
    "Exact data give the exact line"
    a, b, sa, sb = fit_line([0, 1, 2, 3], [1, 3, 5, 7], [1, 1, 1, 1]); assert abs(a-1) < 1e-10 and abs(b-2) < 1e-10
def test_weights():
    "A very uncertain outlier is almost ignored"
    a, b, *_ = fit_line([0, 1, 2, 3], [0, 1, 2, 30], [.1, .1, .1, 1000]); assert abs(b-1) < 1e-3, f"slope {b}"
def test_errors():
    "Standard errors match a simulation"
    rng = np.random.default_rng(0); x = np.linspace(0, 10, 12); s = np.linspace(.2, 1, 12); B = [fit_line(x, 1+.5*x+s*rng.standard_normal(12), s) for _ in range(4000)]
    B = np.array(B); assert abs(B[:,1].std()/B[0,3]-1) < .05, "se_b does not match the simulated spread"; assert abs(B[:,0].std()/B[0,2]-1) < .05
```
```sol
import numpy as np

def fit_line(x, y, sigma):
    x, y, w = (np.asarray(v, float) for v in (x, y, sigma)); w = 1 / w**2
    X = np.column_stack([np.ones_like(x), x])
    cov = np.linalg.inv(X.T @ (w[:, None] * X))       # (X' W X)^-1 is the covariance when sigma is known
    a, b = cov @ X.T @ (w * y)
    return a, b, cov[0, 0]**.5, cov[1, 1]**.5
```
! With $W=\operatorname{diag}(1/\sigma_i^2)$, $\hat\beta=(X^\top WX)^{-1}X^\top Wy$ has covariance $(X^\top WX)^{-1}$.
?open sv7 communication
Choose one result from an earlier lesson. Describe a single chart that would convince a sceptical reader, what goes on each axis, how uncertainty is shown, and what a misleading version of the same chart would look like.
* Names a specific finding, stated as a sentence
* Chooses axes, units and scale with a reason
* Shows sampling uncertainty or a no-effect benchmark
* Describes a concrete way to mislead, such as a truncated axis, a chosen period or two scales
* Says what a reader could check
> For example: "The best of twenty worthless strategies usually looks significant." Horizontal axis: the t-statistic of the best strategy. Vertical: share of 5,000 simulated research teams. Mark 1.96 and 3.02 as lines, and shade the area beyond each. The distribution *is* the uncertainty. A misleading version would show one simulated winner's equity curve, on a linear scale, starting at its low point. The reader can check the claim by re-running the code with a new seed.
?card
What does least squares assume about the errors?
> As maximum likelihood: independent normal errors with equal variance. Unequal variances call for weights $1/\sigma_i^2$.
?card
State the delta method.
> $\Var f(\hat\theta)\approx g^\top\Cov(\hat\theta)\,g$ with $g=\partial f/\partial\theta$.
?card
Which four charts should you draw for a new return series?
> The series over time, a QQ plot, autocorrelations of returns and of absolute returns, and cumulative growth on a log scale.
