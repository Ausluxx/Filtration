## Results | Recorded test runs

:::table results

The most useful comparisons are with independent programs. QuantLib prices the same options, `arch` estimates the same GARCH model, `statsmodels` runs the same regressions, CVXPY solves the same portfolios. Agreement between programs written by different people is strong evidence. Agreement between two copies of one idea is not.

## Findings | Problems the tests uncovered

- **QuantLib's binomial engine and ours differed by 0.00007.** The cause is a first-order probability in QuantLib and an exact one here. [[lesson-validation|The lesson on validation]] tells the story. We reproduce QuantLib's number to eight decimals with its formula.
- **The browser version of the Heston price was off by 0.03.** The integration grid was too coarse near zero. Refining it reduced the difference to under 0.0002.
- **The model solution to one exercise was wrong.** The exercise asks for tests that catch faulty pricers, and our own answer missed one. The faulty formula satisfied both parity and the Black-Scholes equation, and only a limiting case exposed it.
- **Put-call parity on real SPY options implied a discount factor above 1.** The code was right and the assumption was wrong: the options are American. [[lesson-implied-volatility|The lesson on implied volatility]] tests that explanation.
- **Factor alphas were 5% too high.** Portfolio returns had not been taken in excess of the risk-free rate. The numbers and the conclusions in [[lesson-factor-models|the lesson on factor models]] were rewritten.
- **A pairs strategy did not survive its own test.** Of 66 pairs, none passed after correction for the number tried. The lesson on [[lesson-stat-arb|statistical arbitrage]] now says so.
- **The Windows server could freeze.** One unread download blocked all other requests. It now sends without waiting, and a test repeats the situation.
- **Two exercises had numerical noise above their tolerance.** The method was improved, with a better grid and more nodes. The tolerance was not loosened.

## Status | Tested, partly tested, not built

| Component | Status | Evidence |
|---|---|---|
| Black-Scholes price and Greeks | Tested | 432 contracts against QuantLib, published values, PDE residual, limits |
| Binomial and trinomial trees, American exercise | Tested | QuantLib, convergence rate, early-exercise properties |
| Crank-Nicolson solver | Tested | QuantLib and Black-Scholes, measured order 2.0 |
| Monte Carlo estimators, Euler and Milstein | Tested | Coverage and bias over 200 seeds, measured strong orders ½ and 1 |
| Heston, SABR | Tested as formulas | QuantLib. Calibration is taught in lessons with their own checks |
| GARCH(1,1) | Tested | `arch` package, recovery of simulated parameters |
| Portfolio optimiser | Tested | CVXPY, with and without bounds |
| VaR, expected shortfall, Kupiec | Tested | Large normal samples, limiting cases |
| Bonds, bootstrapping, Vasicek | Tested | QuantLib, repricing, simulation |
| Coding exercises and build projects | Tested | Every model solution passes, every starting file fails |
| Desktop version | Tested in Chromium and Firefox on Linux | Automated runs. Edge uses the engine of Chromium but was not run itself |
| Windows version | Partly tested | The PowerShell server passed its tests on a real Windows machine and the whole browser suite on Linux. The double-click on the start file is not tested |
| Online version | Tested | All pages and laboratories on the live site in Chrome on Windows. Work without a connection was tested on a local web server |
| Safari | Not tested | No Mac was available |
| Effect on learning | Not evaluated | No study of students exists. The reading times are estimates |
| Live market data, order routing | Not built | You can import data files. See the Library for trading tools |

## Repeat | Run property checks in this browser

This cell uses only properties that need no outside benchmark. The full suite, with QuantLib, is in the project download: `python -m pytest tests`.

```python Checks you can run now
import numpy as np, filtration as fl
rng = np.random.default_rng(2026); n = 20_000
S, K = rng.uniform(40, 200, (2, n)); T = rng.uniform(.01, 5, n); r = rng.uniform(-.01, .12, n); v = rng.uniform(.03, 1.2, n); q = rng.uniform(0, .06, n)
c, p = fl.bs_price(S, K, T, r, v, "call", q), fl.bs_price(S, K, T, r, v, "put", q)
F, D = S*np.exp(-q*T), K*np.exp(-r*T); g = fl.bs_greeks(S, K, T, r, v, "call", q)
def report(name, ok): print("holds" if ok else "FAILS", "|", name)
report(f"parity on {n:,} random contracts", np.abs(c - p - F + D).max() < 1e-9)
report("no-arbitrage bounds", np.all((c >= np.maximum(F - D, 0) - 1e-9) & (c <= F + 1e-9)))
report("Black-Scholes equation", np.abs(g["theta"] + .5*v**2*S**2*g["gamma"] + (r-q)*S*g["delta"] - r*c).max() < 1e-8)
report("tree converges to the formula", abs(fl.crr_price(100, 110, 1, .04, .3, 2000) - fl.bs_price(100, 110, 1, .04, .3)) < 3e-3)
report("PDE solver converges to the formula", abs(fl.fd_price(100, 110, 1, .04, .3) - fl.bs_price(100, 110, 1, .04, .3)) < 1e-3)
e = fl.mc_european(100, 110, 1, .04, .3, 200_000, method="control", seed=3)
report("Monte Carlo within 4 standard errors", abs(e.price - fl.bs_price(100, 110, 1, .04, .3)) < 4*e.stderr)
report("Heston without vol-of-vol is Black-Scholes", abs(fl.heston_call(100, 110, 1, .03, 2, .04, 1e-4, 0, .04) - fl.bs_price(100, 110, 1, .03, .2)) < 1e-5)
```
