---
title: Vectors, matrices and linear systems
mins: 100
sum: The algebra of many things at once: portfolios, cash flows and regressions written as one equation, solved by elimination and by projection.
pre: 
out: Write a portfolio, a bond market and a regression in matrix form; Solve a linear system by elimination and say when it has no unique solution; Derive least squares as a projection
read: mit1806 ~ Lectures 1 to 16: elimination, the four subspaces, projection. Do the exam problems. | quantecon ~ The linear algebra lecture, for the same ideas in NumPy.
---
## Problem | Three bonds hide three prices

Three government bonds trade today. A one-year zero-coupon bond paying 100 costs 96.00. A two-year bond with a 5% annual coupon costs 98.50. A three-year bond with a 6% annual coupon costs 99.00. A client wants a price for a different bond: three years, 4% coupon.

The bond you need does not trade. But every bond is a bundle of simpler promises, "one unit of money at the end of year $k$". If you knew the price $d_k$ of each simple promise, you could price *any* bond by adding up. The three market prices give three equations in the three unknowns $d_1,d_2,d_3$. That is a linear system, and solving it is the first real computation in fixed income.

The same structure returns everywhere. A hedge is a linear system: choose positions so that payoffs match in every state. A regression is a linear system with too many equations. Portfolio risk is a matrix sandwiched between two copies of a vector.

## Mathematics | Definitions you will use every day

A **vector** $x\in\R^n$ is an ordered list of $n$ numbers. We write it as a column. In finance it is a list of holdings, of returns, or of prices. A **matrix** $A\in\R^{m\times n}$ has $m$ rows and $n$ columns.

:::def Matrix product
For $A\in\R^{m\times n}$ and $B\in\R^{n\times k}$ the product $AB\in\R^{m\times k}$ has entries
$$(AB)_{ij}=\sum_{l=1}^nA_{il}B_{lj}.$$
The inner dimensions must match. In general $AB\ne BA$. The transpose reverses the order: $(AB)^\top=B^\top A^\top$.
:::

There are two useful ways to read $Ax$. By **rows**, each entry is a dot product: the value of one bond is its cash flows times the discount factors. By **columns**, $Ax=x_1a_1+\dots+x_na_n$ is a mixture of the columns: the payoff of a portfolio is a mixture of the payoffs of its assets.

The quantities that matter most are these.

| Object | Matrix form | Meaning |
|---|---|---|
| Portfolio return | $w^\top r$ | weights times returns |
| Portfolio variance | $w^\top\Sigma w$ | every pair of assets, weighted twice |
| Bond prices | $p=Cd$ | cash-flow matrix times discount factors |
| Regression | $y=X\beta+\varepsilon$ | data explained by columns of $X$ |

:::def Rank and invertibility
The **rank** of $A$ is the number of linearly independent columns. A square $A$ is **invertible** when its rank is full. Then $Ax=b$ has exactly one solution for every $b$, written $x=A^{-1}b$. Otherwise there is either no solution or infinitely many.
:::

In market terms, full column rank means that no asset is a combination of the others. Full row rank means that every payoff can be replicated: the market is **complete**.

A symmetric matrix $\Sigma$ is **positive semi-definite** when $x^\top\Sigma x\ge0$ for all $x$. Every covariance matrix has this property, because $x^\top\Sigma x$ is the variance of a portfolio and variance cannot be negative.

## Derivation | Elimination, and then projection

:::derive Solving a triangular and a general system
-- Triangular systems solve themselves
If $L$ is lower triangular with non-zero diagonal, $Lx=b$ gives $x_1=b_1/L_{11}$ and then, one row at a time,
$$x_i=\frac{1}{L_{ii}}\Big(b_i-\sum_{j<i}L_{ij}x_j\Big).$$
This is **forward substitution**. It costs about $n^2$ operations. Bootstrapping a yield curve is exactly this.
-- Reduce a general system to a triangular one
Subtracting a multiple of one equation from another does not change the solution. Use the first equation to remove $x_1$ from all later ones, the second to remove $x_2$ from those below it, and so on. The multipliers are stored in a lower-triangular matrix $L$ and the result is an upper-triangular $U$:
$$PA=LU.$$
$P$ reorders the rows so that we never divide by a tiny number.
-- Solve twice
$Ax=b$ becomes $Ly=Pb$ and then $Ux=y$. Factoring costs about $\tfrac23n^3$ operations and each solve only $2n^2$. With many right-hand sides, factor once.
-- See what can go wrong
If a pivot is exactly zero and no row swap helps, the matrix is singular: one equation repeats the others. If a pivot is merely tiny, the answer exists but is unreliable. The next lesson measures this with the condition number.
:::

