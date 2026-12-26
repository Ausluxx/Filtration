## Background | One curve in three languages

A **discount factor** $P(T)$ is today's price of 1 paid at $T$. The **zero rate** is $z(T)=-\ln P(T)/T$. The **forward rate** between two dates is what you can lock in today: $f=\ln\big(P(T_1)/P(T_2)\big)/(T_2-T_1)$. The **par yield** is the coupon that prices a bond at 100. All three contain the same information.

**Bootstrapping** recovers discount factors from par yields one coupon date at a time:
$$1=\frac{c_n}{2}\sum_{i=1}^{n}P(t_i)+P(t_n)\ \Rightarrow\ P(t_n)=\frac{1-\frac{c_n}2\sum_{i<n}P(t_i)}{1+\frac{c_n}2}.$$

**Duration and convexity** are the first two terms of a Taylor expansion of price in yield, $\dfrac{\Delta P}{P}\approx-D_{\text{mod}}\Delta y+\tfrac12\,\mathcal C\,(\Delta y)^2$. The structure is that of delta and gamma.

**Vasicek (1977)** models the short rate as $\dd r=a(b-r)\dd t+\sigma\,\dd W$ under the pricing measure and gives bond prices in closed form.

## Assumptions | Simplifications in this lab

Par yields are the published US Treasury constant-maturity figures, linearly interpolated to semiannual dates. Desks use smoother interpolation and separate curves for discounting and projection. Duration assumes a parallel shift. Vasicek has one factor and constant parameters.

## Implementation | Bootstrap a real curve

```python From par yields to zeros and forwards
import numpy as np
import matplotlib.pyplot as plt
import filtration as fl
c = fl.load("treasury_par").set_index("tenor_years")
for day in ("2020-08-04", "2023-07-03", "2026-12-24"):
    t, df, z = fl.bootstrap_par(c.index.tolist(), (c[day]/100).tolist())
    plt.plot(t, 100*z, label=day)
plt.legend(); plt.title("US Treasury zero curves"); plt.xlabel("years"); plt.ylabel("%")
b = fl.bond_risk(100, .05, .05, 10); dy = .01
exact = fl.bond_price(100, .05, .06, 10) - b["price"]
print(f"10-year 5% bond, +100 bp: exact {exact:.3f}, duration {-b['modified']*dy*100:.3f}, with convexity {(-b['modified']*dy + .5*b['convexity']*dy**2)*100:.3f}")
```

## Validation | What must hold

A bond priced off the bootstrapped curve must return to par, and does so to twelve digits. Investing for five years and rolling into the five-year forward must equal a ten-year investment. For Vasicek the closed-form price is compared with 3,000 simulated paths on every change.

## Further experiments | Questions to answer by using the lab

1. On the 2023-07-03 curve, where are forwards lowest? What would have to happen for a holder of short bills to beat a ten-year bond?
2. Find two bonds with equal duration and different convexity. Which would you rather own if you expect large moves of unknown direction? What does the market charge for it?
3. In Vasicek, lower $a$ to 0.02. Which outputs become unreasonable, and why?
