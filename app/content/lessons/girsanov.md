---
title: Change of measure and Girsanov's theorem
mins: 95
sum: Same paths, different probabilities. The density that turns a risky drift into the riskless rate, new units of account, and rare events made common.
pre: martingales, black-scholes
out: Compute expectations under one measure by weighting another; Prove Girsanov's theorem for a constant drift; Use a change of numeraire to price an exchange option
read: haugh-ct ~ The notes on change of numeraire and Girsanov's theorem. | shreve ~ Volume II, chapters 5 and 9.
---
## Problem | One market, two sets of probabilities

A portfolio manager says that the stock will grow by 9% a year. The option desk across the hall simulates the same stock with growth of 4%, the interest rate. Both are right. The manager forecasts and the desk prices. They agree on which paths are possible and disagree only on how much weight each path deserves.

A **change of measure** is the exact rule for moving between the two. It also has a very practical use. To estimate the probability of a crash that happens once in ten thousand paths, you can simulate a world in which crashes are common and correct for it with weights. The same formula does both jobs.

## Mathematics | Reweighting

:::def Equivalent measures and density
$\Q$ is equivalent to $\P$ if they agree on which events are impossible. Then there is a positive random variable $L=\dfrac{\dd\Q}{\dd\P}$ with $\E^\P[L]=1$ and
$$\E^\Q[X]=\E^\P[L\,X].$$
:::

For a discrete world $L$ is the ratio of the two probabilities of each outcome. For densities it is the ratio of densities, the **likelihood ratio**.

:::thm Girsanov
Let $W$ be a Brownian motion under $\P$ and $\lambda$ a constant (or a suitably bounded adapted process). Define
$$L_T=\exp\Big(-\lambda W_T-\tfrac12\lambda^2T\Big),\qquad\frac{\dd\Q}{\dd\P}=L_T.$$
Then $\tilde W_t=W_t+\lambda t$ is a Brownian motion under $\Q$.
:::

The volatility does not change. It cannot: quadratic variation can be read from a single path, and both measures live on the same paths. **You can change the drift and never the volatility.**

For a stock with $\dd S=\mu S\,\dd t+\sigma S\,\dd W$ choose $\lambda=\dfrac{\mu-r}\sigma$, the **market price of risk**, which is the Sharpe ratio. Then $\dd S=rS\,\dd t+\sigma S\,\dd\tilde W$: the risk-neutral dynamics.

:::def Numeraire
Any traded asset with a positive price can serve as the unit of account. For each numeraire $N$ there is a measure $\Q^N$ under which every price divided by $N$ is a martingale:
$$\frac{V_0}{N_0}=\E^{N}\Big[\frac{V_T}{N_T}\Big].$$
:::

## Derivation | A shifted normal, a shifted path, a cheaper price

:::derive The density for a normal shift
-- Compare two densities
Under $\P$ let $Z\sim\N(0,1)$. We want $\Q$ under which $Z\sim\N(-a,1)$, so that $\tilde Z=Z+a$ is standard normal.
-- Take the ratio
$$L=\frac{e^{-(z+a)^2/2}}{e^{-z^2/2}}=e^{-az-a^2/2}.$$
-- Check the total mass
$\E^\P[e^{-aZ}]=e^{a^2/2}$, so $\E^\P[L]=1$. ✓
:::

:::derive Girsanov for a constant drift
-- Cut $[0,T]$ into steps
$\Delta W_i\sim\N(0,h)$ independently under $\P$. Shift each by $-\lambda h$, using $a=\lambda\sqrt h$ and $Z_i=\Delta W_i/\sqrt h$.
-- Multiply the densities
$$\prod_ie^{-\lambda\Delta W_i-\frac12\lambda^2h}=e^{-\lambda W_T-\frac12\lambda^2T}=L_T.$$
The product collapses because the exponents add. The density depends on the path only through its end point.
-- Conclude
Under $\Q$ the increments $\Delta W_i+\lambda h$ are independent $\N(0,h)$. So $W_t+\lambda t$ has independent normal increments with variance $h$ and continuous paths: a Brownian motion.
:::

