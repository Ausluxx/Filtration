## Background | Price and sensitivities

$$C=S_0e^{-qT}\Phi(d_1)-Ke^{-rT}\Phi(d_2),\qquad d_{1,2}=\frac{\ln(S_0/K)+(r-q\pm\frac12\sigma^2)T}{\sigma\sqrt T}.$$

Each Greek is a partial derivative of this expression. Derivations are in [[lesson-black-scholes|the lesson on Black-Scholes]]. On this page vega and rho are shown per one percentage point and theta per calendar day, the units a desk uses.

## Assumptions | When these numbers are prices

Constant volatility and rate, a continuous dividend yield, European exercise, no trading costs. Outside those conditions they are still a useful quoting convention, but no longer a hedging recipe you can rely on.

The view *When the model is wrong* drops the first assumption: volatility moves and is correlated with the price. You then see which strikes a Black-Scholes user misprices, and in which direction.

## Implementation | Surfaces of Greeks

```python Gamma concentrates at the strike as expiry approaches
import numpy as np
import matplotlib.pyplot as plt
import filtration as fl
S = np.linspace(60, 140, 200)
for days in (365, 90, 30, 7):
    plt.plot(S, fl.bs_greeks(S, 100, days/365, .04, .22)["gamma"], label=f"{days} days")
plt.legend(); plt.title("Gamma of a 100-strike option"); plt.xlabel("underlying price")
```

```python The last month of an at-the-money option
print(" days   price   0.4 S vol sqrt(T)   gamma   decay/day   gain from a 1-s.d. day")
day = .22/np.sqrt(365)*100
for n in (30, 14, 7, 3, 1):
    T = n/365; g = fl.bs_greeks(100, 100, T, 0, .22)
    print(f"{n:5d} {fl.bs_price(100, 100, T, 0, .22):7.3f} {.4*100*.22*T**.5:12.3f} {g['gamma']:14.3f} {-g['theta']/365:10.4f} {.5*g['gamma']*day**2:14.4f}")
```

The last two columns are equal at a zero interest rate. This is the Black-Scholes equation for a hedged position: time decay is the rent for gamma.

## Validation | Four checks, recomputed on every change

Parity tests the call against the put. The bounds test extreme inputs. The PDE residual tests delta, gamma and theta together. The finite difference tests delta against the price itself. Try to break them: set volatility to zero, or type a strike of 0.01.

## Further experiments | Questions to answer by using the lab

1. Find an option whose theta is positive. Explain it financially.
2. At what underlying price is vega largest? Compare it with the strike and with the forward.
3. Set $T$ to one week and move the price across the strike. Describe the hedging problem this creates in terms of gamma.
4. In *Across strikes*, find the strikes for which "vega only" is a bad estimate of a five-point rise in volatility. Why does adding volga repair it?
5. In *Towards expiry*, set the maturity to five days and read off gamma one day before the end. How many shares must a seller of 100 options trade when the price moves by 1%?
6. In *When the model is wrong*, choose the correlation that makes both wings too cheap. Which market has a smile of this shape?
7. Which has the larger rho, a one-month or a five-year call? By what factor, and why?
