---
title: Eigenvalues, covariance and principal components
mins: 100
sum: The directions in which a matrix only stretches. They reveal the independent sources of risk in a market and explain why optimisers go wrong.
pre: linear-algebra
out: Compute eigenvalues by hand for a two-asset covariance matrix; Derive principal components as variance-maximising portfolios; Diagnose an ill-conditioned or impossible covariance matrix
read: mit1806 ~ Lectures 21 to 29: eigenvalues, symmetric matrices, positive definiteness, the singular value decomposition. | mit18642 ~ The principal components lecture, applied to yield curves.
---
## Problem | How many bets do you really have?

A portfolio holds twelve industry funds. Is it diversified? Counting names is misleading, because the funds move together. What you want to know is how many *independent* movements drive them, and how large each one is.

Data for twelve US industries from 1949 to 2017 give a blunt answer. One direction explains 69% of all variance. It is, almost exactly, the market. The next explains 7%. Twelve holdings, and mostly one bet.

The tool that extracts these directions is the eigenvalue decomposition. It also explains a famous failure: portfolio optimisers love the directions with the *smallest* eigenvalues, and those are the ones we measure worst.

## Mathematics | Directions a matrix does not turn

:::def Eigenvalue and eigenvector
A non-zero vector $v$ is an eigenvector of a square matrix $A$ with eigenvalue $\lambda$ if $Av=\lambda v$. The eigenvalues solve $\det(A-\lambda I)=0$.
:::

Most vectors are both turned and stretched by $A$. Eigenvectors are only stretched. For a covariance matrix we have much more structure.

:::thm Spectral theorem
A real symmetric matrix $\Sigma$ has real eigenvalues $\lambda_1\ge\dots\ge\lambda_n$ and orthonormal eigenvectors $v_1,\dots,v_n$. With $V=(v_1\cdots v_n)$ and $\Lambda=\operatorname{diag}(\lambda_i)$,
$$\Sigma=V\Lambda V^\top=\sum_{i=1}^n\lambda_i\,v_iv_i^\top,\qquad V^\top V=I.$$
:::

Three facts follow at once and are worth memorising.

1. $\Sigma$ is positive semi-definite exactly when every $\lambda_i\ge0$.
2. Powers and inverses act on eigenvalues only: $\Sigma^{-1}=V\Lambda^{-1}V^\top$ and $\Sigma^{1/2}=V\Lambda^{1/2}V^\top$.
3. The total variance is preserved: $\operatorname{tr}\Sigma=\sum\lambda_i$.

The **condition number** $\kappa=\lambda_{\max}/\lambda_{\min}$ measures how much a small error in $b$ can grow in the solution of $\Sigma x=b$. A rule of thumb: you lose about $\log_{10}\kappa$ digits.

:::def Principal components
If returns $r$ have covariance $\Sigma=V\Lambda V^\top$, the components $z=V^\top r$ are uncorrelated and $\Var(z_i)=\lambda_i$. The columns of $V$ are portfolios. $\lambda_i/\sum_j\lambda_j$ is the share of variance that component $i$ explains.
:::

## Derivation | The riskiest portfolio is an eigenvector

:::derive Principal components from a maximisation
-- Set up the problem
Which portfolio $w$ of unit length has the largest variance? Maximise $w^\top\Sigma w$ subject to $w^\top w=1$. Without the constraint you could simply scale up.
-- Write the Lagrangian and differentiate
$$L=w^\top\Sigma w-\lambda(w^\top w-1),\qquad\nabla_wL=2\Sigma w-2\lambda w=0.$$
-- Recognise the condition
$\Sigma w=\lambda w$: the candidates are exactly the eigenvectors.
-- Pick the best one
At an eigenvector the variance is $w^\top\Sigma w=\lambda w^\top w=\lambda$. So the maximum variance is $\lambda_1$, attained at $v_1$.
-- Repeat with a new constraint
Among portfolios perpendicular to $v_1$ the same argument gives $v_2$, and so on. Perpendicular here also means uncorrelated: $v_1^\top\Sigma v_2=\lambda_2v_1^\top v_2=0$.
:::

