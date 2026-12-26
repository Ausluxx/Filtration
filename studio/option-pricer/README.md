# A Black-Scholes pricer with Greeks and implied volatility

You write a small pricing module that works on arrays, passes no-arbitrage tests, and inverts its own prices. At the end you compare it with the tested library of this app.

Time: 3 to 4 hours. Lessons: black-scholes, greeks-hedging, implied-volatility.

1. **Prices.** Start with the formula. The tests check values, parity and bounds, and that arrays work.
2. **Greeks.** Do not trust your algebra. Each Greek is compared with a finite difference of your own price.
3. **Implied volatility.** Invert your own prices. The hard cases are far from the money, where vega nearly vanishes.

Write in `option_pricer.py`. Test with `pytest -x`. When everything passes, run `python benchmark.py`. The folder `solution` holds a reference: open it last.
