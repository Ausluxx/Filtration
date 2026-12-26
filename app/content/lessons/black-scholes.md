## Problem | Pricing an option when the hedge must change continuously

By the late 1960s options traded over the counter with no agreed way to value them. Earlier formulas needed the stock's expected return or an investor's attitude to risk, two numbers nobody could agree on. In 1973 Fischer Black and Myron Scholes, and separately Robert Merton, showed that both cancel. In the same year the Chicago Board Options Exchange opened, and within a few years traders carried the formula on programmable calculators.

You already have the pieces: GBM for the stock, Itô's lemma for the option, replication for the price. This lesson assembles them in two independent ways. Arriving at the same answer from both directions is your first validation.

## Mathematics | The set-up and its assumptions

The option value is a function $V(t,S)$ of time and the current price. The model assumes:

1. $\dd S=\mu S\,\dd t+\sigma S\,\dd W$ with constant $\sigma$.
2. Cash earns a constant rate $r$, for borrowing and lending alike.
3. The stock pays no dividends (we relax this below).
4. Trading is continuous, without costs, taxes or limits on short selling.
5. There is no arbitrage.

A portfolio is **self-financing** if its value changes only through price moves and interest, never through money being added. Replication requires this: the initial cost has to be the *whole* cost.

## Derivation | Route one: hedge away the risk

:::derive The Black-Scholes equation
-- Apply Itô's lemma to the option
$$\dd V=\Big(V_t+\mu SV_S+\tfrac12\sigma^2S^2V_{SS}\Big)\dd t+\sigma SV_S\,\dd W.$$
-- Form a hedged portfolio
Hold one option and short $\Delta$ shares: $\Pi=V-\Delta S$. Over the next instant, with $\Delta$ held fixed,
$$\dd\Pi=\Big(V_t+\mu S(V_S-\Delta)+\tfrac12\sigma^2S^2V_{SS}\Big)\dd t+\sigma S(V_S-\Delta)\,\dd W.$$
-- Remove the randomness
Choose $\Delta=V_S$. The $\dd W$ term vanishes, and the $\mu$ term vanishes **with it**, because both enter through $\dd S$. What remains is certain:
$$\dd\Pi=\Big(V_t+\tfrac12\sigma^2S^2V_{SS}\Big)\dd t.$$
-- Invoke no-arbitrage
A riskless portfolio must earn the riskless rate, $\dd\Pi=r\Pi\,\dd t=r(V-SV_S)\,\dd t$. Equate the two:
$$\boxed{\ V_t+\tfrac12\sigma^2S^2V_{SS}+rSV_S-rV=0\ }$$
-- Attach the contract
The equation holds for *every* derivative on $S$. The contract enters through the terminal condition: $V(T,S)=\max(S-K,0)$ for a call, $\max(K-S,0)$ for a put.
:::

Read the equation as a statement about a hedged trader's day. $V_t$ is time decay, $\tfrac12\sigma^2S^2V_{SS}$ is the expected gain from movement, and together they equal the financing cost of the position.

## Route two | Take a risk-neutral expectation

:::derive The Black-Scholes formula
-- Write the price as an expectation
From [[lesson-no-arbitrage|the lesson on no-arbitrage]], $C=e^{-rT}\,\E^{\Q}[(S_T-K)^+]$, with $\mu$ replaced by $r$:
$$S_T=S_0\exp\big[(r-\tfrac12\sigma^2)T+\sigma\sqrt T\,Z\big],\quad Z\sim\N(0,1)\ \text{under}\ \Q.$$
-- Match it to the lognormal result of [[lesson-random-variables|the lesson on random variables]]
There we proved $\E[(X-K)^+]=\E[X]\Phi(d_1)-K\Phi(d_2)$ for $\ln X\sim\N(m,s^2)$. Here
$$m=\ln S_0+(r-\tfrac12\sigma^2)T,\qquad s=\sigma\sqrt T,\qquad \E^{\Q}[S_T]=S_0e^{rT}.$$
-- Substitute for $d_1$ and $d_2$
$$\begin{aligned}d_2&=\frac{m-\ln K}{s}=\frac{\ln(S_0/K)+(r-\frac12\sigma^2)T}{\sigma\sqrt T}\\[6pt] d_1&=d_2+\sigma\sqrt T=\frac{\ln(S_0/K)+(r+\frac12\sigma^2)T}{\sigma\sqrt T}\end{aligned}$$
-- Discount
$$\boxed{\ C=S_0\,\Phi(d_1)-Ke^{-rT}\,\Phi(d_2)\ }$$
The factor $e^{rT}$ in the mean cancels the discounting on the first term.
-- Get the put from parity
$P=C-S_0+Ke^{-rT}$, and since $1-\Phi(x)=\Phi(-x)$,
$$P=Ke^{-rT}\,\Phi(-d_2)-S_0\,\Phi(-d_1).$$
:::