:::derive Two assets with equal volatility
-- Write the matrix
$$\Sigma=\sigma^2\begin{pmatrix}1&\rho\\\rho&1\end{pmatrix}.$$
-- Solve the characteristic equation
$(\sigma^2-\lambda)^2=\rho^2\sigma^4$, so $\lambda=\sigma^2(1\pm\rho)$.
-- Find the eigenvectors
$\lambda_1=\sigma^2(1+\rho)$ goes with $(1,1)/\sqrt2$ and $\lambda_2=\sigma^2(1-\rho)$ with $(1,-1)/\sqrt2$. The two independent bets are "both together" and "one against the other".
-- Read the condition number
$\kappa=(1+\rho)/(1-\rho)$. At $\rho=0.6$ it is 4. At $\rho=0.99$ it is 199. Highly correlated assets make the long-short direction look almost riskless.
:::

## Worked example | Two assets by hand

Take volatilities 15% and 20% with correlation 0.6. The covariance is $0.6(0.15)(0.20)=0.018$, so

$$\Sigma=\begin{pmatrix}0.0225&0.0180\\0.0180&0.0400\end{pmatrix}.$$

The trace is $0.0625$ and the determinant is $0.0225(0.04)-0.018^2=0.000576$. The eigenvalues solve $\lambda^2-0.0625\lambda+0.000576=0$:

$$\lambda=\frac{0.0625\pm\sqrt{0.0625^2-4(0.000576)}}{2}=0.05126,\ 0.01124.$$

They add to 0.0625, as they must. From $(\Sigma-\lambda_1I)v=0$, $v_1\propto(0.0180,\ 0.05126-0.0225)=(0.0180,0.02876)$, which normalises to $(0.530,0.848)$. The first component is long both assets, tilted to the riskier one, and carries $0.05126/0.0625=82\%$ of the variance.

## Experiment | Stretch the ellipse

:::fig eigen-ellipse

Raise the correlation and watch the ellipse collapse to a line. The short axis is the hedge portfolio. A small change in correlation from 0.98 to 0.99 halves its variance, although no one could measure that change reliably.

## Python | The factors behind twelve industries

```python Principal components of US industries, 1949 to 2017
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
f = fl.load("french_monthly")
ind = f.loc[:, "NoDur":"Other"]
S = ind.cov().values * 12
lam, V = np.linalg.eigh(S)                 # eigh: for symmetric matrices, ascending order
lam, V = lam[::-1], V[:, ::-1]
V *= np.sign(V.sum(axis=0))                # the sign of an eigenvector is arbitrary: fix it
print("share of variance", (lam/lam.sum())[:4].round(3))
print("correlation of component 1 with the market", np.corrcoef(ind @ V[:, 0], f.MktRF)[0, 1].round(3))
pd.DataFrame(V[:, :3], index=ind.columns, columns=["PC1", "PC2", "PC3"]).round(2)
```

All weights in the first component have the same sign: it is a market portfolio. The second is long energy and utilities against business equipment. It was not told about industries. It found the contrast in the covariances alone.

```python Building correlated returns from independent ones
rng = np.random.default_rng(4)
L = np.linalg.cholesky(S)                  # S = L L'
z = rng.standard_normal((200_000, 12))
r = z @ L.T                                # Cov(r) = L I L' = S
print("largest error in simulated covariance", np.abs(np.cov(r.T) - S).max().round(5))
```

## Validation | Is this a legitimate covariance matrix?

```python Reconstruction, orthogonality, and a matrix that cannot exist
print("reconstruction ", np.abs(V @ np.diag(lam) @ V.T - S).max())
print("orthonormal    ", np.abs(V.T @ V - np.eye(12)).max())
print("trace          ", S.trace() - lam.sum())

bad = np.array([[1, .9, .1], [.9, 1, .9], [.1, .9, 1]])     # three plausible-looking correlations
print("eigenvalues of the 'correlation' matrix", np.linalg.eigvalsh(bad).round(3))
w = np.linalg.eigh(bad)[1][:, 0]
print("a portfolio with negative variance:", w.round(2), (w @ bad @ w).round(3))
```

