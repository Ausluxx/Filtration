---
title: Optimisation and Lagrange multipliers
mins: 95
sum: Choosing the best portfolio, the best fit or the best hedge, subject to constraints, and what the multipliers tell you about their cost.
pre: linear-algebra, calculus
out: Find and classify optima with gradients and Hessians; Solve constrained problems with Lagrange multipliers and read them as prices; Check the optimality conditions of a numerical answer
read: boyd ~ Chapters 2 to 5. Chapter 4 contains the portfolio problem and chapter 5 duality. | cvxpy ~ The tutorial, once you can state a problem yourself.
---
## Problem | The best mix, under orders

You must invest everything in two assets with volatilities of 15% and 25% and correlation 0.2. Which mix has the least risk? Putting everything in the calmer asset is not the answer: 79% and 21% give 13.9%, lower than either.

Now add orders. No short positions. At most 30% in one name. A minimum expected return. Each order can only make the best answer worse. How much worse? The number that answers this, the **Lagrange multiplier**, is one of the most useful and least understood outputs of any optimiser.

Calibration, regression, maximum likelihood, hedging and portfolio choice are all the same problem: minimise a function, possibly under constraints.

## Mathematics | When is a point the best?

For a smooth $f:\R^n\to\R$, an interior minimum must have $\nabla f=0$. If the Hessian there is positive definite, the point is a local minimum.

:::def Convexity
$f$ is convex if $f(\theta x+(1-\theta)y)\le\theta f(x)+(1-\theta)f(y)$ for all $x,y$ and $\theta\in[0,1]$. For a smooth $f$ this holds exactly when its Hessian is positive semi-definite everywhere.
:::

Convexity is the line between easy and hard. In a convex problem **every local minimum is global**, so an algorithm that walks downhill finds the answer. Portfolio variance $w^\top\Sigma w$ is convex, because its Hessian $2\Sigma$ is positive semi-definite. The calibration of a volatility model usually is not.

:::thm Karush-Kuhn-Tucker conditions
Minimise $f(x)$ subject to $h(x)=0$ and $g_j(x)\le0$. With $L=f+\nu h+\sum_j\eta_jg_j$, a solution (under mild conditions) satisfies

1. stationarity: $\nabla f+\nu\nabla h+\sum_j\eta_j\nabla g_j=0$,
2. feasibility: $h=0$, $g_j\le0$,
3. sign: $\eta_j\ge0$,
4. complementary slackness: $\eta_jg_j=0$.

For a convex problem these conditions are also sufficient.
:::

Condition 4 says that a constraint either binds or is free. If you are not touching the wall, it exerts no force.

## Derivation | Minimum variance, and the meaning of a multiplier

:::derive The minimum-variance portfolio
-- State the problem
$\min_w\tfrac12w^\top\Sigma w$ subject to $\mathbf 1^\top w=1$.
-- Form the Lagrangian
$L=\tfrac12w^\top\Sigma w-\nu(\mathbf 1^\top w-1)$, so $\nabla_wL=\Sigma w-\nu\mathbf 1=0$.
-- Interpret before solving
$\Sigma w=\nu\mathbf 1$ says that every asset has the *same* covariance with the portfolio. If one had less, moving money towards it would reduce risk. The first-order condition is a statement that no trade helps.
-- Solve and apply the constraint
$w=\nu\Sigma^{-1}\mathbf 1$ and $\mathbf 1^\top w=1$ give
$$w^*=\frac{\Sigma^{-1}\mathbf 1}{\mathbf 1^\top\Sigma^{-1}\mathbf 1},\qquad\nu=\frac1{\mathbf 1^\top\Sigma^{-1}\mathbf 1}=\sigma^2_{\min}.$$
:::

:::derive What a multiplier means
-- Let the constraint move
Let $F(b)$ be the best value of $f(x)$ subject to $h(x)=b$, attained at $x(b)$.
-- Differentiate the optimal value
$F'(b)=\nabla f\cdot x'(b)$. Stationarity gives $\nabla f=\nu\nabla h$, with the sign convention $L=f-\nu(h-b)$.
-- Use the constraint
$h(x(b))=b$ implies $\nabla h\cdot x'(b)=1$. Therefore
$$F'(b)=\nu.$$
The multiplier is the **rate at which the optimum changes when the constraint is relaxed**: a shadow price. If a 30% position limit has a multiplier of 0.004 in variance units, loosening it to 31% saves about 0.00004 of variance.
:::