**Dividends (Merton, 1973).** If the stock pays a continuous yield $q$, holding it earns $q$, so its risk-neutral drift is $r-q$. Replace $S_0$ by $S_0e^{-qT}$ throughout. This is what "Black-Scholes-Merton" usually refers to.

:::derive Delta is $\Phi(d_1)$, and why the obvious shortcut works
-- Differentiate the formula
$$\frac{\partial C}{\partial S}=\Phi(d_1)+S\varphi(d_1)\frac{\partial d_1}{\partial S}-Ke^{-rT}\varphi(d_2)\frac{\partial d_2}{\partial S}.$$
Since $d_2=d_1-\sigma\sqrt T$, the two derivatives $\partial d_i/\partial S$ are equal.
-- Prove a useful identity
$$\frac{\varphi(d_2)}{\varphi(d_1)}=e^{(d_1^2-d_2^2)/2}=e^{\,d_1\sigma\sqrt T-\sigma^2T/2}=\frac{S}{K}e^{rT},\quad\text{so}\quad S\varphi(d_1)=Ke^{-rT}\varphi(d_2).$$
-- Cancel
The last two terms cancel exactly and $\Delta=\Phi(d_1)$. It is *not* legitimate to skip the middle step by treating $d_1$ as constant. The answer happens to be the same, for the reason just shown.
-- Differentiate again
$$\Gamma=\frac{\varphi(d_1)}{S\sigma\sqrt T},\qquad \text{Vega}=S\varphi(d_1)\sqrt T.$$
Both are positive for calls and puts alike.
:::

| Greek | Definition | Call | Put |
|---|---|---|---|
| Delta | $\partial V/\partial S$ | $\Phi(d_1)$ | $\Phi(d_1)-1$ |
| Gamma | $\partial^2V/\partial S^2$ | $\varphi(d_1)/(S\sigma\sqrt T)$ | same |
| Vega | $\partial V/\partial\sigma$ | $S\varphi(d_1)\sqrt T$ | same |
| Theta | $\partial V/\partial t$ | $-\dfrac{S\varphi(d_1)\sigma}{2\sqrt T}-rKe^{-rT}\Phi(d_2)$ | $-\dfrac{S\varphi(d_1)\sigma}{2\sqrt T}+rKe^{-rT}\Phi(-d_2)$ |
| Rho | $\partial V/\partial r$ | $KTe^{-rT}\Phi(d_2)$ | $-KTe^{-rT}\Phi(-d_2)$ |

## Worked example | A six-month call, by hand

$S=100$, $K=105$, $T=0.5$, $r=4\%$, $\sigma=22\%$.

1. $\sigma\sqrt T=0.22\times0.70711=0.15556$.
2. $\ln(100/105)=-0.04879$, and $(r+\tfrac12\sigma^2)T=(0.04+0.0242)(0.5)=0.0321$.
3. $d_1=(-0.04879+0.0321)/0.15556=-0.1073$, and $d_2=-0.1073-0.1556=-0.2629$.
4. $\Phi(d_1)=0.4573$ and $\Phi(d_2)=0.3963$.
5. $Ke^{-rT}=105\,e^{-0.02}=102.92$.
6. $C=100(0.4573)-102.92(0.3963)=\mathbf{4.94}$.
7. By parity, $P=4.94-100+102.92=\mathbf{7.86}$.

The Greeks: $\Delta=0.457$, $\Gamma=0.0255$, vega $=28.05$ (so one volatility point is worth 0.28), $\Theta=-7.80$ a year or −0.021 per calendar day.

$\Phi(d_2)=39.6\%$ is the *risk-neutral* probability of finishing in the money. With a real-world drift of 10% that probability would be higher, and the price would still be 4.94.

## Experiment | Trade the hedge

The formula rests on continuous hedging. What happens to someone who hedges once a week, or who sold the option at 22% volatility when the stock then moves at 30%?

:::fig hedge

With matching volatilities the distribution is centred near zero and narrows as you hedge more often, by a factor of about $1/\sqrt2$ for each doubling of frequency. With realised volatility above implied, the whole distribution moves left for the seller and no amount of hedging helps. A hedged option is a trade on **realised minus implied volatility**. Then open the [[lab-black-scholes|Black-Scholes laboratory]] to study each Greek.

