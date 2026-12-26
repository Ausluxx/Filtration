---
title: NumPy, vectorisation and shapes
mins: 85
sum: Compute with whole arrays. Shapes, axes, broadcasting and random numbers, and how to make a simulation dozens of times faster without changing its answer.
pre: python-core, linear-algebra
out: Predict the shape of any array expression; Replace loops by broadcasting; Know when not to vectorise
read: quantecon ~ The NumPy lecture and the lecture on parallelisation and vectorisation. | scipylec ~ Short chapters for practice.
---
## Problem | The same simulation, forty times faster

You want 100,000 paths of 252 daily returns. Written as two nested Python loops that is 25 million steps, and several seconds of waiting. Written with arrays it takes a fraction of a second. The numbers are the same.

Speed is only half of the gain. `paths[:, -1].mean()` reads like the mathematics: average the last column. Loops hide the idea among counters. But arrays bring their own bug: operations on the *wrong axis* run without complaint and give plausible numbers.

## Mathematics | Arrays, axes and broadcasting

An `ndarray` is a block of numbers of one type together with a **shape**. A shape `(100000, 252)` has two axes: axis 0 runs down the paths, axis 1 along the days.

:::def Reductions and axes
`x.sum(axis=k)` adds along axis `k`, and that axis disappears. For shape `(paths, days)`, `sum(axis=1)` gives one total per path and `mean(axis=0)` gives one average per day.
:::

:::thm Broadcasting
To combine two arrays, NumPy aligns their shapes **from the right**. Two dimensions are compatible if they are equal or if one of them is 1. A dimension of 1, or a missing one, is stretched to match.
:::

| Left | Right | Result |
|---|---|---|
| `(1000, 252)` | `(252,)` | `(1000, 252)`: one value per day |
| `(1000, 252)` | `(1000, 1)` | `(1000, 252)`: one value per path |
| `(1000, 252)` | `(1000,)` | error |
| `(5, 1)` | `(1, 7)` | `(5, 7)`: a grid |

`x[:, None]` inserts a new axis of length 1, which is how you turn a vector into a column. Three kinds of product are easy to confuse: `a * b` multiplies element by element, `a @ b` is the matrix product, and `np.outer(a, b)` builds a table.

## Derivation | Turning a loop into array operations

:::derive GBM paths without a loop
-- Write the loop
$S_{i+1}=S_i\exp(m+v z_i)$, with $m=(\mu-\tfrac12\sigma^2)\Delta t$ and $v=\sigma\sqrt{\Delta t}$. Each step uses the previous one, so it seems to need a loop.
-- Take logarithms
$\ln S_n=\ln S_0+\sum_{i<n}(m+vz_i)$. A running product has become a running **sum**.
-- Recognise a library operation
A running sum along time is `cumsum(axis=1)`. So `S0*np.exp((m + v*z).cumsum(axis=1))` computes every path at once.
-- Know when this fails
If the volatility depends on the price, $\ln S$ is no longer a sum of independent terms. Then loop over *time* and vectorise over *paths*: 252 steps of 100,000 numbers each is still fast.
:::

:::derive What does an operation cost?
-- Count memory
An array of $10^5\times252$ doubles takes $10^5\times252\times8$ bytes, about 200 MB.
-- Count temporaries
`a*b + c` creates a hidden array for `a*b`. In a long expression, several exist at once.
-- Choose a chunk size
If memory is short, simulate 10,000 paths at a time and add up sums and sums of squares. The mean and the standard error need nothing else.
:::

## Worked example | Predict shapes before you run

Let `R` have shape `(819, 12)`: months by industries. Let `w` have shape `(12,)`.

1. `R @ w` has shape `(819,)`: one portfolio return per month.
2. `R.mean(axis=0)` has shape `(12,)`: one average per industry.
3. `R - R.mean(axis=0)` has shape `(819, 12)`. The means line up with the last axis, as intended.
4. `R - R.mean(axis=1)` fails: `(819, 12)` against `(819,)`. Write `R.mean(axis=1, keepdims=True)`.
5. If `R` had shape `(12, 12)`, line 4 would run and silently subtract the wrong thing.

