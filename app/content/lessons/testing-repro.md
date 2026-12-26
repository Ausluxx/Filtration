---
title: Testing, debugging and reproducible research
mins: 80
sum: How to know that code is right, find out why it is not, and make a result that someone else can repeat next year.
pre: pandas-data, numerical
out: Design tests from properties when no answer is known; Debug by halving the problem; Package a study so that it reruns with one command
read: quantlib ~ Read its test suite: thousands of examples of testing by known values, bounds and consistency. | harvey ~ On keeping a record of everything you tried.
---
## Problem | The spreadsheet that changed a policy debate

In 2010 two well-known economists reported that growth falls sharply when public debt exceeds 90% of GDP. In 2013 a graduate student, Thomas Herndon, asked for their spreadsheet. A formula averaged five rows too few, some countries were excluded, and the weighting was unusual. With these corrected, average growth above 90% was 2.2% and not −0.1%.

The authors were experts. What failed was a process: no test, no second pair of eyes, and no way for readers to rerun the result. This lesson is about that process. It decides whether your work is evidence or an anecdote.

## Mathematics | Four sources of truth

You rarely know the right answer in advance. You do know facts that the right answer must satisfy.

| Kind of test | Example |
|---|---|
| Known value | An example in a textbook, or a calculation by hand |
| Limit | Volatility to zero, one asset only, a flat curve |
| Property or identity | Put-call parity, weights sum to 1, price rises with volatility |
| Independent method | Simulation against formula, tree against PDE, your code against a library |

:::def Unit test
A small function that calls your code on a chosen input and fails if a stated condition does not hold. It takes no input from a person, runs in milliseconds, and runs again after every change.
:::

:::def Property-based test
A test that draws many random inputs and checks a property for each. It finds cases that you would not have thought of.
:::

**Tolerance** is part of the test and needs a reason. For deterministic code use the expected rounding or truncation error. For a simulation use a multiple of the standard error.

:::def Reproducible
Someone else, with your files and one command, obtains your numbers. This needs fixed seeds, recorded package versions, raw data that are never edited, and code that runs from top to bottom.
:::

## Derivation | Setting tolerances and finding faults

:::derive How strict should a simulation test be?
-- State the null hypothesis
If the code is right, $z=(\hat V-V)/\text{se}$ is approximately standard normal.
-- Choose a false-alarm rate
With threshold 4, $\P(|z|>4)\approx6\times10^{-5}$. A suite with 100 such tests then raises a false alarm about once in 160 runs with fresh seeds. With threshold 2 it would fail almost every time, and people would learn to ignore it.
-- Compute what the test can detect
A bias $b$ is found with high probability only if $b>6\,\text{se}$ or so. If that is too coarse, increase the number of paths. State the smallest error that your test would catch.
:::

:::derive Bisection debugging
-- State the symptom as a test
Reduce it to the smallest input that fails. A bug that you cannot reproduce cannot be fixed with confidence.
-- Split the computation in half
Check an intermediate result in the middle. If it is right, the fault lies after it, and otherwise before.
-- Repeat
A chain of 32 steps needs 5 checks and not 32. The same idea applied to versions of a program finds the change that introduced a bug, which is what `git bisect` does.
-- Keep the test
The failing input becomes a permanent test. The same bug never returns unseen.
:::

## Worked example | Testing a function with no known answer

`min_variance(S)` returns weights for any covariance matrix. For a random $12\times12$ matrix nobody knows the answer. Yet all of these must hold:

1. Weights sum to 1.
2. No other fully invested portfolio has lower variance. Try a thousand random ones.
3. $\Sigma w$ is the same for all assets.
4. If two assets are swapped, their weights swap.
5. For one asset the answer is 1. For uncorrelated assets the weights are proportional to $1/\sigma_i^2$.
6. Multiplying $\Sigma$ by 10 changes nothing.

A version that forgot to normalise fails 1. A version that used volatilities in place of variances fails 3 and 5. A version that sorted the assets fails 4. Different tests catch different faults.

## Experiment | How many faults do your tests catch?

:::fig mutation

This is **mutation testing**: plant faults deliberately and count how many the tests notice. A suite that passes on correct code *and* on broken code has told you nothing.

## Python | A small test suite and a small study

