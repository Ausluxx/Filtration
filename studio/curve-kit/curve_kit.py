"""curve_kit.py: discount factors, bonds and their risk. Annual periods, maturities 1, 2, ..., n."""
import numpy as np


def bootstrap(par):
    """Discount factors for years 1..n from par yields (annual coupons)."""
    raise NotImplementedError


def zeros_and_forwards(D):
    """(zero rates, one-year forward rates), both with annual compounding. The first forward equals the first zero."""
    raise NotImplementedError


def bond_price(coupon, D, face=100.0):
    """Price of an annual coupon bond that matures with the last discount factor in D."""
    raise NotImplementedError


def yield_to_maturity(price, coupon, n, face=100.0):
    raise NotImplementedError


def risk(coupon, n, y, face=100.0):
    """(modified duration, convexity) at yield y."""
    raise NotImplementedError