Number 5 is the reason for the rule: never test array code with square arrays.

## Experiment | See the axes

:::fig broadcast

Choose two shapes and an operation. Before you look at the answer, say aloud which axes will be stretched.

## Python | Shapes in action

```python Loop against vector, same random numbers
import numpy as np, time
S0, mu, sig, n, N = 100., .07, .2, 252, 4000
dt = 1/n; m, v = (mu - sig**2/2)*dt, sig*np.sqrt(dt)
z = np.random.default_rng(1).standard_normal((N, n))

t = time.perf_counter()
slow = np.zeros((N, n))
for i in range(N):
    s = S0
    for j in range(n):
        s = s*np.exp(m + v*z[i, j]); slow[i, j] = s
t1 = time.perf_counter() - t

t = time.perf_counter()
fast = S0*np.exp((m + v*z).cumsum(axis=1))
t2 = time.perf_counter() - t
print(f"loop {t1:.2f} s, vectorised {t2:.3f} s, ratio {t1/t2:.0f}")
print("largest relative difference", np.abs(fast/slow - 1).max())
```

```python Broadcasting a pricing grid
import filtration as fl
strikes = np.arange(80, 121, 10)[:, None]         # (5, 1)
vols = np.array([.1, .2, .3])[None, :]            # (1, 3)
grid = fl.bs_price(100., strikes, .5, .03, vols)  # (5, 3), no loop
print(grid.round(3))
```

```python Boolean masks and conditional logic
S = fast[:, -1]
payoff = np.where(S > 110, S - 110, 0.0)          # vectorised if/else
print("share in the money", (S > 110).mean(), "  average payoff", payoff.mean().round(3))
knocked = (fast < 85).any(axis=1)                 # did the path ever touch 85?
print("knocked out", knocked.mean(), "  payoff of the survivors", np.where(knocked, 0, payoff).mean().round(3))
```

## Validation | Tests that catch axis errors

```python Known moments, reproducibility, and a deliberate mistake
rng = np.random.default_rng(42)
R = rng.normal([.01, .02, .03], [.1, .2, .3], size=(200_000, 3))     # different mean per column
print("column means", R.mean(axis=0).round(3), " (truth .01 .02 .03)")
print("column sds  ", R.std(axis=0, ddof=1).round(3))
print("wrong axis gives shape", R.mean(axis=1).shape)

a = np.random.default_rng(7).normal(size=3); b = np.random.default_rng(7).normal(size=3)
print("same seed, same numbers:", (a == b).all())
view = R[:, 0]; view[0] = 99.0
print("a slice is a view, so R changed too:", R[0, 0])
```

Give every column a *different* known answer. If all columns had the same mean, averaging over the wrong axis could not be noticed.

## Interpretation | When to stop optimising

- **Clear first, fast second.** Vectorise the inner loop that takes the time and leave the rest readable.
- **Loop over the short axis.** 252 time steps in Python around 100,000 paths in NumPy is a good compromise.
- **Seed every experiment.** `default_rng(seed)` makes a result reproducible. Change the seed to see how much of the result is luck.

## Limits | What arrays hide

- **Silent stretching.** Broadcasting turns some mistakes into wrong answers. Assert shapes at the start of important functions.
- **Integers.** `np.array([1, 2])` holds integers. Assigning 0.5 into it stores 0.
- **NaN spreads.** One missing value makes a whole mean `nan`. `np.nanmean` ignores it, which may be worse if you do not know how many there are.

## Assessment

:::quiz numpy

