"""Run in this folder:  pytest -x     (add  -k bootstrap  for the first stage only)"""
from curve_kit import *


# ---- Bootstrap: One year at a time, each using the results before it.
import numpy as np
def test_bootstrap_reprices():
    "Every par bond is worth par"
    par = [.03, .04, .045, .05]; D = bootstrap(par); assert all(abs(par[i]*D[:i+1].sum() + D[i] - 1) < 1e-12 for i in range(4))
def test_bootstrap_flat():
    "A flat curve gives powers"
    assert np.allclose(bootstrap([.05]*5), 1.05**-np.arange(1, 6.))


# ---- Rates: Three descriptions of one curve.
import numpy as np
def test_rates_flat():
    "Flat stays flat"
    z, f = zeros_and_forwards(1.05**-np.arange(1, 6.)); assert np.allclose(z, .05) and np.allclose(f, .05)
def test_rates_product():
    "Forwards multiply to the zero rate"
    D = np.array([.97, .93, .88]); z, f = zeros_and_forwards(D); assert abs(np.prod(1+f) - (1+z[-1])**3) < 1e-12 and abs(f[0]-z[0]) < 1e-15


# ---- Bonds: Price and yield are two names for one number.
import numpy as np
def test_bonds_par():
    "Coupon equal to yield gives par"
    assert abs(bond_price(.04, 1.04**-np.arange(1, 11.)) - 100) < 1e-10
def test_bonds_inverse():
    "Yield inverts price, also when negative"
    assert abs(yield_to_maturity(bond_price(.03, 1.06**-np.arange(1, 8.)), .03, 7) - .06) < 1e-10 and yield_to_maturity(104, .01, 3) < 0


# ---- Risk: Check derivatives by finite differences.
import numpy as np
P = lambda y: bond_price(.05, (1+y)**-np.arange(1, 11.))
def test_risk_duration():
    "First derivative"
    d, c = risk(.05, 10, .04); assert abs(d + (P(.04001)-P(.03999))/2e-5/P(.04)) < 1e-6
def test_risk_convexity():
    "Second derivative"
    d, c = risk(.05, 10, .04); assert abs(c - (P(.041)-2*P(.04)+P(.039))/1e-6/P(.04)) < 1e-2
def test_risk_zero():
    "A zero-coupon bond has duration n/(1+y)"
    assert abs(risk(0., 10, .05)[0] - 10/1.05) < 1e-12
