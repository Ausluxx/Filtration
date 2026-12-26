---
title: Greeks, dividends and running a hedge
mins: 100
sum: What an options desk does all day. Merton's extension, the family of sensitivities, the profit of a delta hedge and the cost of adjusting it.
pre: black-scholes, calculus
out: Extend Black-Scholes to dividends and currencies; Neutralise several Greeks at once; Attribute and predict the profit of a hedged position, including costs
read: hull ~ The chapters on Greek letters and on currency and index options. | haugh-fe ~ The notes on Black-Scholes and the Greeks.
---
## Problem | You sold an option. Now what?

A client buys 1,000 three-month calls from you for 4.36 each. You receive 4,360. If the stock jumps, you may lose many times that. You have no view on the stock. You want to keep a small, steady profit whatever happens.

So you buy stock against the calls. How many shares? How often should you adjust? What if volatility rises, which no number of shares can offset? And after a month, when the book shows a loss, was that bad luck, a bad price, or a mistake? The Greeks answer all four questions.

## Mathematics | Sensitivities as positions

:::def Black-Scholes-Merton
For an underlying with continuous yield $q$ (a dividend yield, or the foreign rate for a currency),
$$C=Se^{-qT}\Phi(d_1)-Ke^{-rT}\Phi(d_2),\qquad d_{1,2}=\frac{\ln(S/K)+(r-q\pm\frac12\sigma^2)T}{\sigma\sqrt T}.$$
:::

| Greek | Definition | Call | It answers |
|---|---|---|---|
| Delta | $V_S$ | $e^{-qT}\Phi(d_1)$ | how many shares to hold |
| Gamma | $V_{SS}$ | $e^{-qT}\varphi(d_1)/(S\sigma\sqrt T)$ | how fast the hedge goes stale |
| Vega | $V_\sigma$ | $Se^{-qT}\varphi(d_1)\sqrt T$ | exposure to implied volatility |
| Theta | $V_t$ | negative for most long options | the daily rent |
| Rho | $V_r$ | $KTe^{-rT}\Phi(d_2)$ | exposure to interest rates |
| Vanna | $V_{S\sigma}$ | $-e^{-qT}\varphi(d_1)d_2/\sigma$ | how delta moves with volatility |
| Volga | $V_{\sigma\sigma}$ | vega $\cdot d_1d_2/\sigma$ | how vega moves with volatility |

Greeks add up across a book, because differentiation is linear. A position is **delta-neutral** if its total delta is zero. The underlying has delta 1 and all other Greeks 0. So shares can remove delta and nothing else. To remove gamma or vega you must trade other options.

## Derivation | The hedger's profit, and its noise

:::derive The profit of a delta hedge
-- Hold the option and short $\Delta$ shares, financed at $r$
Over a short time, with $\Pi=V-\Delta S$,
$$\dd\Pi=V_t\,\dd t+\tfrac12V_{SS}(\dd S)^2.$$
-- Use the pricing equation with the volatility that you paid
$V_t+\tfrac12\sigma_i^2S^2V_{SS}=r(V-SV_S)$ up to the financing term, which cancels against interest on $\Pi$.
-- Subtract
$$\dd(\text{P\&L})=\tfrac12\Gamma S^2\Big[\Big(\frac{\dd S}S\Big)^2-\sigma_i^2\,\dd t\Big].$$
-- Add up over the life
$$\text{P\&L}\approx\int_0^T\tfrac12e^{r(T-t)}\,\Gamma_tS_t^2\,(\sigma_{r,t}^2-\sigma_i^2)\,\dd t.$$
A long hedged option is a bet that **realised** variance exceeds the **implied** variance you paid, weighted by gamma. Direction has gone. The path has not: it matters *where* the stock was while it moved.
:::

:::derive The error of hedging only $n$ times
-- Look at one interval
The P&L in step $i$ is $\tfrac12\Gamma_iS_i^2\sigma^2\Delta t\,(Z_i^2-1)$. Its mean is zero if realised equals implied volatility. Its variance uses $\Var(Z^2)=2$.
-- Add independent steps
$$\operatorname{sd}\approx\Big(\sum_i\tfrac12(\Gamma_iS_i^2\sigma^2\Delta t)^2\Big)^{1/2}\propto\frac1{\sqrt n}.$$
-- Put it in useful units
For an at-the-money option this is close to $\sqrt{\tfrac\pi4}\;\text{vega}\;\dfrac{\sigma}{\sqrt n}$. Hedging a three-month option daily ($n=63$) leaves about $0.89\sigma/\sqrt{63}\approx11\%$ of volatility as noise: with $\sigma=20\%$, as if you had misjudged volatility by 2.2 points.
-- Set it against costs
Costs grow like $\sqrt n$ if each trade costs a fixed proportion. The best frequency balances the two and is finite.
:::

