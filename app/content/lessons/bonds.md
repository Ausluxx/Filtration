---
title: Bonds: price, yield, duration and convexity
mins: 95
sum: How a bond's price and yield fit together, how to measure and hedge its risk, and what convexity is worth.
pre: time-value, calculus, numerical
out: Price a bond and solve for its yield; Compute duration, DV01 and convexity and hedge with them; Explain what yield to maturity does and does not promise
read: haugh-fe ~ The notes on bonds and term structure. | rateslib ~ The bond examples, for real conventions such as accrued interest.
---
## Problem | The safest asset that lost half its value

Government bonds do not default in their own currency. Yet a thirty-year government bond bought at a yield near 1.5% lost about half of its value when yields rose above 4%. The issuer paid every coupon. The loss came from arithmetic: a fixed stream of payments is worth less when new streams pay more.

How much less? Someone running a pension fund or a bank's treasury needs three numbers for every bond: its yield, its sensitivity, and how that sensitivity itself changes. This lesson derives them and uses them to build a hedge.

## Mathematics | Price and yield

A bond with face value $F$, coupon rate $c$ and $m$ payments a year for $T$ years has $n=mT$ payments. Its **yield to maturity** $y$ is the single rate that reproduces the price:

$$P=\sum_{k=1}^n\frac{cF/m}{(1+y/m)^k}+\frac{F}{(1+y/m)^n}.$$

Three facts follow from the annuity formula.

- Price falls when yield rises, along a convex curve.
- $P=F$ exactly when $c=y$: a **par** bond. If $c<y$ the bond trades below par.
- As time passes with an unchanged yield, the price is pulled towards $F$.

:::def Duration, DV01 and convexity
Macaulay duration: $D_{\text{Mac}}=\frac1P\sum_kt_k\,\text{PV}(c_k)$, the average payment time weighted by present value. Modified duration: $D=-\frac1P\frac{\dd P}{\dd y}=\frac{D_{\text{Mac}}}{1+y/m}$. **DV01**: the loss for a rise of one basis point, $D\,P\times10^{-4}$. Convexity: $C=\frac1P\frac{\dd^2P}{\dd y^2}$.
:::

DV01 is in money, and it adds up across positions. Duration is a percentage and does not. Trading desks therefore think in DV01.

:::side Clean and dirty
Between coupon dates the buyer pays the seller for the coupon earned so far. The quoted *clean* price excludes this accrued interest. The *dirty* price, which includes it, is what you pay and what the formulas value.
:::

## Derivation | Risk, immunisation and what convexity is worth

:::derive Modified duration from the price
-- Differentiate one term
$\frac{\dd}{\dd y}(1+y/m)^{-k}=-\frac km(1+y/m)^{-k-1}=-\frac{t_k}{1+y/m}(1+y/m)^{-k}$, because $t_k=k/m$.
-- Sum and divide by $-P$
$$D=\frac1{1+y/m}\cdot\frac1P\sum_kt_k\,\text{PV}(c_k)=\frac{D_{\text{Mac}}}{1+y/m}.$$
With continuous compounding the factor disappears and the two durations are equal.
:::

:::derive Immunising a liability
-- Set up the balance sheet
You owe a payment with present value $P_L$ and duration $D_L$. You hold two bonds with values $x_1,x_2$ and durations $D_1,D_2$.
-- Match value and slope
$x_1+x_2=P_L$ and $x_1D_1+x_2D_2=P_LD_L$.
-- Solve
$$x_1=P_L\,\frac{D_2-D_L}{D_2-D_1}.$$
-- Look at the second order
A small parallel shift now changes assets and liability equally. The remaining change is $\tfrac12P_L(C_A-C_L)(\Delta y)^2$. If the bonds lie on either side of the liability, assets are more spread out in time, so $C_A>C_L$ and any parallel shift leaves a surplus.
-- Ask why this is not free money
It would be an arbitrage if curves only moved in parallel. In reality the middle of the curve can move differently from the ends, and the position loses when it does. The convexity gain is the pay for that risk.
:::

## Worked example | A five-year bond

A 6% semi-annual bond with five years to go trades at 95.20.

**Yield.** Solving numerically gives $y=7.159\%$. It exceeds the coupon because the bond is below par.

**Risk.** Modified duration is 4.224 and convexity 21.4. DV01 is $4.224\times95.20\times10^{-4}=0.0402$ per 100 face.

**A scenario.** Yields rise by 50 basis points: $\Delta P/P\approx-4.224(0.005)+\tfrac12(21.4)(0.005)^2=-2.112\%+0.027\%=-2.085\%$, or −1.98 per 100 face.

**A hedge.** You own 10 million face and want to hedge with a ten-year bond whose DV01 is 0.0780 per 100. Sell $10\times0.0402/0.0780=5.15$ million face. You are now protected against parallel shifts and exposed to the *slope* between five and ten years.