## Python | The formula, vectorised

```python Price and Greeks
import numpy as np
from scipy.stats import norm

def black_scholes(S, K, T, r, sigma, kind="call", q=0.0):
    """European option price and Greeks. S, K, T and sigma may be arrays."""
    w = 1 if kind == "call" else -1
    vol = sigma*np.sqrt(T)
    d1 = (np.log(S/K) + (r - q + 0.5*sigma**2)*T) / vol
    d2 = d1 - vol
    fwd, pv = S*np.exp(-q*T), K*np.exp(-r*T)
    return {
        "price": w*(fwd*norm.cdf(w*d1) - pv*norm.cdf(w*d2)),
        "delta": w*np.exp(-q*T)*norm.cdf(w*d1),
        "gamma": np.exp(-q*T)*norm.pdf(d1)/(S*vol),
        "vega": fwd*norm.pdf(d1)*np.sqrt(T),
        "theta": -fwd*norm.pdf(d1)*sigma/(2*np.sqrt(T)) - w*r*pv*norm.cdf(w*d2) + w*q*fwd*norm.cdf(w*d1),
        "rho": w*T*pv*norm.cdf(w*d2),
    }

for kind in ("call", "put"):
    print(kind, {k: round(float(v), 4) for k, v in black_scholes(100, 105, .5, .04, .22, kind).items()})
```

The variable `w` is $+1$ or $-1$ and lets a single expression cover calls and puts. Fewer branches means fewer places for a sign error to hide.

## Validation | Four independent kinds of evidence

```python Published value, parity, bounds, the PDE, and finite differences
bs = lambda *a, **k: black_scholes(*a, **k)["price"]

# 1. A published benchmark: Hull's textbook example, 4.76 and 0.81
print("Hull example:", round(bs(42, 40, .5, .10, .20), 2), round(bs(42, 40, .5, .10, .20, "put"), 2))

# 2. Parity and no-arbitrage bounds over 5000 random contracts
rng = np.random.default_rng(0)
S, K = rng.uniform(50, 150, (2, 5000)); T = rng.uniform(.02, 3, 5000); r = rng.uniform(0, .1, 5000); v = rng.uniform(.05, .9, 5000)
c, p = bs(S, K, T, r, v), bs(S, K, T, r, v, "put"); D = K*np.exp(-r*T)
print("worst parity error:", np.abs(c - p - S + D).max())
print("bounds hold:", bool(np.all((c >= np.maximum(S - D, 0) - 1e-10) & (c <= S))))

# 3. The formula must satisfy the differential equation it came from
g = black_scholes(S, K, T, r, v)
pde = g["theta"] + .5*v**2*S**2*g["gamma"] + r*S*g["delta"] - r*g["price"]
print("worst PDE residual:", np.abs(pde).max())

# 4. Greeks against central differences
h = 1e-4
print("delta check:", abs((bs(100+h,105,.5,.04,.22) - bs(100-h,105,.5,.04,.22))/(2*h) - black_scholes(100,105,.5,.04,.22)["delta"]) < 1e-7)
```

Each test could catch a mistake that the others would miss. A sign error in theta passes tests 1 and 2 and fails test 3. A wrong day-count passes 2 and 3 and fails 1.

## Interpretation | Why a wrong model is used every day

Traders do not believe volatility is constant. They use Black-Scholes as a **translation**: a price of 4.94 is hard to compare with a price on another strike or date, but "22 volatility" is easy to compare. The formula is a change of units, like quoting a bond by its yield.

It also gives a language for risk. A book's delta, gamma and vega summarise thousands of contracts in a few numbers that can be hedged. And the PDE states the trade: **a long option pays theta to own gamma**. Whether that is a good deal depends on whether realised volatility exceeds the volatility you paid.

## Limits | Each assumption, and what breaks

| Assumption | Reality | Consequence |
|---|---|---|
| Constant $\sigma$ | Volatility clusters and rises in sell-offs | One $\sigma$ cannot fit all strikes: the smile |
| Continuous paths | Prices jump on news | Short-dated out-of-the-money options are underpriced |
| Continuous, free hedging | Discrete, with spreads | Replication error, and wider quotes |
| Known constant $r$ | Rates move, and funding differs by firm | Small for short options, large for long ones |
| European exercise | Most single-stock options are American | Use a tree or a PDE for puts and dividend payers |

The failure that matters most is the first. [[lesson-implied-volatility|The lesson on implied volatility]] measures it on real SPY options.

## Assessment

:::quiz black-scholes