:::derive An option to exchange one asset for another
-- State the payoff
$\max(S^1_T-S^2_T,0)$, with volatilities $\sigma_1,\sigma_2$ and correlation $\rho$. No interest rate seems to matter, and it will not.
-- Choose $S^2$ as numeraire
$$\frac{V_0}{S^2_0}=\E^{2}\Big[\Big(\frac{S^1_T}{S^2_T}-1\Big)^+\Big].$$
-- Find the dynamics of the ratio
$R=S^1/S^2$ is a martingale under $\Q^2$, lognormal, with volatility $\sigma^2=\sigma_1^2+\sigma_2^2-2\rho\sigma_1\sigma_2$.
-- Recognise Black-Scholes with zero rate and strike 1
$$V_0=S^1_0\Phi(d_1)-S^2_0\Phi(d_2),\qquad d_{1,2}=\frac{\ln(S^1_0/S^2_0)\pm\frac12\sigma^2T}{\sigma\sqrt T}.$$
This is **Margrabe's formula**. A two-dimensional problem became a one-dimensional one by choosing the right unit.
:::

## Worked example | Three states by hand

A stock at 100 will be 130, 100 or 80 with real probabilities 0.5, 0.3, 0.2. The interest rate is zero. The expected price is $65+30+16=111$.

Suppose that risk-neutral probabilities are 0.30, 0.25, 0.45: $39+25+36=100$. ✓ The density is $L=(0.6,\,0.833,\,2.25)$.

A call with strike 100 pays 30, 0, 0. Its price is $0.30\times30=9.00$. Under the real measure, $\E^\P[LX]=0.5\times0.6\times30=9.00$. The unweighted expected payoff is 15. The gap is the reward for bearing risk: $L$ is large in the bad state, where money is most welcome.

With three states and two assets these probabilities are not unique. The market is incomplete, and $\Q$ is a choice that a model makes for you.

## Experiment | One cloud of paths, two weightings

:::fig girsanov-weight

The paths never move. Only their weights change. Set the drift equal to the rate and the weights become equal.

## Python | Weights at work

```python Price an option from real-world simulations
import numpy as np
import filtration as fl
S0, K, T, mu, r, sig = 100., 110., 1., .10, .03, .25
rng = np.random.default_rng(0); n = 400_000
W = rng.standard_normal(n)*np.sqrt(T)
S = S0*np.exp((mu - sig**2/2)*T + sig*W)                       # simulated with the real drift
lam = (mu - r)/sig
L = np.exp(-lam*W - .5*lam**2*T)
est = np.exp(-r*T)*L*np.maximum(S - K, 0)
print(f"mean of L        {L.mean():.4f}")
print(f"weighted price   {est.mean():.4f} +- {2*est.std()/n**.5:.4f}   Black-Scholes {fl.bs_price(S0, K, T, r, sig):.4f}")
print(f"unweighted       {np.exp(-r*T)*np.maximum(S-K, 0).mean():.4f}   (the discounted expected payoff, not a price)")
print("discounted stock ", (np.exp(-r*T)*L*S).mean().round(3))
```

```python Rare events: importance sampling
from scipy.stats import norm
K = 40.                                                        # a put that is almost never exercised
z = rng.standard_normal(20_000); term = lambda z: S0*np.exp((r - sig**2/2)*T + sig*np.sqrt(T)*z)
plain = np.exp(-r*T)*np.maximum(K - term(z), 0)
shift = (np.log(K/S0) - (r - sig**2/2)*T)/(sig*np.sqrt(T))      # centre the draws on the strike
zs = z + shift
w = np.exp(-shift*zs + .5*shift**2)                             # N(0,1) density over N(shift,1) density
imp = np.exp(-r*T)*np.maximum(K - term(zs), 0)*w
ex = fl.bs_price(S0, K, T, r, sig, "put")
for name, x in (("plain", plain), ("importance", imp)):
    print(f"{name:11s} {x.mean():.3e}  relative error bar {x.std()/len(x)**.5/ex:.1%}")
print(f"exact       {ex:.3e}   variance ratio {plain.var()/imp.var():.0f}")
```

## Validation | Test the theorem itself