## Experiment | Two portfolios, one duration

:::fig barbell

Both positions have the same value and the same duration. For a parallel shift the barbell always wins. Now let the ten-year yield rise more than the two-year yield.

## Python | A small bond library

```python Price, yield, risk and a hedge
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
y = fl.bond_yield(95.20, 100, .06, 5)
r = fl.bond_risk(100, .06, y, 5)
print(f"yield {y:.4%}  modified duration {r['modified']:.3f}  convexity {r['convexity']:.2f}  DV01 {r['modified']*r['price']/1e4:.4f}")
for bp in (-100, 50, 200):
    d = bp/1e4; full = fl.bond_price(100, .06, y+d, 5) - 95.20
    one = -r["modified"]*95.20*d; two = one + .5*r["convexity"]*95.20*d*d
    print(f"{bp:5d} bp   full {full:8.4f}   duration {one:8.4f}   with convexity {two:8.4f}")
```

```python Immunise a payment of 100 due in seven years
y0, T_L = .05, 7
P = lambda T, y: 100*(1+y)**-T                                 # annual compounding, zero-coupon bonds
D = lambda T, y: T/(1+y)
x2 = P(T_L, y0)*(D(12, y0) - D(T_L, y0))/(D(12, y0) - D(2, y0))
n2, n12 = x2/P(2, y0), (P(T_L, y0) - x2)/P(12, y0)              # numbers of two-year and twelve-year zeros
surplus = lambda s, tilt=0.0: n2*P(2, y0+s) + n12*P(12, y0+s+tilt) - P(T_L, y0+s+tilt/2)
for s in (-.02, -.01, 0, .01, .02): print(f"parallel shift {s:+.0%}: surplus {surplus(s):7.4f}")
print("steepening of 0.5%: surplus", round(surplus(0, .005), 4))
```

The parallel shifts all leave a small gain. The steepening leaves a loss larger than any of these gains. Immunisation protects against one movement of the curve and not against all.

## Validation | Checks for a bond calculator

```python Par, limits, numerical derivatives and time
print("par bond prices at 100   ", fl.bond_price(100, .047, .047, 12))
print("zero coupon duration = T ", fl.bond_risk(100, 0, .05, 9)["macaulay"])
print("yield round trip         ", fl.bond_yield(fl.bond_price(100, .03, .0612, 20), 100, .03, 20))
h = 1e-4; f = lambda y: fl.bond_price(100, .06, y, 5)
print("duration by difference   ", -(f(y+h)-f(y-h))/(2*h)/f(y), r["modified"])
print("convexity by difference  ", (f(y+h)-2*f(y)+f(y-h))/h**2/f(y), r["convexity"])
print("perpetual duration (1+y)/y:", fl.bond_risk(100, .05, .05, 400, 1)["macaulay"], 1.05/.05)
```

## Interpretation | What yield does and does not mean

- **Yield is a price in other units.** It is not the return that you will earn, unless you hold to maturity *and* reinvest every coupon at that yield.
- **Return over a short period** is approximately $y\,\Delta t-D\,\Delta y$. For most bonds the second term dominates within months.
- **Break-even.** A bond with yield 5% and duration 4 loses its year's income if yields rise by about $5/4=1.25$ points.

## Limits | Beyond one yield per bond

- **Each payment should have its own rate.** The yield averages over them. The next lesson replaces it by a curve.
- **Options change everything.** A callable bond is repaid when rates fall, exactly when you would like to keep it. Its convexity can be negative.
- **Credit.** A high yield may be payment for default risk. Duration knows nothing about that.

## Assessment

:::quiz bonds

