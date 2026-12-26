## Problem | The code runs. Is it right?

You now have three ways to price the same option: a formula, a tree and a simulation. Each prints a number with many decimals. How do you know that any of them is correct, and how would you persuade a sceptical risk committee?

Pricing errors rarely announce themselves. A missing half in the drift, a day count of 252 where 365 was meant, or an off-by-one in a loop all give plausible prices and smooth charts. Banks have independent model-validation teams for this reason, and regulators expect them. This lesson teaches the method, and then tells the story of a real discrepancy found while building this platform.

## Mathematics | Errors have a size and an order

Every numerical answer differs from the truth for identifiable reasons:

$$\underbrace{V_{\text{code}}-V_{\text{market}}}_{\text{what you see}}=\underbrace{V_{\text{model}}-V_{\text{market}}}_{\text{model error}}+\underbrace{V_h-V_{\text{model}}}_{\text{discretisation}}+\underbrace{\hat V-V_h}_{\text{sampling, rounding}}+\text{bugs}.$$

**Verification** asks whether the code solves the model's equations. **Validation** asks whether the model suits the purpose. A perfect Black-Scholes implementation passes the first and can still fail the second.

:::def Order of convergence
A method with step size $h$ has order $p$ if its error behaves like $E(h)\approx Ch^p$. Then
$$\ln|E(h)|\approx\ln C+p\ln h,\qquad p\approx\log_2\frac{E(h)}{E(h/2)}.$$
On a log-log plot the errors lie on a line whose slope is the order.
:::

| Method | Error | Order | To halve the error |
|---|---|---|---|
| Monte Carlo | $n^{-1/2}$ | 0.5 | 4 times the paths |
| Binomial tree | $n^{-1}$, oscillating | 1 | 2 times the steps, 4 times the work |
| Crank-Nicolson PDE | $h^2$ | 2 | 1.4 times the grid in each direction |

The order is a fingerprint. Theory predicts it before you run anything, and a bug usually changes it. An implementation whose error *shrinks* but at the wrong rate is not finished.

## Derivation | Extracting more from what you already have

:::derive Richardson extrapolation
-- Write the error expansion at two step sizes
For a method of order $p$ with a smooth error, $V(h)=V+Ch^p+O(h^{p+1})$ and $V(h/2)=V+C\,h^p/2^p+O(h^{p+1})$.
-- Eliminate the leading error
Multiply the second by $2^p$, subtract the first, and divide:
$$V^*=\frac{2^pV(h/2)-V(h)}{2^p-1}=V+O(h^{p+1}).$$
-- Use the difference as an error estimate
$$V(h/2)-V\approx\frac{V(h)-V(h/2)}{2^p-1}.$$
You can estimate the error **without knowing the answer**. That is the everyday situation: if an exact price were available, you would not need the numerical method.
:::

:::derive Why the binomial error oscillates
-- Locate the kink
The payoff bends at $K$. In a tree, terminal nodes sit on a grid with spacing of order $\sigma\sqrt{T/n}$ in log price.
-- See how the kink moves relative to the grid
As $n$ goes from even to odd, the node layout around $K$ changes: with $S=K$, even $n$ puts a node exactly on the strike and odd $n$ puts the strike between two nodes.
-- Conclude
The leading error coefficient depends on that position, so $E(n)\approx c(n)/n$ where $c(n)$ flips between two values. For our at-the-money example, $c\approx-2.0$ for even $n$ and $+1.75$ for odd.
-- Exploit it
Averaging prices from $n$ and $n+1$ steps cancels most of the error. Applying Richardson extrapolation to a mixture of odd and even $n$ does not work, because the assumption of a smooth error has failed.
:::

## Worked example | A real discrepancy: our tree against QuantLib

The Python library behind this platform is tested against QuantLib, a widely used open-source pricing library. The Black-Scholes prices and Greeks agree on all 432 contracts in the test grid, to nine decimals for prices. On the first run, the 200-step binomial tree did not:

| | European call | American put |
|---|---|---|
| This library | 10.810599 | 11.306705 |
| QuantLib `crr` engine, 200 steps | 10.810670 | 11.306757 |
| Difference | −0.000071 | −0.000052 |

It is tempting to loosen the tolerance and move on. A difference of 0.0001 is economically irrelevant. But both programs claim to do the same arithmetic, and the same arithmetic should agree to about twelve digits. A small unexplained difference is a large fact.

**Hypotheses.** (1) A bug in our code. (2) A different day count or expiry. (3) A different definition of the tree.

**Tests.** Both trees converge to the same Black-Scholes value, which argues against (1). The analytic prices agreed using the same dates, which rules out (2). For (3), we rebuilt our tree using the *first-order* probability $q=\tfrac12+\frac{(r-q_{\text{div}}-\sigma^2/2)\sqrt\delta}{2\sigma}$ in place of the exact $\frac{e^{(r-q_{\text{div}})\delta}-d}{u-d}$. It reproduced QuantLib to eight decimals.

**Conclusion.** Both are legitimate Cox-Ross-Rubinstein trees that differ at order $1/n$. The test suite now checks three things: our copy of QuantLib's scheme matches QuantLib exactly, the gap between the two schemes is small, and it shrinks by the predicted factor when $n$ rises from 200 to 800. That is far stronger than the comparison we started with.

## Experiment | Read the order off the slope

:::fig order

## Python | A small test suite

Tests should be functions with names that say what they claim. The `pytest` tool finds and runs them. Here we call them directly.

