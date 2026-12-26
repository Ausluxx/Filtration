"""Run in this folder:  pytest -x     (add  -k prices  for the first stage only)"""
from option_pricer import *


# ---- Prices: Start with the formula. The tests check values, parity and bounds, and that arrays work.
import numpy as np
def test_prices_value():
    "The textbook value 10.4506"
    assert abs(price(100, 100, 1, .05, .2) - 10.450584) < 1e-5
def test_prices_parity():
    "Put-call parity with dividends"
    assert abs(price(100, 90, .7, .03, .25, "call", .02) - price(100, 90, .7, .03, .25, "put", .02) - (100*np.exp(-.014) - 90*np.exp(-.021))) < 1e-10
def test_prices_arrays():
    "Works on an array of strikes, decreasing for calls"
    p = price(100, np.array([80., 100, 120]), 1, .02, .2); assert p.shape == (3,) and (np.diff(p) < 0).all()


# ---- Greeks: Do not trust your algebra. Each Greek is compared with a finite difference of your own price.
import numpy as np
A = (100., 95., .6, .04, .3, "put", .01)
def fd(i, h): a, b = list(A), list(A); a[i] += h; b[i] -= h; return (price(*a) - price(*b))/(2*h)
def test_greeks_delta_vega_rho():
    "Delta, vega and rho equal finite differences"
    g = greeks(*A); assert abs(g["delta"]-fd(0, 1e-3)) < 1e-6 and abs(g["vega"]-fd(4, 1e-5)) < 1e-4 and abs(g["rho"]-fd(3, 1e-5)) < 1e-4
def test_greeks_theta():
    "Theta is minus the derivative in time to maturity"
    assert abs(greeks(*A)["theta"] + fd(2, 1e-5)) < 1e-4
def test_greeks_gamma():
    "Gamma is the derivative of delta"
    a, b = list(A), list(A); a[0] += 1e-3; b[0] -= 1e-3; assert abs(greeks(*A)["gamma"] - (greeks(*a)["delta"]-greeks(*b)["delta"])/2e-3) < 1e-6
def test_greeks_pde():
    "The Black-Scholes equation holds"
    S, K, T, r, v, k, q = A; g = greeks(*A); assert abs(g["theta"] + .5*v*v*S*S*g["gamma"] + (r-q)*S*g["delta"] - r*price(*A)) < 1e-9


# ---- Implied volatility: Invert your own prices. The hard cases are far from the money, where vega nearly vanishes.
import numpy as np
def test_implied_volatility_round_trip():
    "Recovers the volatility that made the price"
    for K in (60, 90, 100, 110, 160):
        for k in ("call", "put"): p = price(100, K, .5, .03, .35, k, .01); assert abs(implied_vol(p, 100, K, .5, .03, k, .01) - .35) < 1e-6, (K, k)
def test_implied_volatility_low_vol():
    "A volatility of 3%"
    assert abs(implied_vol(price(100, 101, .25, .02, .03), 100, 101, .25, .02) - .03) < 1e-7
def test_implied_volatility_bounds():
    "Impossible prices give nan"
    assert np.isnan(implied_vol(120, 100, 100, 1, .02)) and np.isnan(implied_vol(.5, 100, 80, 1, .02))
