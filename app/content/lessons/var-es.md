---
title: Value at Risk and expected shortfall
mins: 95
sum: One number for the worst case, its rival, and how to test both. Quantiles, coherence, extreme values and backtests.
pre: inference, historical-volatility
out: Compute VaR and ES by three methods with error bars; Prove that ES is subadditive and show that VaR is not; Backtest a risk model and interpret the result
read: haugh-qrm ~ The notes on risk measures and extreme value theory. | hull ~ The chapters on value at risk and expected shortfall. | artzner ~ The axioms of coherence.
---
## Problem | "We should lose more than this once in a hundred days"

A trading book reports a one-day 99% Value at Risk of 10 million. The board hears: "we will not lose more than 10 million". The statement says nearly the opposite. On about two or three days a year the loss *will* be larger, and the number says nothing about how much larger. It could be 11 or 400.

In August 2007 the finance chief of Goldman Sachs spoke of seeing "25-standard-deviation moves, several days in a row". Under a normal distribution one such day would not be expected in the life of the universe. The market was not unlucky. The model was wrong. This lesson is about measuring tail risk and, just as important, about finding out whether your measure deserves trust.

## Mathematics | Two measures of the tail

Let $L$ be the loss over a horizon.

:::def VaR and expected shortfall
$$\text{VaR}_\alpha=\inf\{x:\P(L\le x)\ge\alpha\},\qquad\text{ES}_\alpha=\frac1{1-\alpha}\int_\alpha^1\text{VaR}_u\,\dd u.$$
For a continuous distribution $\text{ES}_\alpha=\E[L\mid L\ge\text{VaR}_\alpha]$: the average loss on a bad day.
:::

For normal losses with mean $m$ and standard deviation $s$,
$$\text{VaR}_\alpha=m+s\,z_\alpha,\qquad\text{ES}_\alpha=m+s\,\frac{\varphi(z_\alpha)}{1-\alpha}.$$

At 99%: $z=2.326$ and the ES multiplier is 2.665. At 97.5% the ES multiplier is 2.338. This near-equality is why regulators could move from 99% VaR to 97.5% ES in the Basel rules without changing the level for normal risks, while becoming stricter for fat tails.

:::def Coherent risk measure (Artzner, Delbaen, Eber, Heath, 1999)
Monotone, translation-invariant, positively homogeneous and **subadditive**: $\rho(X+Y)\le\rho(X)+\rho(Y)$. Merging portfolios must not create risk. ES is coherent. VaR is not subadditive in general.
:::

**Extreme value theory** gives the shape of far tails. For high thresholds $u$ the excess $L-u$ follows approximately a generalised Pareto distribution, $\P(L-u>y\mid L>u)\approx(1+\xi y/\beta)^{-1/\xi}$. The tail index $\xi$ for daily equity returns is typically 0.2 to 0.4, and 0 for the normal.

## Derivation | Subadditivity, and the noise in a quantile

:::derive ES is subadditive
-- Write ES as a maximum
$\text{ES}_\alpha(L)=\max\big\{\E[LQ]:0\le Q\le\tfrac1{1-\alpha},\ \E Q=1\big\}$. The best $Q$ puts the largest allowed weight on the worst outcomes, which gives the average of the worst $1-\alpha$.
-- Apply it to a sum
For every admissible $Q$, $\E[(X+Y)Q]=\E[XQ]+\E[YQ]\le\text{ES}(X)+\text{ES}(Y)$.
-- Take the maximum on the left
$\text{ES}(X+Y)\le\text{ES}(X)+\text{ES}(Y)$. ∎
-- Break VaR with two bonds
Each of two independent bonds loses 100 with probability 0.9%. Each alone has 99% VaR of zero. Together $\P(\text{any loss})=1.79\%>1\%$, so the VaR of the pair is 100. Diversification "created" risk.
:::

:::derive How precise is a historical VaR?
-- Count exceedances
With $n$ days, the number of losses above the true quantile $q$ is binomial with mean $n(1-\alpha)$ and variance $n\alpha(1-\alpha)$.
-- Translate counts into losses
Near $q$, a change $\Delta q$ alters the expected count by $n f(q)\Delta q$, with density $f$.
-- Combine
$$\operatorname{se}(\hat q)\approx\frac{1}{f(q)}\sqrt{\frac{\alpha(1-\alpha)}{n}}.$$
-- Put in numbers
Normal losses with $s=1\%$, $n=500$, $\alpha=0.99$: $f(q)=\varphi(2.326)/0.01=2.67$, so the standard error is $0.00445/2.67=0.17\%$ against a VaR of 2.33%. A relative error of 7%, and more with fat tails. A report with three decimals pretends to knowledge that nobody has.
:::