A regression has more equations than unknowns, and usually no exact solution. The best we can do is to get as close as possible.

:::derive Least squares as a projection
-- State the goal
Choose $\beta$ to minimise the squared length of the residual, $\|y-X\beta\|^2$.
-- Use geometry instead of calculus
The vectors $X\beta$ fill a flat subspace, the column space of $X$. The closest point of a flat subspace to $y$ is found by dropping a perpendicular. So the residual $e=y-X\hat\beta$ must be at right angles to every column of $X$:
$$X^\top(y-X\hat\beta)=0.$$
-- Solve the normal equations
$$X^\top X\hat\beta=X^\top y\quad\Longrightarrow\quad\hat\beta=(X^\top X)^{-1}X^\top y.$$
$X^\top X$ is invertible exactly when the columns of $X$ are independent.
-- Check that it is a minimum
For any other $b$, $y-Xb=e+X(\hat\beta-b)$. The two pieces are perpendicular, so by Pythagoras $\|y-Xb\|^2=\|e\|^2+\|X(\hat\beta-b)\|^2\ge\|e\|^2$.
:::

## Worked example | From three bonds to any bond

Put the cash flows in the rows of a matrix and the prices in a vector:

$$\underbrace{\begin{pmatrix}100&0&0\\5&105&0\\6&6&106\end{pmatrix}}_{C}\begin{pmatrix}d_1\\d_2\\d_3\end{pmatrix}=\begin{pmatrix}96.00\\98.50\\99.00\end{pmatrix}.$$

The matrix is already triangular, so solve from the top.

1. $d_1=96/100=0.9600$.
2. $d_2=(98.50-5(0.96))/105=93.70/105=0.8924$.
3. $d_3=(99.00-6(0.96)-6(0.8924))/106=87.886/106=0.8291$.

The client's bond pays 4, 4 and 104, so its price is $4(0.96+0.8924+0.8291)+100(0.8291)=93.64$. If someone quotes 95 for it, you can sell it, buy the replicating combination of the three traded bonds, and keep the difference.

**A portfolio.** Three assets have weights $w=(0.5,0.3,0.2)^\top$ and annual covariance matrix

$$\Sigma=\begin{pmatrix}0.0400&0.0180&0.0060\\0.0180&0.0900&0.0120\\0.0060&0.0120&0.0225\end{pmatrix}.$$

First $\Sigma w=(0.0266,\,0.0384,\,0.0111)^\top$: the covariance of each asset with the portfolio. Then $w^\top\Sigma w=0.5(0.0266)+0.3(0.0384)+0.2(0.0111)=0.02704$, a volatility of 16.4%. The three products 0.0133, 0.0115 and 0.0022 already tell you where the risk comes from.

## Experiment | A projection you can move

:::fig projection

Move the slope away from the least-squares value and watch the residuals. At the best line the residuals are uncorrelated with $x$. Any correlation left over would be an invitation to improve the fit.

## Python | Solve, do not invert

```python A bond market as a linear system
import numpy as np
C = np.array([[100, 0, 0], [5, 105, 0], [6, 6, 106.]])
p = np.array([96, 98.5, 99])
d = np.linalg.solve(C, p)                 # discount factors
print("discount factors", d.round(4))
print("price of the 4% bond", round(np.array([4, 4, 104]) @ d, 2))

# which holdings of the three bonds replicate the 4% bond? Match cash flows: C.T @ h = target
h = np.linalg.solve(C.T, np.array([4, 4, 104.]))
print("holdings", h.round(4), "cost", round(h @ p, 2))
```

The two prices agree. The first adds up discounted cash flows. The second is the cost of a hedge. Their equality, $c^\top C^{-1}p$ computed in either order, is the simplest statement of pricing by replication.

```python Least squares three ways
rng = np.random.default_rng(0)
x = rng.normal(size=250)
y = 0.3 + 1.2*x + rng.normal(scale=0.5, size=250)
X = np.column_stack([np.ones(250), x])
b1 = np.linalg.solve(X.T @ X, X.T @ y)        # normal equations
b2 = np.linalg.lstsq(X, y, rcond=None)[0]     # orthogonal factorisation, more stable
Q, R = np.linalg.qr(X); b3 = np.linalg.solve(R, Q.T @ y)
print(b1.round(6), b2.round(6), b3.round(6))
e = y - X @ b1
print("residuals against the columns of X:", (X.T @ e).round(12))
```

