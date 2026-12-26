---
title: Time value, compounding and annuities
mins: 75
sum: Moving money through time. Compounding conventions, present value, annuities, loans and savings plans, and the traps in quoted rates.
pre: 
out: Convert between any two compounding conventions; Derive and use the annuity formula; Compare projects by present value and explain when internal rate of return misleads
read: haugh-fe ~ The first notes, on present value and deterministic cash flows. | hull ~ The chapter on interest rates, for market conventions.
---
## Problem | Three offers, three languages

One bank offers 8.90% compounded daily. Another offers 9.00% compounded monthly. A third offers 9.35% as an effective annual yield. Which is best for a deposit? They cannot be compared until they speak the same language.

And why does money have a price at all? Because a rupee today can be put to work, a rupee today is worth more than a rupee next year. Everything in finance that involves a date rests on that sentence. The machinery is small: one conversion rule and one sum.

## Mathematics | Rates are a language

:::def Compounding
A nominal annual rate $R$ compounded $m$ times a year turns 1 into $(1+R/m)^{m}$ after one year. The **effective annual rate** is $y=(1+R/m)^m-1$. As $m\to\infty$ the growth factor tends to $e^{R}$: **continuous compounding**.
:::

Two quotes are equivalent if they give the same growth over the same time:
$$\Big(1+\frac{R_m}{m}\Big)^m=e^{R_c}\quad\Longleftrightarrow\quad R_c=m\ln\Big(1+\frac{R_m}m\Big),\quad R_m=m\big(e^{R_c/m}-1\big).$$

:::def Discount factor and present value
The discount factor $D(t)$ is the price today of one unit paid at $t$. A stream $c_1,\dots,c_n$ at times $t_k$ has present value $\sum_kc_kD(t_k)$. With a flat continuous rate, $D(t)=e^{-rt}$.
:::

The **net present value** (NPV) of a project subtracts its cost. The **internal rate of return** (IRR) is the rate at which the NPV is zero.

## Derivation | The number e, and the annuity

:::derive Why continuous compounding gives $e$
-- Take logarithms of the growth factor
$\ln(1+R/m)^m=m\ln(1+R/m)$.
-- Expand
$\ln(1+x)=x-\tfrac12x^2+\dots$, so $m\ln(1+R/m)=R-\dfrac{R^2}{2m}+\dots\to R$.
-- Read the speed of convergence
The gap is about $R^2/(2m)$. For $R=9\%$ daily compounding is within 0.001 percentage points of the continuous limit. Beyond daily, more frequent compounding is a slogan and not a benefit.
:::

:::derive The annuity formula
-- Write the sum
A payment of 1 at the end of each of $n$ periods, at rate $i$ per period, is worth $A=v+v^2+\dots+v^n$ with $v=1/(1+i)$.
-- Multiply and subtract
$(1+i)A=1+v+\dots+v^{n-1}$. Subtracting, $iA=1-v^n$:
$$A=\frac{1-(1+i)^{-n}}{i}.$$
-- Read it as a trade
Lend 1. Receive interest $i$ each period and your 1 back at the end. That is worth exactly 1: $iA+v^n=1$. The formula is this identity rearranged.
-- Let it grow, or last for ever
If payments grow at $g<i$ from a first payment of 1, the perpetual value is $\dfrac{1}{i-g}$. As $g$ approaches $i$ the value explodes, which is why valuations built on perpetual growth are so sensitive.
:::

## Worked example | Offers, a savings plan, and a long loan

**The three offers.** Effective annual yields: $(1+0.089/365)^{365}-1=9.31\%$, then $(1.0075)^{12}-1=9.38\%$, then 9.35%. The monthly offer wins, narrowly, although its quote is neither the highest number nor the most frequent compounding.

**A monthly savings plan.** You invest 10,000 at the end of each month for 20 years and earn 1% a month. The future value is
$$10{,}000\,\frac{1.01^{240}-1}{0.01}=9{,}892{,}554.$$
You paid in 2,400,000. Three quarters of the final sum is growth, and most of that arrives in the last years. At 0.8% a month the total is 7,211,000: a small change in the rate matters more than a small change in the contribution.

