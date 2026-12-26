## Four fields | Same data, different questions

The labels are used loosely in job adverts. The useful distinction is the *question* each field answers and what counts as a good answer.

| | Quantitative finance | Computational finance | Quantitative investment research | Fundamental equity research |
|---|---|---|---|---|
| Question | What is a consistent price or risk for this position? | How do we compute it accurately and fast? | Which systematic patterns predict returns? | What is this business worth, and why does the market disagree? |
| Main measure | $\Q$ for pricing, $\P$ for risk | Whichever the model needs | $\P$ | $\P$, usually as scenarios |
| Typical tool | Stochastic calculus | Monte Carlo, PDE, Fourier methods | Regression, cross-validation, optimisation | Financial statements, industry analysis, DCF |
| Sample size | One model, many calibrations | Not applicable | Thousands of securities, decades | One company, in depth |
| Main enemy | Model error | Numerical error | Overfitting | Narrative bias |
| Good evidence | Hedges work, prices are arbitrage-free | Convergence at the predicted order | Out-of-sample performance after costs | Thesis milestones that come true |

## Where they meet | Three places to combine them

**A DCF is a distribution.** A discounted cash flow model produces one number from uncertain inputs. Put distributions on growth, margin and the discount rate, simulate as in [[lesson-monte-carlo|the lesson on Monte Carlo]], and report a range. The exercise below shows something uncomfortable: a discount rate and a terminal growth rate, typed in within five minutes, move the answer about as much as the growth and margin forecasts that took three weeks.

```python A DCF with honest uncertainty
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0); n = 50_000
growth = rng.normal(.08, .03, n)                # five-year revenue growth: illustrative assumptions, not a real company
margin = rng.normal(.18, .025, n)               # free-cash-flow margin
wacc = rng.normal(.10, .008, n)
g_inf = np.minimum(rng.normal(.04, .008, n), wacc - .025)
rev, value = np.full(n, 100.0), np.zeros(n)
for t in range(1, 6):
    rev *= 1 + growth; value += rev*margin/(1 + wacc)**t
value += rev*margin*(1 + g_inf)/(wacc - g_inf)/(1 + wacc)**5
print("median", np.median(value).round(0), "  80% interval", np.quantile(value, [.1, .9]).round(0))
for name, x in dict(growth=growth, margin=margin, wacc=wacc, terminal_growth=g_inf).items():
    print(f"{name:16s} rank correlation with value {np.corrcoef(x.argsort().argsort(), value.argsort().argsort())[0,1]:+.2f}")
plt.hist(value, 120, density=True); plt.title("Enterprise value per 100 of current revenue")
```

**An event study separates news from noise.** "The stock rose 3% on results" means little until the market's move is removed and the rest is scaled by the stock's normal volatility, as in [[case-equity-returns|Case 1]].

**Options encode the debate.** The implied volatility before an earnings date shows how large a move the market expects. A fundamental view that says "the outcome is either very good or very bad" is a view on volatility, and an analyst who can say so has a second way to express a thesis.

## Building an AI research assistant | What this training contributes

A language model is good at reading filings and drafting. It is unreliable at arithmetic and does not know when it is wrong. The habits in this course are the missing controls:

- **Compute, do not recall.** Every number should come from executed code with a recorded source.
- **Attach an error bar or a sensitivity** to each estimate.
- **Test against known cases** before trusting new ones, exactly as in [[lesson-validation|the lesson on validation]].
- **Log what was tried.** An assistant that searches 200 signals and reports the best one is a data-mining machine.

The next step is to build something small. Start a [project](#projects) and use its validation log from the first day.