Write `np.linalg.solve(A, b)` and not `np.linalg.inv(A) @ b`. Solving is about three times cheaper and loses fewer digits.

## Validation | Four checks for any linear solve

```python Residual, reconstruction, limit case, independent method
rng = np.random.default_rng(1)
A = rng.normal(size=(50, 50)); x_true = rng.normal(size=50); b = A @ x_true
x = np.linalg.solve(A, b)
print("1 residual        ", np.abs(A @ x - b).max())
print("2 known solution  ", np.abs(x - x_true).max())
print("3 identity matrix ", np.abs(np.linalg.solve(np.eye(50), b) - b).max())

def solve_lower(L, b):
    """Forward substitution."""
    x = np.zeros(len(b))
    for i in range(len(b)):
        x[i] = (b[i] - L[i, :i] @ x[:i]) / L[i, i]
    return x
print("4 own algorithm   ", np.abs(solve_lower(C, p) - d).max())
```

A small residual is necessary and not sufficient. When $A$ is nearly singular, a very wrong $x$ can still give $Ax\approx b$.

## Interpretation | What the algebra says about markets

- **Prices are linear.** If two packages have the same cash flows they must have the same price. The law of one price is the statement that $p=Cd$ has a solution.
- **Redundant assets are free hedges.** When there are more bonds than payment dates, the system is over-determined. The bonds that do not fit are the ones to investigate: rich, cheap, or misquoted.
- **Regression residuals are hedged returns.** If $y$ is a stock and $X$ holds factor returns, $\hat\beta$ is the hedge ratio, and the residual is what is left after hedging.

## Limits | Where linear thinking breaks

- **Different inputs, same fit.** With nearly collinear columns, very different $\hat\beta$ give almost the same residuals. The forecast is fine and the coefficients are meaningless.
- **Options are not linear.** Their payoffs bend. Linear algebra still applies, but one state at a time, as in a tree.
- **Prices have spreads.** With bid and ask prices the equalities become inequalities, and the problem becomes linear programming.

## Assessment

:::quiz linear-algebra