=== questions
?mc np1 1 axes
`R` has shape `(days, assets)`. Which expression gives each asset's volatility?
* `R.std(axis=0)`
- `R.std(axis=1)`
- `R.std()`
- `R.std(axis=0).std()`
> Reducing along axis 0 removes the days and leaves one number per asset.
?mc np2 1 broadcasting
What is the shape of `np.ones((6, 1)) * np.ones(4)`?
* `(6, 4)`
- `(4, 6)`
- `(6, 1)`
- An error
> Align from the right: `(6, 1)` with `(4,)`, treated as `(1, 4)`. Both ones are stretched.
?mc np3 1 views
After `y = x[:3]; y[0] = 0`, what happens to the array `x`?
* `x[0]` becomes 0, because a slice shares memory
- Nothing, because slices are copies
- `x` loses its first three elements
- Python raises an error about read-only data
> Basic slicing returns a view. Use `x[:3].copy()` for an independent array.
?num np4 memory | 50000*365*8/1e6 | 0.5
How many megabytes ($10^6$ bytes) does a float64 array of 50,000 paths by 365 days need?
> $50{,}000\times365\times8=146$ million bytes.
?num np5 broadcasting | 7*5*3 | 0.1
`a` has shape `(7, 1, 3)` and `b` has shape `(5, 1)`. How many elements does `a + b` have?
> Aligned from the right: `(7,1,3)` and `(1,5,1)` give `(7,5,3)`, which is 105 elements.
?code np6 3 vectorisation | Maximum drawdown without a loop
Write `max_drawdown(prices)` for an array of shape `(paths, days)`. For each path return the largest fall from a previous peak, as a positive fraction. Use no Python loop.
```starter
import numpy as np

def max_drawdown(prices):
    # your code here
    ...
```
```tests
import numpy as np
def test_hand():
    "A path worked by hand: 100, 120, 90, 110, 80 falls by a third"
    got = max_drawdown(np.array([[100, 120, 90, 110, 80.]])); assert got is not None and np.allclose(got, [1/3]), f"got {got}"
def test_rising():
    "A rising path has no drawdown"
    assert np.allclose(max_drawdown(np.array([[1., 2, 3], [5, 5, 5]])), 0)
def test_shape_and_value():
    "One number per path, equal to a slow loop"
    p = np.exp(np.random.default_rng(0).normal(0, .02, (40, 100)).cumsum(1)); got = max_drawdown(p); assert got.shape == (40,), f"shape {got.shape}"
    slow = [max(1 - row[j]/row[:j+1].max() for j in range(100)) for row in p]; assert np.allclose(got, slow)
def test_no_loop():
    "No Python loop"
    assert "for " not in SOURCE and "while " not in SOURCE
```
```sol
import numpy as np

def max_drawdown(prices):
    peak = np.maximum.accumulate(prices, axis=1)
    return (1 - prices / peak).max(axis=1)
```
! `np.maximum.accumulate(x, axis=1)` is the running maximum.
?code np7 4 broadcasting | Debug: standardising on the wrong axis
`zscores` should standardise each month across stocks: every row should have mean 0 and standard deviation 1. It passes a quick test with a square matrix and is wrong everywhere else. Find the error.
```starter
import numpy as np

def zscores(X):
    """X has shape (months, stocks). Standardise within each month."""
    return (X - X.mean(axis=0)) / X.std(axis=0)
```
```tests
import numpy as np
X = np.random.default_rng(1).normal(2, 3, (24, 50)) * np.linspace(1, 5, 24)[:, None]
def test_rows():
    "Every month has mean 0 and standard deviation 1"
    Z = zscores(X); assert np.allclose(Z.mean(axis=1), 0, atol=1e-12), "row means are not zero"; assert np.allclose(Z.std(axis=1), 1)
def test_shape():
    "The shape is unchanged"
    assert zscores(X).shape == X.shape
def test_rank():
    "The order of stocks within a month is unchanged"
    assert (zscores(X).argsort(1) == X.argsort(1)).all()
```
```sol
import numpy as np

def zscores(X):
    m = X.mean(axis=1, keepdims=True)      # (months, 1), so it lines up with the rows
    s = X.std(axis=1, keepdims=True)
    return (X - m) / s
```
! Which axis should disappear? Then make the result line up again with `keepdims=True`.
?card
State the broadcasting rule.
> Align shapes from the right. Dimensions must be equal or one of them must be 1 (or missing), and that one is stretched.
?card
For shape `(paths, days)`, what do `mean(axis=0)` and `mean(axis=1)` return?
> `axis=0`: the average over paths, one number per day. `axis=1`: the average over days, one number per path.
?card
When can a time loop be replaced by `cumsum`?
> When the recursion becomes additive after a transformation with increments that do not depend on the current state, such as log prices in GBM.