## Worked example | Neutral on two counts

$S=K=100$, $T=0.25$, $r=3\%$, $\sigma=20\%$, $q=0$. The call is worth 4.358, with delta 0.550, gamma 0.0396, vega 19.79 and theta −9.44 per year.

You are short 1,000 calls: delta −550, gamma −39.6, vega −19,792.

**Delta only.** Buy 550 shares. A 3% jump then costs about $\tfrac12(39.6)(3^2)=178$, whichever way it goes.

**Gamma too.** A six-month call with strike 105 has gamma 0.0278 and delta 0.433. Buy $39.6/0.0278=1{,}424$ of them. Total delta is now $-550+1{,}424(0.433)=+67$. Sell 67 shares. Order matters: first remove gamma with options, then remove the remaining delta with shares. Vega is now positive, because the longer option has more of it. You have exchanged one risk for another.

**The daily bargain.** Gamma income $\tfrac12\Gamma(\Delta S)^2$ equals theta for a daily move of $\sigma/\sqrt{252}=1.26\%$.

## Experiment | Hedge an option for its whole life

:::fig hedge-sim

Set realised volatility equal to implied. The average is zero and the spread is not. Now raise the number of adjustments, and then the trading cost.

## Python | A desk in forty lines

```python Greeks against finite differences, with dividends
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
from scipy.stats import norm
S, K, T, r, sig, q = 100., 105., .5, .03, .22, .02
P = lambda S=S, sig=sig, T=T, r=r: fl.bs_price(S, K, T, r, sig, "call", q)
g = fl.bs_greeks(S, K, T, r, sig, "call", q); h, k = 1e-3*S, 1e-4
d1, d2 = fl.d1_d2(S, K, T, r, sig, q)
vanna, volga = -np.exp(-q*T)*norm.pdf(d1)*d2/sig, g["vega"]*d1*d2/sig
num = {"delta": (P(S+h)-P(S-h))/(2*h), "gamma": (P(S+h)-2*P()+P(S-h))/h**2, "vega": (P(sig=sig+k)-P(sig=sig-k))/(2*k),
       "theta": -(P(T=T+k)-P(T=T-k))/(2*k), "rho": (P(r=r+k)-P(r=r-k))/(2*k),
       "vanna": (P(S+h, sig+k)-P(S-h, sig+k)-P(S+h, sig-k)+P(S-h, sig-k))/(4*h*k), "volga": (P(sig=sig+k)-2*P()+P(sig=sig-k))/k**2}
for name, v in num.items(): print(f"{name:6s} formula {({**g, 'vanna': vanna, 'volga': volga})[name]:10.5f}   difference {v:10.5f}")
```

```python Delta-hedging a sold call, 20,000 times
def hedge(sig_real, n, sig_imp=.2, cost=0.0, paths=20_000, seed=0, S0=100., K=100., T=.25, r=.03):
    """Final profit of selling one call at implied volatility and hedging n times."""
    rng = np.random.default_rng(seed); dt = T/n; S = np.full(paths, S0)
    delta = fl.bs_greeks(S, K, T, r, sig_imp)["delta"]
    cash = fl.bs_price(S0, K, T, r, sig_imp) - delta*S - cost*delta*S
    for i in range(1, n+1):
        S = S*np.exp((r - sig_real**2/2)*dt + sig_real*np.sqrt(dt)*rng.standard_normal(paths)); cash *= np.exp(r*dt)
        new = fl.bs_greeks(S, K, T-i*dt, r, sig_imp)["delta"] if i < n else 0.0
        cash -= (new - delta)*S + cost*abs(new - delta)*S; delta = new
    return cash - np.maximum(S - K, 0)
print("  n   realised=implied         realised 25%         with 5bp costs")
for n in (4, 16, 63, 252):
    a, b, c = hedge(.2, n), hedge(.25, n), hedge(.2, n, cost=5e-4)
    print(f"{n:4d}  mean {a.mean():6.3f} sd {a.std():.3f}   mean {b.mean():6.3f} sd {b.std():.3f}   mean {c.mean():6.3f} sd {c.std():.3f}")
print("rule of thumb for sd at n=63:", round(np.sqrt(np.pi/4)*19.79*.2/63**.5, 3), "  vega times 5 points:", round(19.79*.05, 3))
```

