## Background | Two summaries of a loss distribution

$$\text{VaR}_\alpha=\text{the }\alpha\text{ quantile of the loss},\qquad \text{ES}_\alpha=\E[\text{loss}\mid\text{loss}\ge\text{VaR}_\alpha].$$

VaR says how bad an ordinary bad day is. Expected shortfall says how bad things are beyond that. ES is **subadditive**: merging two portfolios never increases it by more than the sum. VaR can violate this. Bank capital rules for market risk moved from 99% VaR to 97.5% ES for this reason.

**Conventions here:** losses are positive, returns are simple, weights are held constant, volatilities are annualised with 252 days, and multi-day figures scale by $\sqrt h$.

**Decomposition.** Since volatility is homogeneous of degree one in weights, $\sigma_p=\sum_iw_i\,\partial\sigma_p/\partial w_i$. Each term $w_i(\Sigma w)_i/\sigma_p$ is the asset's contribution.

## Assumptions | Method by method

Historical simulation assumes that the sample window represents tomorrow. The parametric version assumes normality. The Monte Carlo version uses a Student t with five degrees of freedom, matched to the sample mean and variance. The market-shock scenario moves each stock by its beta and ignores stock-specific moves.

## Implementation | VaR three ways

```python Estimates with a bootstrap error bar
import numpy as np
import filtration as fl
R = fl.load("equities").pct_change().dropna(); p = R.values @ np.full(8, 1/8)
for m in ("historical", "normal", "student"):
    v, e = fl.var_es(p, .99, m); print(f"{m:11s} VaR {v:.3%}   ES {e:.3%}")
g = np.random.default_rng(0)
boot = [fl.var_es(g.choice(p, len(p)), .99)[0] for _ in range(1000)]
print("95% bootstrap interval for historical VaR:", [f"{x:.2%}" for x in np.quantile(boot, [.025, .975])])
```

The interval is wide, because five years contain only about a dozen days beyond the 99% level. The bootstrap also treats days as independent, so the truth is less certain still.

## Validation | Backtesting

The *Backtest* view makes a forecast each day from earlier data only and counts the breaches. The Kupiec likelihood-ratio test compares the count with the expected number. Passing means "not rejected", which is weaker than "correct".

## Further experiments | Questions to answer by using the lab

1. Find weights for which one asset supplies more than half of the risk with less than a quarter of the capital.
2. In the stress view, leave volatility at 1× and pull correlations to 0.95. How much does VaR rise from correlation alone?
3. At 95% confidence, which method is breached most? Repeat at 99.5%. What does the reversal say about the shape of the tail?