**A valuation.** A share will pay 5 next year, growing at 4% for ever, and you require 9%. The value is $5/(0.09-0.04)=100$. If growth is 5% it is 125, and at 3% it is 83. One percentage point of assumed growth moves the price by a quarter.

## Experiment | One stream, any rate

:::fig npv-curve

Give the project a large final cost. The curve then crosses zero twice, and "the" internal rate of return no longer exists.

## Python | Conversions, streams and roots

```python One conversion function
import numpy as np
from scipy.optimize import brentq
def convert(rate, frm, to):
    """Convert an annual rate between compounding frequencies. Use np.inf for continuous."""
    growth = np.exp(rate) if np.isinf(frm) else (1 + rate/frm)**frm
    return np.log(growth) if np.isinf(to) else to*(growth**(1/to) - 1)
for r, m in ((.0890, 365), (.0900, 12), (.0935, 1)):
    print(f"{r:.2%} at {m:3d} a year  = {convert(r, m, 1):.3%} effective = {convert(r, m, np.inf):.3%} continuous")
```

```python Net present value, and every internal rate of return
def npv(rate, cash):
    t = np.arange(len(cash)); return (np.asarray(cash, float)/(1 + rate)**t).sum()
def irrs(cash, lo=-.9, hi=5, n=6000):
    """All rates in the range at which the NPV changes sign."""
    g = np.linspace(lo, hi, n); v = [npv(x, cash) for x in g]
    return [brentq(npv, g[i], g[i+1], args=(cash,)) for i in range(n-1) if v[i]*v[i+1] < 0]
A, B = [-100, 0, 0, 160], [-100, 70, 60]
for name, c in (("A, slow", A), ("B, fast", B)):
    print(name, "IRR", [round(x, 4) for x in irrs(c)], " NPV at 5%:", round(npv(.05, c), 2), " at 15%:", round(npv(.15, c), 2))
mine = [-100, 230, -132]                          # profit first, then a clean-up cost
print("mine IRRs", [round(x, 4) for x in irrs(mine)], " NPV at 5%:", round(npv(.05, mine), 2), " at 15%:", round(npv(.15, mine), 2))
```

Project B has the higher IRR, yet at 5% project A creates more value. The mine has two internal rates of return, 10% and 20%, and is worth having only between them.

## Validation | Identities that must hold

```python Consistency checks
annuity = lambda i, n: (1 - (1+i)**-n)/i
print("conversion round trip :", abs(convert(convert(.07, 4, np.inf), np.inf, 4) - .07) < 1e-15)
print("lend-one identity     :", abs(.07*annuity(.07, 10) + 1.07**-10 - 1) < 1e-15)
print("sum equals formula    :", abs(sum(1.07**-k for k in range(1, 11)) - annuity(.07, 10)) < 1e-12)
print("long annuity to 1/i   :", annuity(.07, 1000), 1/.07)
print("tiny rate to n        :", annuity(1e-9, 10))
```

The last line is a limit test. At $i=0$ the formula is 0/0, and production code needs a branch for it. You met this in [[lesson-python-core|the loan function]].

## Interpretation | How practitioners use this

- **Ask for the convention before the number.** "Five percent" is incomplete without compounding and day count.
- **Use NPV to choose and IRR to describe.** IRR ignores scale and assumes that cash can be reinvested at the IRR itself.
- **Duration is hiding here.** The further away the cash, the more its present value reacts to the rate.

## Limits | What one flat rate ignores

- **Rates differ by maturity.** The yield curve replaces $r$ by a function. That is [[lesson-yield-curve|a later lesson]].
- **Cash flows are uncertain.** Raising the discount rate "for risk" mixes time and risk. Derivative pricing separates them.
- **Inflation.** Discount nominal cash at nominal rates and real cash at real rates. Never mix them.

## Assessment

:::quiz time-value