:::derive The optimal share of a risky asset
-- State the trade-off
An investor with risk aversion $\gamma$ holds a fraction $w$ in an asset with excess return $m$ and volatility $\sigma$: maximise $wm-\tfrac\gamma2w^2\sigma^2$.
-- Solve
$m-\gamma w\sigma^2=0$ gives $w^*=\dfrac{m}{\gamma\sigma^2}$. The second derivative $-\gamma\sigma^2<0$ confirms a maximum.
-- See how flat the top is
At $w=w^*+\delta$ the objective falls by $\tfrac\gamma2\sigma^2\delta^2$. Small mistakes cost very little. Doubling $w^*$ brings you back to the utility of holding nothing.
:::

## Worked example | When the best answer is not allowed

**Free case.** Two assets with volatilities 15% and 25%, correlation 0.2, covariance 0.0075:
$$w_1=\frac{\sigma_2^2-\rho\sigma_1\sigma_2}{\sigma_1^2+\sigma_2^2-2\rho\sigma_1\sigma_2}=\frac{0.0625-0.0075}{0.0225+0.0625-0.015}=0.786.$$

**Binding case.** Now let the volatilities be 15% and 40% with correlation 0.9, so the covariance is 0.054. The formula gives $w=(1.423,-0.423)$: sell the volatile asset short to hedge the other. With no short sales allowed we need the KKT conditions. Guess that the constraint $w_2\ge0$ binds, so $w=(1,0)$.

- Stationarity: $\Sigma w-\nu\mathbf 1-\eta=0$ with $\eta=(0,\eta_2)$. The first row gives $\nu=0.0225$.
- The second row gives $\eta_2=0.054-0.0225=0.0315\ge0$.

All four conditions hold, so $(1,0)$ is optimal. The multiplier 0.0315 is large. It tells you that the constraint matters, and in which direction you would go without it.

## Experiment | Contours, a constraint and a wall

:::fig lagrange

The best point on the budget line touches a contour without crossing it. There the two gradients are parallel, which is all that the Lagrange condition says.

## Python | Three ways to the same portfolio

```python Closed form, general solver, and gradient descent
import numpy as np
from scipy.optimize import minimize
S = np.array([[.04, .018, .006], [.018, .09, .012], [.006, .012, .0225]])
one = np.ones(3)
x = np.linalg.solve(S, one); closed = x/x.sum()

res = minimize(lambda w: w @ S @ w, one/3, jac=lambda w: 2*S @ w, method="SLSQP",
               constraints={"type": "eq", "fun": lambda w: w.sum() - 1}, options={"ftol": 1e-15})

w = one/3                                                  # projected gradient descent
for k in range(400):
    g = S @ w
    w = w - 4.0*(g - g.mean())                             # remove the part that would change the sum
print(closed.round(5), res.x.round(5), w.round(5), sep="\n")
print("covariances with the portfolio:", (S @ closed).round(6), " equal, as the condition requires")
```

```python A position limit and its shadow price
def best(cap):
    r = minimize(lambda w: 1e3*w @ S @ w, one/3, jac=lambda w: 2e3*S @ w, method="SLSQP", bounds=[(0, cap)]*3,
                 constraints={"type": "eq", "fun": lambda w: w.sum() - 1}, options={"ftol": 1e-14})
    return r.x, r.x @ S @ r.x
w, v = best(.5)
print("weights with a 50% cap", w.round(4), " volatility", round(v**.5, 4))
g = 2*S @ w; free = w < .5 - 1e-6
nu = g[free].mean(); eta = nu - g[~free]
print("multiplier of the cap ", eta.round(5))
print("measured slope        ", ((best(.49)[1] - best(.51)[1])/.02).round(5))
```

The multiplier computed from the first-order condition equals the measured saving from loosening the cap. When they agree you understand both the solver and the constraint.

## Validation | Never trust "success: True"

