# A portfolio optimiser and its backtest

Covariance shrinkage, constrained weights, risk contributions, and an out-of-sample test that charges costs.

Time: 6 hours. Lessons: portfolio-theory, robust-portfolios, backtesting.

1. **Covariance.** Keep the variances, shrink the correlations.
2. **Optimiser.** The solution must satisfy the KKT conditions, not only look sensible.
3. **Risk shares.** Where does the risk sit?
4. **Walk forward.** No look-ahead, drift and costs.

Write in `portfolio_builder.py`. Test with `pytest -x`. When everything passes, run `python benchmark.py`. The folder `solution` holds a reference: open it last.