## Validation | Does the attribution add up?

```python Explain a hedged position day by day
rng = np.random.default_rng(5); S, K, r, imp, n, T = 100., 100., .03, .2, 63, .25; dt = T/n
total = gam = 0.
for i in range(n-1):
    tau = T - i*dt; G = fl.bs_greeks(S, K, tau, r, imp); V = fl.bs_price(S, K, tau, r, imp)
    Sn = S*np.exp((r - .3**2/2)*dt + .3*np.sqrt(dt)*rng.standard_normal())
    pnl = fl.bs_price(Sn, K, tau-dt, r, imp) - V - G["delta"]*(Sn - S) - r*dt*(V - G["delta"]*S)
    total += pnl; gam += .5*G["gamma"]*S**2*(((Sn-S)/S)**2 - imp**2*dt); S = Sn
print(f"long gamma, realised 30% against implied 20%: total {total:.3f}, explained by the gamma formula {gam:.3f}")
```

If total and explanation drift apart on a real desk, something is missing: a dividend, a volatility change, a jump, or a mistake in the position file.

## Interpretation | What a market maker sells

- **A hedged option is a volatility position.** Buying one is renting convexity: theta is the rent.
- **Short gamma feels good.** Many small gains, and a large loss when the market moves. The premium must pay for that shape.
- **Vega is not a risk of the model.** In Black-Scholes volatility is constant, so vega should not exist. Desks hedge it anyway, which admits that the model is a language and not a law.

## Limits | Hedging in the real world

- **Jumps** cannot be hedged with shares: gamma describes small moves.
- **Which volatility gives the delta?** If implied volatility falls when the stock rises, the Black-Scholes delta of an index option is too large. Desks adjust by vanna times the slope of the smile.
- **Pin risk.** Close to expiry and strike, delta jumps between 0 and 1 and no hedge is right.

## Assessment

:::quiz greeks-hedging