```python Tests that would catch real mistakes
import numpy as np
import filtration as fl

def test_published_value():
    assert round(fl.bs_price(42, 40, .5, .10, .20), 2) == 4.76

def test_parity(tol=1e-10):
    for K in (60, 100, 160):
        c, p = (fl.bs_price(100, K, 2, .03, .35, k, q=.01) for k in ("call", "put"))
        assert abs(c - p - (100*np.exp(-.02) - K*np.exp(-.06))) < tol

def test_limits():
    assert fl.bs_price(100, 90, 1, .05, 0) == 100 - 90*np.exp(-.05)      # no volatility
    assert abs(fl.bs_price(100, 90, 1, .05, 30) - 100) < 1e-6            # infinite volatility
    assert fl.bs_price(100, 90, 0, .05, .2) == 10                         # at expiry

def test_shape():
    c = fl.bs_price(100, np.linspace(50, 200, 151), 1, .05, .2)
    assert np.all(np.diff(c) < 0) and np.all(np.diff(c, 2) > -1e-12)     # decreasing and convex in strike

def test_monte_carlo_is_consistent():
    e = fl.mc_european(100, 105, 1, .05, .2, 200_000, method="control", seed=1)
    assert abs(e.price - fl.bs_price(100, 105, 1, .05, .2)) < 4*e.stderr  # tolerance from theory, not taste

for name, fn in list(globals().items()):
    if name.startswith("test_") and callable(fn):
        fn(); print("passed", name)
```

```python Measuring the order of three methods
exact = fl.bs_price(100, 100, 1, .05, .2)
print("Crank-Nicolson")
prev = None
for n in (25, 50, 100, 200):
    e = fl.fd_price(100, 100, 1, .05, .2, m=2*n, n=n) - exact
    print(f"  n={n:4d}  error {e:+.6f}", "" if prev is None else f"  ratio {prev/e:.2f}"); prev = e
print("Binomial, even n")
prev = None
for n in (50, 100, 200, 400):
    e = fl.crr_price(100, 100, 1, .05, .2, n) - exact
    print(f"  n={n:4d}  error {e:+.6f}", "" if prev is None else f"  ratio {prev/e:.2f}"); prev = e
print("Average of n and n+1:", f"{(fl.crr_price(100,100,1,.05,.2,100)+fl.crr_price(100,100,1,.05,.2,101))/2 - exact:+.6f}")
```

Ratios of 4.0 and 2.0 when the grid doubles confirm second and first order.

## Validation | Testing the tests

A test that cannot fail is worthless. **Mutation testing** checks the checker: insert a bug and see whether anything notices.

```python Plant five bugs and see which tests catch them
from scipy.stats import norm
def variant(bug):
    def price(S, K, T, r, s, kind="call"):
        half = 0.0 if bug == "missing half variance" else 0.5
        T_ = T*252/365 if bug == "wrong day count" else T
        w = 1 if kind == "call" else -1
        d1 = (np.log(S/K) + (r + half*s*s)*T_)/(s*np.sqrt(T_)); d2 = d1 - s*np.sqrt(T_)
        if bug == "d1 and d2 swapped": d1, d2 = d2, d1
        D = K if bug == "strike not discounted" else K*np.exp(-r*T_)
        if bug == "put uses the call's signs" and w < 0: return S*norm.cdf(-d1) - D*norm.cdf(-d2)
        return w*(S*norm.cdf(w*d1) - D*norm.cdf(w*d2))
    return price

def suite(f):
    out = []
    if round(f(42, 40, .5, .1, .2), 2) != 4.76: out.append("published value")
    if abs(f(100,105,1,.05,.2) - f(100,105,1,.05,.2,"put") - 100 + 105*np.exp(-.05)) > 1e-9: out.append("parity")
    h = 1e-3; S, r, s = 100, .05, .2
    v = lambda S, T: f(S, 105, T, r, s)
    pde = -(v(S,1+h)-v(S,1-h))/(2*h) + .5*s*s*S*S*(v(S+.1,1)-2*v(S,1)+v(S-.1,1))/.01 + r*S*(v(S+.1,1)-v(S-.1,1))/.2 - r*v(S,1)
    if abs(pde) > 1e-3: out.append("PDE residual")
    return out

for bug in (None, "missing half variance", "wrong day count", "d1 and d2 swapped", "strike not discounted", "put uses the call's signs"):
    print(f"{str(bug):28s} caught by: {', '.join(suite(variant(bug))) or 'nothing'}")
```

Look at the pattern. "Missing half variance" **passes parity**, because parity only requires that the call and the put are wrong in the same way. No single test is enough. Choose tests that fail for different reasons.

## Interpretation | What to put in a validation report

1. **Purpose and scope.** What the model is for, and what it must not be used for.
2. **Assumptions**, each with evidence for or against.
3. **Verification.** Benchmarks, limits, convergence orders, independent implementations, with the numbers.
4. **Sensitivity.** Which inputs move the output most, and how well they are known.
5. **Performance on data** not used to build the model.
6. **Limitations and monitoring.** What would make you withdraw it.

The [Validation page](#validation) of this platform follows this structure for its own library. It separates what has been tested from what has not.

## Limits | Validation has limits too

- **Shared mistakes.** Two implementations copied from the same source agree on the same error. Independence is about *how* they were built.
- **Benchmarks run out.** A new exotic has no published price. Fall back on special cases, bounds and convergence.
- **Passing tests is not proof.** Tests sample the input space. Extreme inputs, such as a volatility of 0.01% or an expiry in one hour, are where untested code fails.
- **The largest error is usually the model.** Twelve correct decimals of the wrong model do not help anyone.

## Assessment

:::quiz validation
