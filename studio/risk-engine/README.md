# A risk engine with a backtest

Value at Risk, expected shortfall, component risk, and the test that tells you whether to believe them.

Time: 4 to 5 hours. Lessons: var-es, stress-performance.

1. **Historical.** Definitions matter when data are few.
2. **Parametric.** Mind the sign of the mean.
3. **Components.** Euler's theorem in one line.
4. **Backtest.** Too many and too few breaches are both evidence against a model.

Write in `risk_engine.py`. Test with `pytest -x`. When everything passes, run `python benchmark.py`. The folder `solution` holds a reference: open it last.