```python Tests as plain functions
import numpy as np
import filtration as fl
def test_known_value():
    assert abs(fl.bs_price(42, 40, .5, .1, .2) - 4.759422) < 1e-5            # Hull's textbook example
def test_limit():
    assert fl.bs_price(100, 90, 1, .05, 1e-9) == 100 - 90*np.exp(-.05)
def test_property(n=500):
    rng = np.random.default_rng(0)
    for S, K, T, r, s in zip(rng.uniform(20, 200, n), rng.uniform(20, 200, n), rng.uniform(.01, 5, n), rng.uniform(-.02, .15, n), rng.uniform(.03, 1.2, n)):
        c, p = fl.bs_price(S, K, T, r, s), fl.bs_price(S, K, T, r, s, "put")
        assert abs(c - p - S + K*np.exp(-r*T)) < 1e-9, (S, K, T, r, s)       # the message shows the failing input
        assert max(S - K*np.exp(-r*T), 0) - 1e-9 <= c <= S + 1e-9, (S, K, T, r, s)
def test_independent():
    m = fl.mc_european(100, 105, 1, .03, .25, n=200_000, seed=1)
    assert abs(m.price - fl.bs_price(100, 105, 1, .03, .25)) < 4*m.stderr
for name, fn in list(globals().items()):
    if name.startswith("test_"): fn(); print("passed", name)
```

```python A study that carries its own identity
import hashlib, json, platform
def fingerprint(df): return hashlib.sha256(df.to_csv().encode()).hexdigest()[:12]
config = {"data": "french_monthly", "start": "1963-07", "end": "2016-12", "lookback": 12, "seed": 7}
df = fl.load(config["data"]).loc[config["start"]:config["end"]]
r = df.MktRF
signal = (r.rolling(config["lookback"]).mean() > 0).shift(1)                  # known at the start of the month
res = {"in market": r.mean()*12, "trend rule": (r*signal.fillna(False)).mean()*12, "months held": float(signal.fillna(False).mean())}
record = {"config": config, "data_hash": fingerprint(df), "python": platform.python_version(), "numpy": np.__version__,
          "result": {k: round(v, 5) for k, v in res.items()}}
print(json.dumps(record, indent=1))
```

Every number now travels with the settings, the data version and the software that produced it. When a result changes, the record shows which of them changed.

## Validation | Test the tests

```python Planting faults
from scipy.special import ndtr
def make(fault):
    def price(S, K, T, r, s, kind="call"):
        v = s*np.sqrt(T); drift = r + (.5 if fault != "minus" else -.5)*s*s
        d1 = (np.log(S/K) + drift*T)/v; d2 = d1 - v
        D = np.exp(-r*T) if fault != "discount" else 1.0
        w = 1 if kind == "call" else -1
        if fault == "parity": w2 = 1
        else: w2 = w
        return w*S*ndtr(w*d1) - w2*K*D*ndtr(w*d2)
    return price
checks = {"known value": lambda p: abs(p(42, 40, .5, .1, .2) - 4.759422) < 1e-5,
          "parity": lambda p: abs(p(100, 90, 1, .05, .2) - p(100, 90, 1, .05, .2, "put") - 100 + 90*np.exp(-.05)) < 1e-9,
          "rises with vol": lambda p: p(100, 100, 1, 0, .3) > p(100, 100, 1, 0, .2),
          "zero rate only": lambda p: abs(p(100, 100, 1, 0, .2) - 7.965567) < 1e-5}
print(f"{'fault':10s}", *[f"{c:>15s}" for c in checks])
for fault in ("none", "minus", "discount", "parity"):
    print(f"{fault:10s}", *[f"{'pass' if t(make(fault)) else 'CAUGHT':>15s}" for t in checks.values()])
```

Read the table by columns. "Rises with volatility" catches none of these faults. A test at zero rates cannot see a missing discount factor. Choose inputs where every part of the formula matters.

## Interpretation | A working routine

1. Write the simplest version that could be right.
2. Write three different tests, one of which you expect to be hard.
3. Only then make it fast or general, with the tests running.
4. Record every variant you try, with its result. You will need the count for honest inference.
5. Before sharing, restart and run everything from the top.

## Limits | What testing cannot show

- **Tests show the presence of bugs and not their absence.**
- **They check code against a specification.** If the specification is wrong, everything passes.
- **Reproducible is not true.** A flawed study can be repeated exactly.

## Assessment

:::quiz testing-repro