## Worked example | Five hundred days in one hand

Of 500 daily losses the ten largest are, in percent: 6.1, 4.8, 4.4, 3.9, 3.5, 3.4, 3.1, 3.0, 2.9, 2.8. The standard deviation is 1.2% and the mean is about zero.

- **Historical 99% VaR**: the fifth to sixth largest loss, about 3.4%.
- **Historical 99% ES**: the average of the five largest: $(6.1+4.8+4.4+3.9+3.5)/5=4.54\%$.
- **Normal**: VaR $=2.326\times1.2=2.79\%$, ES $=2.665\times1.2=3.20\%$.
- The ratio ES/VaR is 1.34 in the data and 1.15 for the normal. For a tail index $\xi$ it tends to $1/(1-\xi)$, which here suggests $\xi\approx0.25$.

**Breaches.** The normal VaR of 2.79% was exceeded on all ten of these days: 10 against 5 expected.

## Experiment | Merge two books

:::fig var-subadd

Find a default probability for which the VaR of the merged portfolio is *more* than twice that of one book. ES never does this.

## Python | Three estimates and a verdict

```python VaR and ES of the S&P 500 with error bars
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy import stats
import filtration as fl
d = fl.load("spx_vix"); r = np.log(d.spx).diff().dropna(); L = -r.values; a = .99
def hist_(x): v = np.quantile(x, a); return v, x[x >= v].mean()
def normal(x): z = stats.norm.ppf(a); return x.mean() + z*x.std(), x.mean() + x.std()*stats.norm.pdf(z)/(1-a)
def evt(x, q=.95):
    u = np.quantile(x, q); y = x[x > u] - u; xi, _, b = stats.genpareto.fit(y, floc=0); p = (1-q)/(1-a)
    v = u + b/xi*(p**xi - 1); return v, (v + b - xi*u)/(1 - xi)
rng = np.random.default_rng(0)
for name, f in (("historical", hist_), ("normal", normal), ("extreme value", evt)):
    v, e = f(L); B = []
    for _ in range(200):
        i = (rng.integers(0, len(L)-20, len(L)//20)[:, None] + np.arange(20)).ravel(); B.append(f(L[i]))       # block bootstrap
    s = np.std(B, 0); print(f"{name:14s} VaR {v:.2%} +- {2*s[0]:.2%}   ES {e:.2%} +- {2*s[1]:.2%}")
print("tail index", round(stats.genpareto.fit(L[L > np.quantile(L, .95)] - np.quantile(L, .95), floc=0)[0], 2))
```

```python A backtest: constant, rolling and volatility-scaled VaR
def report(name, var, loss):
    x = loss > var; n, k = len(x), int(x.sum()); lr, p = fl.kupiec(k, n, a)
    days = np.where(x)[0]; near = (np.diff(days) <= 10).mean() if k > 1 else 0.0          # clustering: is the next breach close?
    print(f"{name:28s} breaches {k:3d} (expected {n*(1-a):.0f})  Kupiec p {p:.3f}   next breach within 10 days {near:.0%} (independent: {1-(1-(1-a))**10:.0%})")
t0 = 1000; loss = L[t0:]
roll = np.array([np.quantile(L[t-500:t], a) for t in range(t0, len(L))])
h = np.sqrt(fl.ewma_var(r.values, .94))                                       # uses returns up to yesterday
z = L/h; fhs = np.array([np.quantile(z[max(21, t-1000):t], a) for t in range(t0, len(L))])*h[t0:]
report("constant (first 1,000 days)", np.full(len(loss), np.quantile(L[:t0], a)), loss); report("rolling 500 days", roll, loss)
report("EWMA, normal", 2.326*h[t0:], loss); report("EWMA, historical shocks", fhs, loss)
yr = d.index[t0+1:]; plt.plot(yr, -100*loss, lw=.4, color="grey"); plt.plot(yr, -100*roll, label="rolling"); plt.plot(yr, -100*fhs, lw=.8, label="EWMA with historical shocks"); plt.legend(); plt.title("S&P 500 daily returns and two VaR limits, %");
```

