# A Monte Carlo engine with honest error bars

From one normal number to path-dependent options. Every price comes with a standard error, and the tests check that the error is truthful.

Time: 4 to 5 hours. Lessons: monte-carlo, sde, exotics.

1. **Paths.** Exact simulation, vectorised. The tests check shape, mean, variance and independence.
2. **Error bars.** A price without a standard error is not a result. The test repeats your estimate 400 times and counts how often the interval contains the truth.
3. **Control variate.** Use what you know exactly to reduce the noise in what you do not.
4. **Asian option.** Put the pieces together. The control should cut the standard error by a factor above ten.

Write in `monte_carlo_engine.py`. Test with `pytest -x`. When everything passes, run `python benchmark.py`. The folder `solution` holds a reference: open it last.