Each number in the bad matrix is a possible correlation, but they cannot all hold together. If A moves with B and B with C, then A must move with C. Matrices like this appear when correlations are typed by hand, stressed one at a time, or estimated from histories of different length.

## Interpretation | Why optimisers chase noise

The minimum-variance and tangency portfolios both involve $\Sigma^{-1}$. In eigenvector coordinates, $\Sigma^{-1}\mu=\sum_i\frac{v_i^\top\mu}{\lambda_i}v_i$. The *smallest* eigenvalues receive the *largest* weights. Those directions are near-perfect hedges in the sample, and the sample overstates how good they are. A remedy is to shrink the eigenvalues towards each other, or to impose weight limits, which does something similar.

Principal components are used for hedging a curve with three trades instead of thirty, for risk reports, and for removing the market before looking for something subtler.

## Limits | What the decomposition does not know

- **It ranks by variance, not by reward.** A component that explains 1% of the variance may carry most of the expected return.
- **It depends on units.** Mixing an asset in percent with one in basis points changes the answer. Decide between the covariance and the correlation matrix deliberately.
- **Components need not mean anything.** The first is usually the market. Later ones are often unstable from one decade to the next.
- **It is linear and static.** Correlations rise in crises, and one decomposition averages over calm and panic.

## Assessment

:::quiz eigen