```python Check the KKT conditions, then restart from elsewhere
def kkt_report(w, cap):
    g = 2*S @ w; at_cap, at_zero = w > cap-1e-6, w < 1e-6; free = ~(at_cap | at_zero); nu = g[free].mean()
    return {"sum": w.sum().round(8), "free gradients equal": np.ptp(g[free]).round(7) if free.sum() > 1 else 0.0,
            "cap multipliers >= 0": bool((nu - g[at_cap] >= -1e-7).all()), "zero multipliers >= 0": bool((g[at_zero] - nu >= -1e-7).all())}
print(kkt_report(best(.5)[0], .5))

bumpy = lambda x: np.sin(3*x[0]) + .1*x[0]**2                     # not convex
starts = np.linspace(-6, 6, 9)
print("minima found from nine starts:", sorted({round(float(minimize(bumpy, [s]).x[0]), 3) for s in starts}))
```

The second line is the standard danger in calibration. Different starting points give different "best" parameters, and the solver reports success each time.

## Interpretation | Reading an optimiser like a colleague

- **Ask for the multipliers.** They show which rule costs the most, a question that every investment committee should ask.
- **Expect corners.** With no-short constraints many weights will be exactly zero. That is the constraint at work and not a judgement about the asset.
- **Flat tops forgive.** Near the optimum the objective barely changes, so prefer the nearby portfolio that is simpler and cheaper to trade.

## Limits | The best answer to the wrong question

- **Garbage in.** The optimiser treats $\Sigma$ and $\mu$ as known. It will exploit every error in them.
- **Scaling.** Solvers stop when changes are small in absolute terms. Variances of order $10^{-4}$ look like zero. Rescale, as the code above does.
- **Discrete choices.** Round lots and "at most ten names" break convexity and need different methods.

## Assessment

:::quiz optimisation