```python Is the shifted process a Brownian motion under the new weights?
paths, steps = 200_000, 8; h = T/steps
dW = rng.standard_normal((paths, steps))*np.sqrt(h); L = np.exp(-lam*dW.sum(1) - .5*lam**2*T)
dWt = dW + lam*h
Q = lambda x: (L*x).mean()
print("mean of increments under Q  ", np.array([Q(dWt[:, i]) for i in range(3)]).round(4))
print("variance over h             ", np.array([Q(dWt[:, i]**2)/h for i in range(3)]).round(3))
print("correlation of two increments", round(Q(dWt[:, 0]*dWt[:, 5])/h, 3))
s1, s2, rho, A, B = .3, .2, .4, 100., 95.                        # Margrabe against simulation
z1 = rng.standard_normal(n); z2 = rho*z1 + np.sqrt(1-rho**2)*rng.standard_normal(n)
pay = np.exp(-r)*np.maximum(A*np.exp(r - s1**2/2 + s1*z1) - B*np.exp(r - s2**2/2 + s2*z2), 0)
s = np.sqrt(s1**2 + s2**2 - 2*rho*s1*s2)
print(f"exchange option {pay.mean():.3f} +- {2*pay.std()/n**.5:.3f}   formula {fl.bs_price(A, B, 1, 0, s):.3f}")
```

## Interpretation | What changes and what does not

- **Prices do not depend on the measure.** Each measure is a bookkeeping device. Choose the one that makes the sum short.
- **$\Phi(d_1)$ explained.** It is the probability of exercise when the *stock* is the numeraire. $\Phi(d_2)$ is the probability under the money-market measure.
- **Risk managers use $\P$ and pricers use $\Q$.** A VaR from risk-neutral paths answers the wrong question, and so does a price from forecast paths.

## Limits | Where the weights fail

- **Large shifts over long periods.** $L_T$ becomes extremely skewed. A few paths carry all the weight and the estimate is useless although it is unbiased.
- **Volatility cannot be reweighted.** Two models with different volatility are not equivalent.
- **Incomplete markets.** With jumps or random volatility there are many choices of $\Q$, and the data on option prices must select one.

## Assessment

:::quiz girsanov