A good model needs two properties: the right *number* of breaches, and breaches that do not come in clusters. Independent breaches at 1% would be followed by another within ten days about 10% of the time. For the rolling window the figure is 52%: it is late in every crisis. Rescaling past shocks to today's volatility ("filtered historical simulation") gets the number right and cuts the clustering to 21%. That is much better, and still not perfect.

## Validation | Test the estimators where the truth is known

```python Known distribution, known answers
nu = 4; sc = .01/np.sqrt(nu/(nu-2)); q = stats.t.ppf(a, nu); v0 = sc*q; e0 = sc*stats.t.pdf(q, nu)/(1-a)*(nu + q*q)/(nu-1)
print(f"truth: VaR {v0:.3%}, ES {e0:.3%}")
for name, f in (("historical", hist_), ("normal", normal), ("extreme value", evt)):
    E = np.array([f(sc*rng.standard_t(nu, 1000)) for _ in range(400)]); print(f"{name:14s} VaR bias {E[:,0].mean()/v0-1:6.1%} spread {E[:,0].std()/v0:5.1%}    ES bias {E[:,1].mean()/e0-1:6.1%} spread {E[:,1].std()/e0:5.1%}")
p = .009; pair = [0]*0 + [(1-p)**2, 2*p*(1-p), p*p]; print("two bonds: P(loss) =", round(1-pair[0], 4), " so VaR 99% is 0 alone and 100 together")
print("ES alone", round(100*p/.01, 1), "  together", round((200*pair[2] + 100*(.01 - pair[2]))/.01, 1), " <= 2 x alone")
```

## Interpretation | How to use a risk number

- **As a relative measure:** compare days, desks and strategies computed in the same way.
- **As a test:** the breach count tells whether the model is honest.
- **Never as a maximum loss.** For that, use [[lesson-stress-performance|stress tests]].

## Limits | Beyond the quantile

- **Square-root-of-time scaling** from one to ten days assumes independent returns with constant volatility.
- **Liquidity.** A one-day horizon assumes that you can sell in a day.
- **Gaming.** A trader limited by VaR can sell insurance against events rarer than 1%. VaR does not see it.

## Assessment

:::quiz var-es