=== questions
?mc tv1 1 compounding
A quoted rate of 6% continuous is converted to semi-annual compounding. The new quote is
* higher than 6%, because fewer compoundings need a higher rate for the same growth
- lower than 6%, because interest is paid less often
- exactly 6%, because the investment is the same
- 3%, because the year is split in two
> $2(e^{0.03}-1)=6.09\%$. The quote changes, the growth does not.
?mc tv2 1 internal rate of return
Project X costs 1 and returns 2 in a year. Project Y costs 100 and returns 130 in a year. The two exclude each other, and money costs 10%. You should
* choose Y, because it creates more value although its IRR is lower
- choose X, because its IRR is 100%
- choose neither, because the IRRs disagree with the cost of money
- be indifferent, because both have positive NPV
> NPV of X is 0.82 and of Y 18.2. IRR ignores scale.
?mc tv3 1 perpetual growth
A valuation uses growth of 4% for ever and a discount rate of 7%. If growth is really 5%, the value
* rises by 50%
- rises by 1%
- rises by 25%
- doubles
> $1/(0.07-0.04)=33.3$ becomes $1/(0.07-0.05)=50$.
?num tv4 compounding | (1+0.12/4)**4-1 | 0.0002
What is the effective annual rate of 12% compounded quarterly, as a decimal?
> $1.03^4-1=0.1255$.
?num tv5 annuities | 1000*(1-1.05**-8)/0.05 | 0.5
What is the present value of 1,000 paid at the end of each year for 8 years, at 5%?
> $1000\times\dfrac{1-1.05^{-8}}{0.05}=6{,}463.2$.
?expr tv6 conversions | r,m | m*(exp(r/m)-1)
Convert a continuously compounded rate $r$ to the equivalent rate compounded $m$ times a year.
> Match growth over one period: $1+R/m=e^{r/m}$.
?code tv7 3 present value | Value any schedule at any convention
Write `pv(cash, times, rate, m)`: the present value of `cash[i]` paid at `times[i]` years, where `rate` is annual and compounded `m` times a year. `m` may be `np.inf`. Times need not be whole numbers.
```starter
import numpy as np

def pv(cash, times, rate, m):
    # your code here
    ...
```
```tests
import numpy as np
def test_annual():
    "Annual compounding, two payments"
    assert abs(pv([100, 100], [1, 2], .1, 1) - (100/1.1 + 100/1.21)) < 1e-10
def test_continuous():
    "Continuous compounding, a payment after 1.5 years"
    assert abs(pv([50], [1.5], .06, np.inf) - 50*np.exp(-.09)) < 1e-10
def test_equivalent():
    "Equivalent rates give the same value"
    c, t = [5, 5, 105], [.5, 1, 1.5]; r2 = 2*(np.exp(.07/2)-1); assert abs(pv(c, t, r2, 2) - pv(c, t, .07, np.inf)) < 1e-10
def test_zero():
    "At a zero rate, value is the sum"
    assert abs(pv([1, 2, 3], [1, 2, 3], 0, 4) - 6) < 1e-12
```
```sol
import numpy as np

def pv(cash, times, rate, m):
    cash, times = np.asarray(cash, float), np.asarray(times, float)
    r = rate if np.isinf(m) else m * np.log1p(rate / m)      # first convert to a continuous rate
    return float((cash * np.exp(-r * times)).sum())
```
! Convert the rate to continuous compounding once, then discount with $e^{-rt}$.
?open tv8 valuation judgement
A pitch values a company at 100 with growth of 6% for ever and a discount rate of 9%. Write a short critique with numbers.
* Shows the sensitivity to the gap of three points, with at least two alternatives
* Points out that growth above the economy's long-run nominal growth cannot last for ever
* Notes the share of the value that comes from distant years
* Suggests a finite growth period, then a lower rate
* Avoids claiming a precise correct value
> The value is proportional to $1/(9\%-6\%)$. At 5% growth it is 75, at 4% it is 60, and at a 10% discount rate with 6% growth again 75. A company that grows faster than the economy for ever eventually becomes the economy. The first ten years contribute only $1-(1.06/1.09)^{10}=24\%$ of the value, so 76% rests on what happens later. A better model has explicit forecasts for some years, then a fade to perhaps 3 to 4%, and a table of values rather than one number.
?card
Convert a rate compounded $m$ times to continuous compounding, and back.
> $R_c=m\ln(1+R_m/m)$ and $R_m=m(e^{R_c/m}-1)$.
?card
The annuity formula, and the trade that proves it.
> $A=(1-(1+i)^{-n})/i$. Lending 1 returns $i$ each period and 1 at the end, so $iA+(1+i)^{-n}=1$.
?card
Two reasons not to rank projects by IRR.
> It ignores scale, and with changing signs there may be several IRRs or none.