=== questions
?mc gh1 1 hedged options
You buy a call and delta-hedge it. You make money if
* the stock moves more than the implied volatility you paid
- the stock rises
- the stock ends above the strike
- implied volatility was above realised volatility
> The direction is hedged. What remains is $\tfrac12\Gamma S^2(\sigma_r^2-\sigma_i^2)\Delta t$.
?mc gh2 1 neutrality
A book has gamma −500 and delta 0. You want gamma 0 and delta 0. You should
* buy options to remove gamma, then trade shares to remove the delta that they added
- buy shares, because gamma is the change of delta
- sell options, then buy shares
- wait, because gamma falls with time
> Shares have no gamma. Any option you add has delta, so shares come last.
?mc gh3 1 discrete hedging
You hedge four times as often. The standard deviation of the hedging error
* falls to about one half
- falls to about one quarter
- does not change, only its mean falls
- falls to zero
> The error scales like $1/\sqrt n$.
?num gh4 gamma and theta | 0.5*0.05*2**2-0.06 | 0.002
A delta-hedged long option has gamma 0.05 and loses 0.06 a day through time. The stock moves by 2. What is the approximate profit for the day?
> $\tfrac12(0.05)(4)-0.06=+0.04$.
?num gh5 dividends | exp(-0.03*2)*0.6 | 0.002
For a two-year call on an index with dividend yield 3%, $\Phi(d_1)=0.60$. What is the delta?
> $e^{-0.06}\times0.60=0.565$. Holding fewer shares is enough, because reinvested dividends add to them.
?expr gh6 break-even move | s | s/252^0.5
What daily return (absolute value, 252 days a year) makes a delta-hedged option break even, if implied volatility is $s$?
> Gamma income equals theta when $(\Delta S/S)^2=\sigma^2/252$.
?code gh7 3 hedging a book | Neutralise delta, gamma and vega together
Write `neutralise(book, a, b)`. Each argument is a dict with keys `delta`, `gamma`, `vega`: the totals of your book, and the Greeks of one unit of two options that you can trade. Return `(n_a, n_b, shares)` that make all three totals zero.
```starter
import numpy as np

def neutralise(book, a, b):
    # your code here
    ...
```
```tests
import numpy as np, filtration as fl
G = lambda K, T: fl.bs_greeks(100, K, T, .03, .2)
def test_zero():
    "All three Greeks vanish"
    bk = {k: -1000*v for k, v in G(100, .25).items()}; a, b = G(105, .5), G(95, .1); x, y, s = neutralise(bk, a, b)
    assert abs(bk["gamma"]+x*a["gamma"]+y*b["gamma"]) < 1e-8, "gamma"; assert abs(bk["vega"]+x*a["vega"]+y*b["vega"]) < 1e-6, "vega"; assert abs(bk["delta"]+x*a["delta"]+y*b["delta"]+s) < 1e-8, "delta"
def test_already_neutral():
    "A flat book needs no trades"
    assert np.allclose(neutralise(dict(delta=0, gamma=0, vega=0), G(105, .5), G(95, .1)), 0)
def test_works():
    "The hedged book barely moves when stock and volatility jump"
    a, b = (105, .5), (95, .1); bk = {k: -1000*v for k, v in G(100, .25).items()}; x, y, s = neutralise(bk, G(*a), G(*b)); V = lambda S, v: -1000*fl.bs_price(S,100,.25,.03,v)+x*fl.bs_price(S,*a,.03,v)+y*fl.bs_price(S,*b,.03,v)+s*S
    assert abs(V(101, .205)-V(100, .2)) < 5, f"moved by {V(101,.205)-V(100,.2):.2f}"
```
```sol
import numpy as np

def neutralise(book, a, b):
    A = np.array([[a["gamma"], b["gamma"]], [a["vega"], b["vega"]]], float)
    x, y = np.linalg.solve(A, [-book["gamma"], -book["vega"]])
    shares = -(book["delta"] + x * a["delta"] + y * b["delta"])     # shares have neither gamma nor vega
    return float(x), float(y), float(shares)
```
! Solve two equations for the options first. The shares absorb what is left of delta.
?open gh8 profit attribution
A trader who sold options and hedged them reports a profit of 2 million for the quarter and calls it "good hedging". Write the analysis you would do to decide what earned the money.
* Splits the result into gamma/theta, vega, financing and unexplained parts
* Compares realised with implied volatility over the quarter
* Points out that short volatility earns a premium on average and carries tail risk
* Checks hedging noise: is 2 million large relative to its standard deviation?
* Suggests a stress loss or risk-adjusted figure to judge the result
> Compute daily $\tfrac12\Gamma S^2(\text{realised}-\text{implied variance})$, vega times changes in implied volatility, interest, and the remainder. If most of the profit is the first term, the source was that the market moved less than implied, which is the normal state of affairs and pays for rare large losses. Good hedging would reduce the *variance* around that number and not raise it. Estimate the expected noise from the $1/\sqrt n$ formula and see whether 2 million stands out. Then ask what the same book would have lost in a one-day fall of 7% with volatility up 20 points, and relate the profit to that loss.
?card
Which Greeks can shares remove?
> Only delta. Shares have zero gamma, vega and theta.
?card
Profit of a delta-hedged long option over a short time.
> $\tfrac12\Gamma S^2[(\Delta S/S)^2-\sigma_i^2\Delta t]$.
?card
How does hedging error scale with the number of adjustments?
> Its standard deviation falls like $1/\sqrt n$, while proportional costs grow like $\sqrt n$.
?recall Derive the hedger's profit
From memory: derive the P&L of a delta-hedged option in terms of realised and implied volatility and interpret every factor.
* Expands the option value to second order and removes the $\Delta S$ term
* Replaces theta using the Black-Scholes equation at implied volatility
* Obtains $\tfrac12\Gamma S^2(\sigma_r^2-\sigma_i^2)\dd t$
* Explains the roles of gamma, of the path and of the sign
> $\dd V-\Delta\,\dd S=V_t\dd t+\tfrac12V_{SS}(\dd S)^2$. The pricing equation gives $V_t=-\tfrac12\sigma_i^2S^2V_{SS}$ plus financing, so the profit is $\tfrac12\Gamma S^2(\sigma_r^2-\sigma_i^2)\dd t$. It is positive for a long option when the stock moves more than priced. Gamma is a weight that depends on time and on the distance to the strike, so equal realised volatility along different paths gives different profits.
