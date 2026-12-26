# A volatility forecaster

EWMA and GARCH from the recursion to the likelihood, and a fair comparison.

Time: 5 hours. Lessons: historical-volatility, garch.

1. **EWMA.** The most common volatility error is using today's return in today's forecast.
2. **GARCH filter and loss.** The recursion and the measure by which it will be judged.
3. **Likelihood.** Recover parameters that you planted.
4. **Forecast.** From tomorrow to next month.

Write in `vol_forecaster.py`. Test with `pytest -x`. When everything passes, run `python benchmark.py`. The folder `solution` holds a reference: open it last.