=== questions
?mc gi1 1 change of measure
Under a change of measure from $\P$ to an equivalent $\Q$, what can change for a diffusion?
* Its drift, but not its volatility
- Its volatility, but not its drift
- Both its drift and its volatility
- The set of possible paths
> The quadratic variation can be computed from one path, so it is the same under both.
?mc gi2 1 densities
The density $\dd\Q/\dd\P$ is typically largest in states where
* the market has fallen, because insurance against bad states is expensive
- the market has risen, because payoffs are larger
- the probability under $\P$ is largest
- the interest rate is highest
> With a positive risk premium, $L=e^{-\lambda W-\dots}$ is large when $W$ is very negative.
?mc gi3 1 numeraire
In the Black-Scholes formula, $\Phi(d_1)$ is
* the probability of exercise under the measure that uses the stock as numeraire
- the probability of exercise under the real-world measure
- the probability of exercise under the risk-neutral measure
- a sensitivity with no meaning as a probability
> $\Phi(d_2)$ is the risk-neutral probability. Taking the stock as unit of account shifts the drift by $\sigma^2$ and gives $\Phi(d_1)$.
?num gi4 market price of risk | (0.11-0.03)/0.2 | 0.001
A stock has expected return 11%, volatility 20%, and the rate is 3%. What $\lambda$ makes it risk-neutral?
> $(0.11-0.03)/0.20=0.4$: its Sharpe ratio.
?num gi5 densities | 0.2*(0.35/0.2)*50 | 0.01
A claim pays 50 in a state with real probability 0.20 and risk-neutral probability 0.35, and nothing otherwise. With zero rates, what is its price?
> $\E^\P[LX]=0.20\times\frac{0.35}{0.20}\times50=17.5$.
?expr gi6 exchange options | a,b,c | (a^2+b^2-2*c*a*b)^0.5
Two assets have volatilities $a$ and $b$ and correlation $c$. What volatility enters Margrabe's formula?
> The volatility of the ratio $S^1/S^2$.
?code gi7 4 importance sampling | Debug: weights that do not average to one
This function estimates $\P(Z>c)$ by drawing from a normal centred at $c$. The estimate for $c=4$ is wrong by a large factor. Correct the weights.
```starter
import numpy as np

def tail_prob(c, n=100_000, seed=0):
    """Importance-sampling estimate of P(Z > c) and its standard error."""
    z = np.random.default_rng(seed).standard_normal(n) + c
    w = np.exp(-c*z)
    x = (z > c) * w
    return x.mean(), x.std() / np.sqrt(n)
```
```tests
import numpy as np
from scipy.stats import norm
def test_four():
    "P(Z > 4) within four standard errors"
    p, se = tail_prob(4.); assert abs(p - norm.sf(4)) < 4*se, f"got {p:.3e}, expected {norm.sf(4):.3e}"
def test_six():
    "P(Z > 6) with a relative error below 3%"
    p, se = tail_prob(6.); assert abs(p/norm.sf(6) - 1) < .03, f"got {p:.3e}, expected {norm.sf(6):.3e}"
def test_zero():
    "c = 0 reduces to plain simulation"
    p, se = tail_prob(0.); assert abs(p - .5) < 4*se
```
```sol
import numpy as np

def tail_prob(c, n=100_000, seed=0):
    z = np.random.default_rng(seed).standard_normal(n) + c
    w = np.exp(-c*z + 0.5*c*c)             # ratio of N(0,1) to N(c,1) densities
    x = (z > c) * w
    return x.mean(), x.std() / np.sqrt(n)
```
! Write both densities and divide: $e^{-z^2/2}/e^{-(z-c)^2/2}$.
?open gi8 model use
A colleague simulates risk-neutral paths of an equity index for ten years and reports the 5% quantile as the bank's "worst case for planning". Explain the error, estimate its size with rough numbers, and say what should be done.
* States that risk-neutral drift omits the equity premium, so quantiles are too low for a real-world forecast
* Quantifies: premium times years, for example 5% × 10 as a shift in logs
* Notes that the volatility assumption also differs: implied is on average above realised
* Recommends real-world drift with uncertainty about that drift
* Mentions that the choice can be deliberate if conservative, but must be declared
> Risk-neutral paths grow at the interest rate. The real index is expected to earn a premium of roughly 5% a year, so after ten years the log price is centred about 0.5 higher, a factor of 1.6. The reported quantile is therefore too pessimistic by about that factor. If implied volatility was used, the range is also too wide. For planning simulate under $\P$ with a premium drawn from a distribution (say 2% to 8%) to reflect how little we know about it, and with realistic volatility. Using a lower drift on purpose as a cautious scenario is defensible, but it is then an assumption and not a consequence of option prices.
?card
Girsanov's density for a constant market price of risk $\lambda$, and what it does.
> $L_T=e^{-\lambda W_T-\lambda^2T/2}$. Under $\Q$, $W_t+\lambda t$ is a Brownian motion.
?card
Pricing with a general numeraire $N$.
> $V_0=N_0\,\E^N[V_T/N_T]$.
?card
Why can volatility not be changed by a change of measure?
> It is visible on a single path through quadratic variation, and equivalent measures share the same possible paths.
?recall Prove Girsanov for constant drift
From memory: derive the density that turns a Brownian motion with drift into a driftless one, and explain why the exponent contains $-\tfrac12\lambda^2T$.
* Computes the ratio of two normal densities for one step
* Multiplies the ratios over independent steps and lets exponents add
* Obtains $L_T=e^{-\lambda W_T-\lambda^2T/2}$
* Explains that the second term makes the mean of $L_T$ equal to one
> For one step the ratio of $\N(-\lambda h,h)$ to $\N(0,h)$ at $x$ is $e^{-\lambda x-\lambda^2h/2}$. Independence lets us multiply, giving $L_T=e^{-\lambda W_T-\lambda^2T/2}$. Under these weights every increment has mean $-\lambda h$ and variance $h$, so $W_t+\lambda t$ is a Brownian motion. Since $\E e^{-\lambda W_T}=e^{\lambda^2T/2}$, the second term normalises the total probability to one.