=== questions
?mc la1 1 matrix form
A bond price is written $p=Cd$. What does column $j$ of $C$ contain?
* The cash flows that all bonds pay at date $j$
- All cash flows of bond $j$ over its life
- The discount factors for date $j$ across bonds
- The price of a claim paying one unit at date $j$
> Rows are bonds and columns are dates. Reading by columns, $p$ is a mixture of the date columns with weights $d_j$.
?mc la2 1 rank
Three assets are traded in a world with four possible future states. Which statement is correct?
* Some payoffs cannot be replicated, whatever the prices
- Every payoff can be replicated if prices are fair
- Every payoff can be replicated if no asset is redundant
- No payoff can be replicated without a fourth asset
> The payoff matrix has four rows and three columns, so its rank is at most three. Its columns span at most a three-dimensional part of the four-dimensional payoff space. The market is incomplete.
?mc la3 1 least squares
The residuals of a regression with an intercept have mean zero because
* they are perpendicular to the column of ones
- the errors are assumed to be normal
- the regressors have been standardised
- the sample is large enough for averages to vanish
> The normal equations say $X^\top e=0$. One column of $X$ is all ones, so $\sum e_i=0$ in every sample, whatever the distribution of the errors.
?num la4 linear systems | (102 - 4*0.97)/104 | 0.0005
A one-year zero paying 100 costs 97. A two-year bond paying a 4% annual coupon on 100 costs 102. What is the two-year discount factor?
> $4(0.97)+104\,d_2=102$, so $d_2=98.12/104=0.9435$.
?num la5 quadratic forms | (0.36*0.04 + 0.16*0.09 + 2*0.24*0.03)**0.5 | 0.0005
Weights are 0.6 and 0.4. The variances are 0.04 and 0.09 and the covariance is 0.03. What is the portfolio volatility, as a decimal?
> $w^\top\Sigma w=0.36(0.04)+0.16(0.09)+2(0.24)(0.03)=0.0432$, and the square root is 0.2078.
?expr la6 elimination | a,b,c,p,q | (q - c*p/a)/b
A one-year bond pays $a$ and costs $p$. A two-year bond pays $c$ after one year and $b$ after two, and costs $q$. Find the two-year discount factor.
> $d_1=p/a$. Then $c\,d_1+b\,d_2=q$ gives $d_2=(q-cp/a)/b$.
?code la7 3 linear systems | Bootstrap discount factors by forward substitution
Write `bootstrap(coupons, prices)` for annual-coupon bonds with face value 100 maturing after 1, 2, 3, … years. `coupons` are decimals. Return the array of discount factors. Do not call a linear solver.
```starter
import numpy as np

def bootstrap(coupons, prices):
    d = np.zeros(len(prices))
    # your code here
    return d
```
```tests
import numpy as np
def test_example():
    "Reproduces the three-bond example"
    got = bootstrap([0, .05, .06], [96, 98.5, 99]); assert np.allclose(got, [.96, .8923810, .8291105], atol=1e-6), f"got {got}"
def test_par():
    "Par bonds at one flat yield give 1/(1+y)^n"
    got = bootstrap([.04]*6, [100]*6); assert np.allclose(got, 1.04**-np.arange(1, 7.)), f"got {got}"
def test_reprices():
    "Your discount factors reprice a random set of bonds"
    rng = np.random.default_rng(3); c = rng.uniform(.01, .08, 10); p = rng.uniform(90, 110, 10); d = bootstrap(c, p); C = np.tril(np.outer(100*c, np.ones(10))) + 100*np.eye(10)
    assert np.allclose(C @ d, p)
def test_no_solver():
    "No library solver is used"
    assert "solve" not in SOURCE and "inv(" not in SOURCE, "write the substitution yourself"
```
```sol
import numpy as np

def bootstrap(coupons, prices):
    d = np.zeros(len(prices))
    for i, (c, p) in enumerate(zip(coupons, prices)):
        cf = 100 * c
        d[i] = (p - cf * d[:i].sum()) / (100 + cf)
    return d
```
! Bond $i$ pays the coupon at every earlier date and coupon plus face at its own maturity.
?open la8 replication
A desk has five liquid bonds and only four payment dates. The five prices are not consistent with any set of discount factors. Explain what this means algebraically, give two possible reasons, and describe how you would decide which bond to trade.
* States that the system is over-determined and $p$ is not in the column space of $C$
* Offers market explanations such as liquidity, tax, financing or stale quotes
* Proposes a least-squares fit and looks at residuals, or drops one bond at a time
* Weights residuals by bid-ask spread or by duration
* Notes that a mispricing must exceed trading and financing costs
> There are five equations and four unknowns, so generically no exact solution exists. The price vector lies outside the column space of the cash-flow matrix, which is an arbitrage in a frictionless world. In practice one bond may be illiquid, special in the financing market, or simply quoted late. Fit discount factors by weighted least squares, with weights that reflect the bid-ask spread, and rank bonds by residual relative to spread. Confirm by refitting without the suspect bond: a true outlier stays an outlier. Trade only if the residual exceeds the cost of buying the package, financing it and unwinding it.
?card
Read $Ax$ in two ways.
> By rows: each entry is the dot product of a row with $x$. By columns: a mixture of the columns of $A$ with weights $x_j$.
?card
State the normal equations and say what they mean geometrically.
> $X^\top(y-X\hat\beta)=0$: the residual is perpendicular to every regressor. $X\hat\beta$ is the projection of $y$ on the column space.
?card
Why solve $Ax=b$ and not compute $A^{-1}b$?
> It needs about a third of the work and gives smaller rounding errors. The inverse is rarely needed itself.
?recall Derive least squares by projection
From memory: derive $\hat\beta=(X^\top X)^{-1}X^\top y$ without calculus, and prove that it is a minimum.
* Says that $X\beta$ ranges over the column space
* States that the residual of the closest point is perpendicular to every column
* Writes and solves the normal equations, with the condition for invertibility
* Uses Pythagoras to show that any other choice has a longer residual
> The closest point to $y$ in a flat subspace leaves a residual perpendicular to that subspace, so $X^\top(y-X\hat\beta)=0$ and $\hat\beta=(X^\top X)^{-1}X^\top y$ when the columns are independent. For any $b$, $\|y-Xb\|^2=\|y-X\hat\beta\|^2+\|X(\hat\beta-b)\|^2$, because the two pieces are orthogonal, so no $b$ does better.