=== questions
?mc tr1 1 test design
Which test would *not* detect that a pricing function ignores the interest rate?
* A comparison with a known value computed at a zero rate
- A comparison with a known value at a 5% rate
- Put-call parity at a 5% rate
- A check that a call gains value when the rate rises
> With $r=0$ the missing factor equals 1. Choose test inputs at which every ingredient matters.
?mc tr2 1 tolerances
A Monte Carlo test fails if the estimate is more than 1.96 standard errors from the truth. What is wrong with it?
* It fails about 5% of the time when the code is correct
- It never detects a biased estimator
- It should compare variances and not means
- Nothing, because 95% is the standard level
> With twenty such tests a correct library fails most days. Use about 4 standard errors and enough paths to detect errors that matter.
?mc tr3 1 reproducibility
Rerunning your notebook gives a different answer, although the data did not change. The *least* likely cause is
* the size of the computer's screen
- cells executed in a different order
- random numbers without a fixed seed
- a package that was updated in between
> Hidden state, unseeded randomness and changed versions are the usual three. Restart, seed and pin.
?num tr4 bisection debugging | 7 | 0.1
A calculation has 100 steps in sequence and one of them is wrong. How many midpoint checks are enough to find it?
> $\log_2100=6.64$, so 7.
?num tr5 false alarms | 1-(1-0.0027)**50 | 0.005
A suite has 50 independent simulation tests with a threshold of 3 standard errors, where $\P(|z|>3)=0.0027$. What is the probability of at least one false alarm per run?
> $1-0.9973^{50}=0.126$. One run in eight would fail for no reason.
?code tr6 3 test design | Write tests that catch the faults
Write `check(f)`. It receives a function `f(S, K, T, r, sigma)` that claims to price a European call, and returns `True` only if you are convinced. Your check will be run on one correct implementation and on six faulty ones.
```starter
import numpy as np
import filtration as fl

def check(f):
    # call f with inputs of your choice, return True or False
    return True
```
```tests
import numpy as np, filtration as fl
from scipy.special import ndtr
def bs(S, K, T, r, s, a=.5, disc=True, vt=.5, cap=None, swap=False):
    v = s*T**vt; d1 = (np.log(S/K) + (r + a*s*s)*T)/v; d2 = d1 - v
    if swap: d1, d2 = d2, d1
    p = S*ndtr(d1) - K*(np.exp(-r*T) if disc else 1)*ndtr(d2); return p if cap is None else min(p, cap)
def test_accepts_correct():
    "Accepts a correct pricer"
    assert check(bs) is True or check(bs) == True, "you rejected a correct function"
def test_sign(): "Rejects a wrong sign in d1"; assert not check(lambda *x: bs(*x, a=-.5)), "missed"
def test_discount(): "Rejects a missing discount factor"; assert not check(lambda *x: bs(*x, disc=False)), "missed"
def test_time(): "Rejects volatility scaled with T and not its square root"; assert not check(lambda *x: bs(*x, vt=1)), "missed: try a maturity other than one year"
def test_cap(): "Rejects a function that caps the price at 50"; assert not check(lambda *x: bs(*x, cap=50.)), "missed: try a deep in-the-money option"
def test_swap(): "Rejects swapped d1 and d2"; assert not check(lambda *x: bs(*x, swap=True)), "missed"
def test_rounding(): "Rejects a price rounded to two decimals"; assert not check(lambda *x: round(float(bs(*x)), 2)), "missed: tighten the tolerance"
```
```sol
import numpy as np
import filtration as fl

def check(f):
    rng = np.random.default_rng(0)
    for _ in range(100):
        S, K = rng.uniform(20, 300, 2); T = rng.uniform(.05, 4); r = rng.uniform(.005, .12); s = rng.uniform(.05, .9)
        if abs(f(S, K, T, r, s) - fl.bs_price(S, K, T, r, s)) > 1e-8 * max(S, K):   # independent implementation
            return False
    return bool(abs(f(42, 40, .5, .1, .2) - 4.759422) < 1e-5)                       # published value
```
! Use random inputs with a non-zero rate, maturities other than one year, and deep in-the-money cases.
?open tr7 reproducible research
A paper you want to extend gives its results but no code. You implement it and get a Sharpe ratio of 0.4 where the paper has 0.9. Describe how you would proceed, step by step, and when you would conclude that the paper is wrong.
* Tests own code first, on simulated data with a known answer
* Matches simple statistics before the final result: sample, counts, means
* Changes one choice at a time and records its effect
* Contacts the authors with a specific question
* States what evidence would justify saying the result does not replicate
> First assume that the error is mine. Run my code on simulated data with a planted effect. Then match the paper in order of difficulty: number of observations, average return, first-stage results. The first mismatch shows where we differ. Vary one documented choice at a time (weighting, lag, sample end, treatment of delistings) and tabulate the Sharpe ratio for each. Write to the authors with that table. I would say that the result does not replicate only when my pipeline reproduces their inputs, my code passes on synthetic data, no reasonable reading of the text gives 0.9, and the authors have had a chance to answer. Even then I report what I did and not that they are wrong.
?card
Name four sources of truth for testing when the answer is unknown.
> Known values, limiting cases, properties or identities, and an independent method.
?card
Which threshold suits a Monte Carlo test, and why not 2 standard errors?
> About 4. At 2, correct code fails one time in twenty, and people learn to ignore failures.
?card
What four things make a study reproducible?
> Fixed seeds, recorded versions, untouched raw data, and code that runs from top to bottom with one command.