=== questions
?mc bd1 1 duration
Two bonds have the same maturity and yield. The one with the *higher* coupon has
* shorter duration, because more of its value arrives early
- longer duration, because it pays more
- the same duration, because maturities are equal
- zero convexity
> Duration averages payment times with present-value weights. Larger early coupons pull the average forward.
?mc bd2 1 yield to maturity
You buy a ten-year coupon bond at a yield of 6% and hold it to maturity without default. Your realised return is exactly 6% only if
* every coupon is reinvested at 6%
- interest rates never change during the first year
- you spend the coupons as you receive them
- the bond was bought at par
> The yield formula assumes compounding at the yield. If you spend the coupons, or reinvest at other rates, the realised return differs.
?mc bd3 1 convexity
A barbell and a bullet have the same value and duration. After a *steepening*, in which long yields rise relative to the middle, the barbell
* can lose relative to the bullet, although it has more convexity
- always wins, because of its convexity
- behaves identically, because durations match
- gains exactly half of the difference in convexity
> Convexity helps for parallel moves. The barbell is exposed to the long end, which falls in price when long yields rise more.
?num bd4 DV01 | 6.5*104*1e-4*50000 | 5
A position of 5,000,000 face has price 104 per 100 and modified duration 6.5. What is its DV01 in currency units?
> Market value is $5{,}200{,}000$. DV01 $=6.5\times5{,}200{,}000\times10^{-4}=3{,}380$.
?num bd5 hedging | 3380/85 | 0.1
Hedge that position with futures whose DV01 is 85 per contract. How many contracts do you sell?
> $3{,}380/85=39.8$, so 40 contracts.
?expr bd6 break-even | y,D | y/D
A bond has yield $y$ and duration $D$. By how much can yields rise over a year before the price loss cancels the income? (First order.)
> $y-D\,\Delta y=0$.
?code bd7 3 hedging | Match value, duration and convexity
Write `hedge(target, bonds)`. `target` is `(value, D, C)` and `bonds` is a list of three `(price, D, C)`. Return the number of units of each bond so that value, first and second derivative with respect to yield all match the target.
```starter
import numpy as np

def hedge(target, bonds):
    # your code here
    ...
```
```tests
import numpy as np, filtration as fl
def B(T, c=0., y=.05): r = fl.bond_risk(100, c, y, T, 1); return r["price"], r["modified"], r["convexity"]
def test_matches():
    "Value, slope and curvature match"
    b = [B(2), B(7), B(15)]; t = B(10, .06); n = np.asarray(hedge(t, b)); assert abs(sum(k*x[0] for k, x in zip(n, b)) - t[0]) < 1e-8, "value"
    for j in (1, 2): assert abs(sum(k*x[0]*x[j] for k, x in zip(n, b)) - t[0]*t[j]) < 1e-6, ("duration", "convexity")[j-1]
def test_itself():
    "A bond is hedged by itself"
    b = [B(2), B(7), B(15)]; assert np.allclose(hedge(b[1], b), [0, 1, 0], atol=1e-9)
def test_shift():
    "After a parallel shift of 1% the mismatch is tiny"
    b = [B(2), B(7), B(15)]; n = hedge(B(10, .06), b); after = sum(k*fl.bond_price(100, 0, .06, T, 1) for k, T in zip(n, (2, 7, 15))) - fl.bond_price(100, .06, .06, 10, 1); assert abs(after) < .01, f"mismatch {after:.4f}"
```
```sol
import numpy as np

def hedge(target, bonds):
    b = np.asarray(bonds, float); P = b[:, 0]
    A = np.vstack([P, P * b[:, 1], P * b[:, 2]])          # money derivatives add up, percentages do not
    v, D, C = target
    return np.linalg.solve(A, np.array([v, v * D, v * C]))
```
! Durations do not add up, but price times duration does. Write three linear equations.
?open bd8 risk communication
A bank's treasurer says: "Our bonds are government bonds and we hold to maturity, so rising rates cannot hurt us." Respond with an argument and with numbers of your choice.
* Separates default risk from interest-rate risk
* Quantifies the loss in market value for a stated duration and move
* Explains that the bank earns the old rate while its funding cost rises
* Explains forced sales if depositors leave, as in 2023
* Suggests a hedge or a measure such as DV01 of assets minus liabilities
> There is no default risk, but there is value risk. A portfolio of 100 with duration 6 loses about 11 when yields rise by two points, even if the accounts do not show it. Holding to maturity does not avoid this loss. It spreads it over time: the bank earns 2% on the bonds while deposits cost 4%. If depositors withdraw, the bonds must be sold and the loss appears at once, which is what happened at Silicon Valley Bank in March 2023. Measure the DV01 of assets minus liabilities, including realistic assumptions about how long deposits stay, and reduce it with swaps.
?card
Relate Macaulay duration, modified duration and DV01.
> $D=D_{\text{Mac}}/(1+y/m)$ and DV01 $=D\cdot P\cdot10^{-4}$.
?card
What does immunisation protect against, and what does it leave open?
> A small parallel shift of the curve. Changes of slope and curvature remain, and the hedge must be rebalanced.
?card
Approximate short-period return on a bond.
> $y\,\Delta t-D\,\Delta y+\tfrac12C(\Delta y)^2$.
?recall Derive the immunisation conditions
From memory: match a single liability with two bonds, find the amounts, and explain the remaining gain and the remaining risk.
* Matches present value and money duration
* Solves for the amounts
* Shows that the second-order surplus is $\tfrac12P(C_A-C_L)(\Delta y)^2$ and positive for a barbell
* Explains that non-parallel moves are the price of that gain
> $x_1+x_2=P_L$, $x_1D_1+x_2D_2=P_LD_L$, so $x_1=P_L(D_2-D_L)/(D_2-D_1)$. To second order the surplus after a parallel shift is $\tfrac12P_L(C_A-C_L)(\Delta y)^2>0$, because spreading payments around the same mean time raises convexity. A steepening moves the wings and the middle by different amounts and can cause a first-order loss.