=== questions
?mc op1 1 Lagrange multipliers
The multiplier on a 5% single-name limit is zero at the optimum. This means that
* no position is being held back by the limit
- the limit is violated somewhere
- the solver failed to converge
- relaxing the limit would increase risk
> By complementary slackness a constraint that does not bind has multiplier zero. Relaxing it changes nothing.
?mc op2 1 convexity
Why is a minimum-variance problem easier than calibrating a stochastic-volatility model?
* Its objective is convex, so any local minimum is the global one
- It has fewer parameters
- It has a closed-form solution under any constraints
- Its inputs are known without error
> Portfolios can have thousands of weights and still be easy. A five-parameter calibration can have several local minima.
?mc op3 2 first-order conditions
At the unconstrained minimum-variance portfolio, the covariance of each asset with the portfolio is
* the same for all assets
- zero for all assets
- proportional to the asset's weight
- largest for the largest holding
> $\Sigma w=\nu\mathbf 1$. If the covariances differed, moving weight from the higher to the lower one would cut risk.
?num op4 minimum variance | (0.09-0.3*0.2*0.3)/(0.04+0.09-2*0.3*0.2*0.3) | 0.002
Two assets have volatilities 20% and 30% and correlation 0.3. What weight does the first receive in the minimum-variance portfolio?
> $(0.09-0.018)/(0.04+0.09-0.036)=0.072/0.094=0.766$.
?expr op5 risky share | m,g,s | m/(g*s^2)
Maximise $wm-\tfrac g2w^2s^2$ over $w$.
> $m-gws^2=0$.
?expr op6 cost of a mistake | g,s,x | g*s^2*x^2/2
In the previous problem, how much does the objective fall if you hold $w^*+x$ in place of $w^*$?
> The objective is quadratic with second derivative $-gs^2$, so the loss is $\tfrac12gs^2x^2$. The first-order term is zero at the optimum.
?code op7 3 KKT conditions | Long-only minimum variance by active set
Write `min_var_long_only(S)`: the fully invested minimum-variance portfolio with no short positions. Solve the unconstrained problem, drop assets with negative weights, repeat, and before returning check the multiplier of each dropped asset: bring back any asset whose multiplier is negative.
```starter
import numpy as np

def min_var_long_only(S):
    n = len(S); active = np.ones(n, bool)
    # your code here
    ...
```
```tests
import numpy as np
from scipy.optimize import minimize
def ref(S):
    n = len(S); return minimize(lambda w: 1e4*w@S@w, np.ones(n)/n, jac=lambda w: 2e4*S@w, bounds=[(0,1)]*n, constraints={"type":"eq","fun":lambda w: w.sum()-1}, method="SLSQP", options=dict(ftol=1e-13, maxiter=500)).x
def test_binding():
    "The two-asset case with a binding constraint"
    w = min_var_long_only(np.array([[.0225,.054],[.054,.16]])); assert np.allclose(w, [1, 0]), f"got {w}"
def test_interior():
    "Equals the closed form when no constraint binds"
    S = np.array([[.04,.018,.006],[.018,.09,.012],[.006,.012,.0225]]); x = np.linalg.solve(S, np.ones(3)); assert np.allclose(min_var_long_only(S), x/x.sum())
def test_random():
    "Matches a general solver on 25 random covariance matrices"
    rng = np.random.default_rng(5)
    for _ in range(25):
        B = rng.normal(size=(8, 3)); S = .02*B@B.T + np.diag(rng.uniform(.01, .05, 8)); w, r = min_var_long_only(S), ref(S)
        assert w.min() >= -1e-12 and abs(w.sum()-1) < 1e-9; assert w@S@w <= r@S@r*(1+1e-5), "a lower-variance portfolio exists"
```
```sol
import numpy as np

def min_var_long_only(S):
    n = len(S); active = np.ones(n, bool)
    for _ in range(20 * n):
        idx = np.where(active)[0]
        x = np.linalg.solve(S[np.ix_(idx, idx)], np.ones(len(idx))); x /= x.sum()
        if x.min() < 0:
            active[idx[x.argmin()]] = False      # drop the most negative one
            continue
        w = np.zeros(n); w[idx] = x
        eta = S @ w - w @ S @ w                  # multipliers: zero for active assets
        worst = np.where(active, np.inf, eta).argmin()
        if active.all() or eta[worst] >= -1e-12: return w
        active[worst] = True                     # this asset would reduce risk: bring it back
    return w
```
! For an asset held at zero the multiplier is its covariance with the portfolio minus the portfolio variance.
?open op8 calibration
A five-parameter model is calibrated daily. Yesterday's and today's parameters differ wildly, although prices barely moved and both fits are excellent. Explain what is happening and propose three remedies.
* Explains that the objective is flat along some direction or has several minima, so parameters are not identified
* Suggests starting from yesterday's solution, or many starts plus a global search
* Suggests regularisation: a penalty for moving away from the previous parameters or fixing a poorly identified one
* Suggests looking at the Hessian or its eigenvalues to find the flat direction
* Notes the consequence: unstable hedges although prices are fine
> Several combinations of parameters give almost the same prices: mean reversion and volatility of variance are the classic pair. The objective has a long flat valley, and noise decides where in it the solver stops. Remedies: start from yesterday's answer, add a small penalty on changes, and fix the parameter that data cannot identify at a long-run value. The eigenvalues of the Hessian show how many directions are determined. Judge the result by the stability of hedge ratios as well as by fit, since parameters that jump make deltas that jump.
?card
State the four KKT conditions.
> Stationarity of the Lagrangian, feasibility, non-negative multipliers on inequalities, and complementary slackness $\eta_jg_j=0$.
?card
What does a Lagrange multiplier measure?
> The change in the optimal value per unit relaxation of the constraint: its shadow price.
?card
Minimum-variance weights, fully invested, no other constraint.
> $w=\Sigma^{-1}\mathbf 1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)$.
?recall Minimum variance and its multiplier
From memory: derive the fully invested minimum-variance portfolio, interpret the first-order condition, and show what the multiplier equals.
* Writes the Lagrangian and $\Sigma w=\nu\mathbf 1$
* Interprets it: equal covariance of every asset with the portfolio
* Applies the budget constraint to get the weights
* Shows $\nu=1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)$, the minimum variance itself
> $\nabla(\tfrac12w^\top\Sigma w)=\nu\nabla(\mathbf 1^\top w)$ gives $\Sigma w=\nu\mathbf 1$. If any covariance were lower, shifting weight there would cut risk. Then $w=\nu\Sigma^{-1}\mathbf 1$ and the budget fixes $\nu=1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)$. Multiplying the condition by $w^\top$ gives $w^\top\Sigma w=\nu$.
