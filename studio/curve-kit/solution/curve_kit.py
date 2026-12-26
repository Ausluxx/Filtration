"""curve_kit.py: discount factors, bonds and their risk. Annual periods, maturities 1, 2, ..., n."""
import numpy as np
from scipy.optimize import brentq


def bootstrap(par):
    D = []
    for c in par:
        D.append((1 - c * sum(D)) / (1 + c))
    return np.array(D)


def zeros_and_forwards(D):
    D = np.asarray(D, float); t = np.arange(1, len(D) + 1)
    return D ** (-1 / t) - 1, np.r_[1.0, D[:-1]] / D - 1


def bond_price(coupon, D, face=100.0):
    return float(face * (coupon * np.sum(D) + D[-1]))


def _flat(coupon, n, y, face):
    return bond_price(coupon, (1 + y) ** -np.arange(1, n + 1.0), face)


def yield_to_maturity(price, coupon, n, face=100.0):
    return brentq(lambda y: _flat(coupon, n, y, face) - price, -0.9, 5.0, xtol=1e-14)


def risk(coupon, n, y, face=100.0):
    t = np.arange(1, n + 1.0); c = np.full(n, coupon * face); c[-1] += face; pv = c * (1 + y) ** -t; P = pv.sum()
    return float((t * pv).sum() / P / (1 + y)), float((t * (t + 1) * pv).sum() / P / (1 + y)**2)