=== questions
?mc eg1 1 eigenvectors
What does the second eigenvector of a covariance matrix represent?
* The highest-variance portfolio among those uncorrelated with the first component
- The second most volatile asset in the data set
- The portfolio with the second highest expected return
- The direction in which variance is smallest
> Each component maximises variance subject to being perpendicular to the previous ones. Expected returns play no part.
?mc eg2 1 positive definiteness
A stressed correlation matrix has eigenvalues 2.4, 0.7 and −0.1. What is the consequence?
* Some portfolio would have negative variance, so the matrix is impossible
- The third asset is negatively correlated with the others
- The matrix is valid but the third component should be ignored
- The volatilities were entered with the wrong sign
> For the eigenvector $v$ with $\lambda=-0.1$, $v^\top Cv=-0.1<0$. No set of random variables has such a matrix.
?mc eg3 1 conditioning
A mean-variance optimiser uses $\Sigma^{-1}\mu$. Which errors in $\Sigma$ hurt it most?
* Errors in the smallest eigenvalues, because they are inverted
- Errors in the largest eigenvalue, because it carries most variance
- Errors in the trace, because it scales every weight
- Errors in the eigenvectors' signs, because they flip positions
> The inverse has eigenvalues $1/\lambda_i$. If a small $\lambda$ is underestimated by half, the position in that direction doubles. Signs cancel in $v_iv_i^\top$.
?num eg4 eigenvalues | 0.04*(1+0.75)/(2*0.04) | 0.002
Two assets have the same volatility of 20% and correlation 0.75. What share of total variance does the first principal component explain, as a decimal?
> $\lambda_1=\sigma^2(1+\rho)$ and the trace is $2\sigma^2$, so the share is $(1+\rho)/2=0.875$.
?expr eg5 conditioning | r | (1+r)/(1-r)
Give the condition number of a two-asset correlation matrix with correlation $r>0$.
> The eigenvalues are $1+r$ and $1-r$.
?num eg6 diversification | 1/(0.6**2+0.2**2+0.1**2+0.1**2) | 0.02
The shares of variance explained by four components are 0.6, 0.2, 0.1 and 0.1. The *effective number of bets* is defined as one over the sum of squared shares. What is it?
> $1/(0.36+0.04+0.01+0.01)=2.38$. Four components, but fewer than two and a half equal bets.
?code eg7 4 positive definiteness | Debug: repairing a correlation matrix
`nearest_corr` should clip negative eigenvalues to a small floor and return a valid correlation matrix: symmetric, ones on the diagonal, no negative eigenvalues. The version below returns something that is not a correlation matrix. Find what is missing.
```starter
import numpy as np

def nearest_corr(C, floor=1e-6):
    lam, V = np.linalg.eigh(C)
    lam = np.maximum(lam, floor)
    return V @ np.diag(lam) @ V.T
```
```tests
import numpy as np
bad = np.array([[1, .9, .1], [.9, 1, .9], [.1, .9, 1]])
def test_diagonal():
    "The diagonal is exactly one"
    d = np.diag(nearest_corr(bad)); assert np.allclose(d, 1), f"diagonal is {d.round(3)}"
def test_psd():
    "No negative eigenvalue"
    e = np.linalg.eigvalsh(nearest_corr(bad)); assert e.min() > -1e-10, f"smallest eigenvalue {e.min():.2e}"
def test_symmetric():
    "Symmetric"
    A = nearest_corr(bad); assert np.allclose(A, A.T)
def test_valid_unchanged():
    "A valid matrix comes back unchanged"
    G = np.array([[1, .3], [.3, 1.]]); assert np.allclose(nearest_corr(G), G)
```
```sol
import numpy as np

def nearest_corr(C, floor=1e-6):
    lam, V = np.linalg.eigh(C)
    A = V @ np.diag(np.maximum(lam, floor)) @ V.T
    d = np.sqrt(np.diag(A))
    return A / np.outer(d, d)          # raising eigenvalues raised the variances: rescale to one
```
! Clipping raises the trace. What are the diagonal entries of a correlation matrix?
?open eg8 principal components
A colleague hedges a 12-industry portfolio by trading only the first principal component and reports that "69% of the risk is gone". Assess the claim.
* Distinguishes the share of total variance across assets from the share of variance of this portfolio
* Notes that the portfolio's own exposure to each component matters
* Notes that the hedge is estimated in sample and components drift over time
* Proposes an out-of-sample test comparing hedged and unhedged variance
* Mentions the remaining components or idiosyncratic risk, with an example such as energy
> The 69% is an average over all twelve industries. The variance of a specific portfolio $w$ is $\sum\lambda_i(v_i^\top w)^2$, so the part removed is $\lambda_1(v_1^\top w)^2$ relative to that sum. For an equal-weighted portfolio it may be above 90%, and for a long-energy, short-technology position almost nothing. The loadings also come from the past. Estimate the hedge on data up to each month, apply it to the next, and compare the variance of hedged and unhedged returns. Report what is left and which component it belongs to.
?card
Eigenvalues and eigenvectors of $\sigma^2\begin{pmatrix}1&\rho\\\rho&1\end{pmatrix}$?
> $\sigma^2(1+\rho)$ with $(1,1)/\sqrt2$, and $\sigma^2(1-\rho)$ with $(1,-1)/\sqrt2$.
?card
Why does mean-variance optimisation amplify estimation error? Answer with eigenvalues.
> $\Sigma^{-1}\mu=\sum(v_i^\top\mu/\lambda_i)v_i$. The smallest eigenvalues, which are the worst estimated, get the largest weights.
?card
How do you simulate normal returns with covariance $\Sigma$?
> Find $L$ with $LL^\top=\Sigma$ (Cholesky), draw independent standard normals $z$, and use $r=Lz$.
?recall Derive the first principal component
From memory: show that the unit-length portfolio with the largest variance is an eigenvector, and find its variance.
* States the constrained problem and why the constraint is needed
* Writes the Lagrangian and its gradient
* Identifies $\Sigma w=\lambda w$
* Shows that the variance equals $\lambda$, so the largest eigenvalue wins
> Maximise $w^\top\Sigma w$ with $w^\top w=1$, since otherwise scaling makes variance unbounded. The first-order condition $2\Sigma w=2\lambda w$ says that $w$ is an eigenvector. Then $w^\top\Sigma w=\lambda$, so choose the largest eigenvalue. The next component repeats the problem in the space perpendicular to the first.