=== questions
?mc ve1 1 VaR
A one-day 95% VaR of 2 million means that
* on about one day in twenty the loss will exceed 2 million
- the maximum loss is 2 million with 95% confidence
- the average loss on bad days is 2 million
- the portfolio loses 2 million on 5% of days
> VaR is a threshold. It says nothing about the size of losses beyond it.
?mc ve2 1 coherence
Why is subadditivity desirable?
* Merging two portfolios should not look riskier than keeping them apart
- Risk should grow in proportion to size
- Larger losses should have higher weight
- Risk should be independent of currency
> Without it a bank could lower its reported risk by splitting itself into pieces.
?mc ve3 1 backtesting
A VaR model has exactly the expected number of breaches in ten years, but most happened within three months. This shows that
* the model does not react to changing volatility
- the model is adequate
- the confidence level is too low
- losses are independent
> Breaches should be unpredictable. Clusters mean that risk was underestimated in turbulent periods and overestimated in calm ones.
?num ve4 normal ES | 0.012*0.26652142*10 | 0.0003
Losses are normal with mean 0 and standard deviation 1.2%. What is the 99% expected shortfall, as a decimal? ($\varphi(2.3263)=0.026652$.)
> $0.012\times0.026652/0.01=0.0320$.
?num ve5 breaches | 1-exp(-2.5)*(1+2.5+2.5**2/2+2.5**3/6+2.5**4/24) | 0.005
A correct 99% VaR model runs for 250 days. Approximate the probability of 5 or more breaches (use a Poisson distribution with mean 2.5).
> $1-\P(N\le4)=0.109$. Five breaches are not rare for a correct model. Tests with one year of data have little power.
?expr ve6 tail index | v,x | v/(1-x)
For a tail with index $x$ (generalised Pareto, far in the tail), what is ES approximately, in terms of VaR $v$?
> $\text{ES}/\text{VaR}\to1/(1-\xi)$.
?code ve7 3 expected shortfall | VaR and ES from weighted scenarios
Write `var_es(losses, probs, alpha)` for a discrete distribution. VaR is the smallest loss $x$ with $\P(L\le x)\ge\alpha$. ES is $\frac1{1-\alpha}\int_\alpha^1\text{VaR}_u\dd u$, so the scenario at the quantile may count only in part.
```starter
import numpy as np

def var_es(losses, probs, alpha):
    # your code here
    ...
```
```tests
import numpy as np
def test_two_bonds():
    "One bond and two bonds"
    v, e = var_es([0, 100], [.991, .009], .99); assert v == 0 and abs(e-90) < 1e-9, (v, e); v, e = var_es([0, 100, 200], [.991**2, 2*.009*.991, .009**2], .99); assert v == 100 and abs(e-(100+100*.009**2/.01)) < 1e-9, (v, e)
def test_unsorted():
    "Scenarios may come in any order"
    assert np.allclose(var_es([5, 1, 3, 2, 4], [.2]*5, .8), var_es([1, 2, 3, 4, 5], [.2]*5, .8))
def test_partial():
    "The quantile scenario counts in part"
    v, e = var_es([1, 2, 3, 4], [.25]*4, .6); assert v == 3 and abs(e - (4*.25+3*.15)/.4) < 1e-9, (v, e)
def test_subadditive():
    "ES is subadditive on random scenarios"
    rng = np.random.default_rng(0)
    for _ in range(50):
        x, y, p = rng.normal(size=30)**3, rng.normal(size=30)**3, rng.dirichlet(np.ones(30)); assert var_es(x+y, p, .9)[1] <= var_es(x, p, .9)[1] + var_es(y, p, .9)[1] + 1e-9
```
```sol
import numpy as np

def var_es(losses, probs, alpha):
    x, p = np.asarray(losses, float), np.asarray(probs, float)
    o = np.argsort(x); x, p = x[o], p[o]; c = np.cumsum(p)
    k = min(np.searchsorted(c, alpha - 1e-12), len(x) - 1)
    tail = (p[k+1:] * x[k+1:]).sum() + (1 - alpha - p[k+1:].sum()) * x[k]     # the quantile fills the rest
    return x[k], tail / (1 - alpha)
```
! Give full weight to scenarios beyond the quantile, and to the quantile scenario only what is missing to reach $1-\alpha$.
?open ve8 communication
Write a half-page note to a board that currently receives only a daily 99% VaR. Explain what the number does and does not tell them, and propose three additions.
* States correctly what VaR means, with a frequency in days per year
* Says that it gives no information about the size of larger losses
* Mentions its uncertainty and dependence on recent calm or turbulent data
* Proposes expected shortfall, stress scenarios, a breach history or concentration
* Uses plain language and an example in money
> "Our 99% VaR is 10 million. On two or three trading days a year we expect to lose more. The figure does not say how much more, and it is itself an estimate: 8 or 12 would be equally consistent with our data. It rises after turbulent markets and is lowest just before trouble begins. I propose three additions. First, expected shortfall, the average loss on those worst days, now about 14 million. Second, five fixed scenarios, among them October 2008 and a two-point rise in interest rates, with the loss in each and the positions that cause it. Third, a chart of the last three years that marks each day on which the loss exceeded the VaR, so that you can see whether we warn you often enough, and not in clusters."
?card
Normal VaR and ES at level $\alpha$.
> $m+sz_\alpha$ and $m+s\varphi(z_\alpha)/(1-\alpha)$. At 99% the multipliers are 2.326 and 2.665.
?card
Give an example in which VaR is not subadditive.
> Two independent bonds, each losing 100 with probability 0.9%. Each has 99% VaR 0, together 100.
?card
Which two properties must VaR breaches have?
> The right frequency, and independence over time.
?recall Prove that ES is subadditive
From memory: prove that expected shortfall is subadditive, using its form as a maximum, and give the counterexample for VaR.
* States the representation with densities bounded by $1/(1-\alpha)$
* Splits the expectation of the sum
* Bounds each part by its own maximum and takes the maximum on the left
* Gives a VaR counterexample with probabilities
> $\text{ES}(L)=\max\E[LQ]$ over $0\le Q\le\frac1{1-\alpha}$, $\E Q=1$. For any such $Q$, $\E[(X+Y)Q]\le\text{ES}(X)+\text{ES}(Y)$, so the maximum over $Q$ satisfies the same bound. For VaR take two independent bonds with default probability 0.9%: each VaR at 99% is zero, and $\P(\text{at least one default})=1.79\%$ makes the joint VaR 100.
