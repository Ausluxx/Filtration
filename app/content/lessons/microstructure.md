---
title: Market microstructure
mins: 95
sum: How a price is made. The spread, the order book, informed traders, impact, and how to buy a lot without paying too much.
pre: martingales, time-series
out: Explain the bid-ask spread as payment for costs and information; Estimate spreads and impact from trades; Derive an optimal execution schedule
read: hftbacktest ~ A simulator of order books with queue positions. | abides ~ Agent-based simulation of a market. | kyle ~ The model of an informed trader, in the original.
---
## Problem | The price you see is not the price you get

A share trades at 100.00. You want to buy 200,000. The best offer is 100.01 for 800 shares, the next 100.02 for 1,500. Buying everything now would sweep the book up to perhaps 100.60. Waiting has its own danger: the price may rise before you finish, and others may notice you.

Every earlier lesson assumed *a price at which you trade as much as you like*. This one opens the box. Who sets the bid and the offer? Why is there a gap? Why does buying push the price up, and does it come back? The answers decide whether any strategy in this course makes money.

## Mathematics | Orders, spreads, information

:::def Limit order book
**Limit orders** wait at a price and provide liquidity. **Market orders** trade at once and consume it. The highest bid and lowest ask define the **mid price** $m$ and the **spread** $S$. A market order pays about $S/2$ from the mid.
:::

The spread pays for three things: processing, inventory risk, and **adverse selection**: some of those who trade with you know more than you.

:::def Roll's model
The true value follows a random walk $m_t$, and trades occur at $p_t=m_t+\tfrac S2q_t$ with $q_t=\pm1$ at random. Then
$$\Cov(\Delta p_t,\Delta p_{t-1})=-\frac{S^2}4\quad\Rightarrow\quad S=2\sqrt{-\Cov(\Delta p_t,\Delta p_{t-1})}.$$
:::

You can measure the spread without ever seeing a quote. The bounce between bid and ask also explains why very short-term "reversal" strategies look wonderful on trade prices and earn nothing.

:::def Kyle's lambda
In Kyle's model (1985) the price moves by $\lambda$ times net order flow, with
$$\lambda=\frac12\frac{\sigma_v}{\sigma_u},$$
where $\sigma_v$ is the uncertainty about value and $\sigma_u$ the volume of uninformed trading. Markets are deep when noise traders hide the informed.
:::

## Derivation | Three classics

:::derive Glosten and Milgrom: a spread without any costs
-- Set up
The value is 0 or 1 with equal probability. A share $\pi$ of traders know it, the rest buy or sell at random. Dealers compete and earn zero.
-- What does a buy tell you?
$\P(\text{buy}\mid V=1)=\pi+\frac{1-\pi}2=\frac{1+\pi}2$, and $\P(\text{buy}\mid V=0)=\frac{1-\pi}2$.
-- Set the ask to the value given a buy
$$a=\E[V\mid\text{buy}]=\frac{\frac{1+\pi}2}{\frac{1+\pi}2+\frac{1-\pi}2}=\frac{1+\pi}2,\qquad b=\frac{1-\pi}2.$$
-- Read it
The spread is $\pi$. It exists with zero cost and perfect competition, purely because some know more. Prices are a martingale: each trade teaches the dealer something, and the quotes converge to the truth.
:::

:::derive Kyle: the equilibrium of an insider
-- Guess linear strategies
Insider trades $x=\beta(v-p_0)$, dealers set $p=p_0+\lambda(x+u)$ with noise $u\sim\N(0,\sigma_u^2)$, $v\sim\N(p_0,\sigma_v^2)$.
-- The insider maximises
$\E[x(v-p)]=x(v-p_0-\lambda x)$, so $x=\frac{v-p_0}{2\lambda}$ and $\beta=\frac1{2\lambda}$.
-- Dealers break even
$\lambda$ is the regression slope of $v$ on flow: $\lambda=\dfrac{\beta\sigma_v^2}{\beta^2\sigma_v^2+\sigma_u^2}$.
-- Solve
$\beta=\sigma_u/\sigma_v$ and $\lambda=\frac{\sigma_v}{2\sigma_u}$. After trading, the variance of $v$ is halved: in one round, exactly half of the private information is in the price.
:::

:::derive Optimal execution (Almgren and Chriss, 2000)
-- Set up costs
Sell $X$ shares over time $T$ at rate $v_t$. Temporary impact costs $\eta v_t^2$ per unit of time. The remaining position $x_t$ has risk $\sigma^2x_t^2$.
-- Minimise cost plus risk
$\displaystyle\int_0^T\big(\eta\dot x^2+\lambda\sigma^2x^2\big)\dd t$ with $x_0=X$, $x_T=0$.
-- Euler-Lagrange
$\ddot x=\kappa^2x$ with $\kappa=\sqrt{\lambda\sigma^2/\eta}$.
-- Solve
$$x_t=X\,\frac{\sinh\kappa(T-t)}{\sinh\kappa T}.$$
-- Read it
No risk aversion: $\kappa\to0$ and you trade at a constant rate (TWAP). More risk aversion or volatility: trade faster at the start. $1/\kappa$ is the natural time scale of the trade, whatever $T$ you were given.
:::

## Worked example | The cost of 200,000 shares

Price 100, daily volatility 1.5%, daily volume 4 million, spread 0.02.

- Half-spread: 0.01, or 1 basis point.
- Impact by the square-root rule with $Y=0.8$: $0.8\times1.5\%\times\sqrt{0.05}=0.27\%$, or 27 basis points.
- Total about 28 basis points on 20 million: 56,000.
- Split over four days, 1.25% of volume each: $0.8\times1.5\%\times\sqrt{0.0125}=13$ basis points if the impact of one day has faded by the next. In addition you carry price risk: roughly $1.5\%\times\sqrt{4/3}=1.7\%$ on the initial position, or 350,000 one standard deviation.

Saving 15 basis points of certain cost costs 170 basis points of risk. That is the trade-off that execution desks manage.

## Experiment | The execution frontier

:::fig execution

Move risk aversion from zero upwards. The schedule bends, the expected cost rises, and the risk falls.

## Python | Measure, simulate, make a market

```python Roll's estimator and the illusion of reversal
import numpy as np, pandas as pd, matplotlib.pyplot as plt
rng = np.random.default_rng(0); n = 200_000; S = .04
m = 100 + .01*rng.standard_normal(n).cumsum(); q = rng.choice([-1, 1], n); p = m + S/2*q; dp = np.diff(p)
print("spread estimated from prices alone:", round(2*np.sqrt(-np.cov(dp[1:], dp[:-1])[0, 1]), 4), " true", S)
sig = -np.sign(dp[:-1]); print("reversal 'profit' per trade at last prices:", (sig*dp[1:]).mean().round(4), "  after paying the spread:", (sig*np.diff(m)[1:]).mean().round(4) - S/2)
```

```python Kyle's lambda in a simulated market
sv, su = 2., 1.; v = sv*rng.standard_normal(100_000); u = su*rng.standard_normal(100_000); x = su/sv*v; y = x + u
lam = np.cov(v, y)[0, 1]/y.var(); print("lambda", lam.round(3), " theory", sv/su/2, "  insider profit", (x*(v - lam*y)).mean().round(3), " theory", sv*su/2, "  variance left", (v - lam*y).var().round(2), "of", sv**2)
g = np.linspace(.2, 3, 15); plt.plot(g, [((k*su/sv*v)*(v - sv/su/2*(k*su/sv*v + u))).mean() for k in g], "o-"); plt.axvline(1, color="k", ls="--", lw=1); plt.xlabel("aggressiveness relative to the equilibrium"); plt.title("Insider's profit: trading harder reveals too much");
```

```python Market making with inventory control (after Avellaneda and Stoikov, 2008)
def make(gamma, informed=0., paths=2000, T=1., N=200, sigma=2., A=140, k=1.5):
    dt = T/N; s = np.full(paths, 100.); inv = np.zeros(paths); cash = np.zeros(paths)
    half = (np.log1p(gamma/k)/gamma if gamma > 0 else 1/k)
    for i in range(N):
        tau = T - i*dt; res = s - inv*gamma*sigma**2*tau; d = half + gamma*sigma**2*tau/2; bid, ask = res - d, res + d
        jump = sigma*np.sqrt(dt)*rng.standard_normal(paths)
        lean = .8*informed*np.sign(jump)                                     # informed customers buy just before the price rises
        buy = rng.random(paths) < np.clip(A*np.exp(-k*(ask - s))*(1 + lean)*dt, 0, 1); sell = rng.random(paths) < np.clip(A*np.exp(-k*(s - bid))*(1 - lean)*dt, 0, 1)
        cash += ask*buy - bid*sell; inv += sell*1. - buy; s = s + jump
    w = cash + inv*s; return w.mean(), w.std(), np.abs(inv).mean()
print(pd.DataFrame({f"gamma {g}, informed {f}": make(g, f) for g in (0, .1, .5) for f in (0., 1.)}, index=["profit", "risk", "average |inventory|"]).T.round(1))
```

Two lessons. Leaning the quotes against the inventory ($\gamma>0$) halves the risk for a small loss of profit. And the same number of customers is worth less when some of them know where the price is going.

## Validation | Formulas against brute force

```python Glosten-Milgrom, the best schedule, and total cost
pi = .3; V = rng.integers(0, 2, 400_000); inf = rng.random(len(V)) < pi; b = np.where(inf, V == 1, rng.random(len(V)) < .5); print("ask", V[b].mean().round(3), "=", (1+pi)/2, "  bid", V[~b].mean().round(3), "=", (1-pi)/2)
from scipy.optimize import minimize
X, T, N, eta, sg = 1., 1., 40, .1, 1.
for lam in (.01, 1., 10.):
    dt = T/N; J = lambda z: (lambda x: eta*(np.diff(x)**2).sum()/dt + lam*sg**2*dt*(x[1:]**2 + x[:-1]**2).sum()/2)(np.r_[X, z, 0]); z = minimize(J, np.linspace(X, 0, N+1)[1:-1]).x
    k = np.sqrt(lam*sg**2/eta); t = np.linspace(0, T, N+1); print(f"lambda {lam:5}: largest gap between numerical and sinh schedule {np.abs(np.r_[X, z, 0] - X*np.sinh(k*(T-t))/np.sinh(k*T)).max():.4f},  half done after {t[np.argmax(np.r_[X, z, 0] <= .5)]:.2f} of the time")
```

## Interpretation | Rules for everyone else

- **Backtest on mid prices or quotes,** never on last trades, for anything faster than a day.
- **Liquidity is a service with a price.** Patient orders earn the spread and get filled exactly when they should not be.
- **Impact is information.** The market moves because it asks: what does this buyer know?

## Limits | The real book

- **Speed and queues.** At equal prices the first in the queue trades first. Simulations that ignore this are far too optimistic.
- **Impact decays** in ways that these models simplify: part is permanent, part fades over hours.
- **Fragmentation.** Many venues trade the same share, some of them without displaying quotes.

## Assessment

:::quiz microstructure

=== questions
?mc ms1 1 adverse selection
Dealers compete, have no costs and are risk-neutral. The bid-ask spread is then
* positive if some traders are better informed
- always zero
- equal to the volatility
- positive only if dealers hold inventory
> Glosten and Milgrom: the ask is the value given that someone wants to buy.
?mc ms2 1 bid-ask bounce
A strategy buys after every down-tick and sells after every up-tick, evaluated at last traded prices. Its large profit is mostly
* an artefact of the bounce between bid and ask
- compensation for inventory risk
- evidence of overreaction
- due to momentum
> A down-tick is often a trade at the bid. The next trade at the ask looks like a gain that you could not have made.
?mc ms3 1 execution
In the Almgren-Chriss model a rise in volatility leads the optimal seller to
* sell faster at the beginning
- sell at a constant rate
- wait until the end
- sell less in total
> $\kappa=\sqrt{\lambda\sigma^2/\eta}$ rises: the risk of holding costs more.
?num ms4 spread estimation | 2*sqrt(0.0009) | 0.001
The covariance of consecutive price changes is −0.0009. What spread does Roll's model imply?
> $2\sqrt{0.0009}=0.06$.
?num ms5 market impact | 0.8*0.02*sqrt(0.01)*10000 | 0.5
An order is 1% of daily volume and daily volatility is 2%. With $Y=0.8$ what is the estimated impact in basis points?
> $0.8\times200\times0.1=16$.
?expr ms6 Kyle's model | v,u | v/(2*u)
Give Kyle's $\lambda$ in terms of value uncertainty $v$ and noise trading $u$ (standard deviations).
> $\lambda=\sigma_v/(2\sigma_u)$.
?code ms7 3 order books | A market order meets the book
Write `market_buy(asks, qty)` where `asks` is a list of `(price, size)` in any order. Fill from the cheapest offer. Return `(filled, average_price, remaining_asks)` with the remaining offers sorted by price and empty levels removed. If the book is too thin, fill what is available. The average price is `None` if nothing was filled. Do not change the input.
```starter
def market_buy(asks, qty):
    # your code here
    ...
```
```tests
B = [(100.02, 1500), (100.01, 800), (100.05, 4000)]
def test_first_level():
    "Within the best level"
    f, a, r = market_buy(B, 500); assert f == 500 and abs(a-100.01) < 1e-9 and r == [(100.01, 300), (100.02, 1500), (100.05, 4000)], (f, a, r)
def test_sweep():
    "Across levels"
    f, a, r = market_buy(B, 2500); exp = (800*100.01 + 1500*100.02 + 200*100.05)/2500; assert f == 2500 and abs(a-exp) < 1e-9 and r == [(100.05, 3800)], (f, a, r)
def test_exact():
    "A level that is used up disappears"
    assert market_buy(B, 800)[2] == [(100.02, 1500), (100.05, 4000)]
def test_thin():
    "A book that is too thin, and an empty book"
    assert market_buy(B, 10**6)[0] == 6300; assert market_buy([], 10) == (0, None, [])
def test_input():
    "The input is unchanged"
    c = list(B); market_buy(c, 900); assert c == B
```
```sol
def market_buy(asks, qty):
    left, cost, rest = qty, 0.0, []
    for price, size in sorted(asks):
        take = min(left, size)
        cost += take * price
        left -= take
        if size > take:
            rest.append((price, size - take))
    filled = qty - left
    return filled, (cost / filled if filled else None), rest
```
! Walk through the sorted levels and take the minimum of what is needed and what is offered.
?open ms8 execution advice
A pension fund wants to sell 5% of a company's shares, equal to eight days of average volume. Advise on schedule, order types and how to judge the result.
* Relates the size to volume and estimates impact
* Weighs impact against price risk and information leakage
* Suggests a participation rate, block trades or auctions
* Names a benchmark such as arrival price and explains its choice
* Mentions disclosure rules or legal constraints
> At 10% of volume the sale takes about 80 trading days, at 25% about 32. By the square-root rule, eight days of volume at 1.5% daily volatility means an impact around $0.8\times1.5\%\times\sqrt8=3.4\%$ if traded at once. First ask banks for a block: a discount of 3 to 4% for immediate certainty may be fair. Otherwise trade 10 to 15% of volume, more in closing auctions where liquidity concentrates, with limit orders and varying sizes so that the pattern is not visible. Judge against the arrival price adjusted for the market, not against VWAP, which our own trades influence. A holding of this size is probably subject to disclosure thresholds, so legal review comes before the first order.
?card
Which three components make up the bid-ask spread?
> Processing costs, inventory risk and adverse selection.
?card
Roll's spread estimator.
> $S=2\sqrt{-\Cov(\Delta p_t,\Delta p_{t-1})}$.
?card
Almgren-Chriss schedule and its time scale.
> $x_t=X\sinh\kappa(T-t)/\sinh\kappa T$, $\kappa=\sqrt{\lambda\sigma^2/\eta}$, time scale $1/\kappa$.
?recall A spread from information alone
From memory: derive the bid and ask in the Glosten-Milgrom model with a value of 0 or 1 and explain what each trade does to the quotes.
* Probabilities of a buy given each value
* Bayes' rule for the ask and the bid
* Spread equal to the share of informed traders
* Quotes are conditional expectations, hence a martingale that converges to the truth
> With informed share $\pi$, $\P(\text{buy}\mid1)=\frac{1+\pi}2$ and $\P(\text{buy}\mid0)=\frac{1-\pi}2$. With equal priors, $a=\frac{1+\pi}2$ and $b=\frac{1-\pi}2$, so $a-b=\pi$. After each buy the dealer raises the probability of a high value and both quotes move up. Because quotes are conditional expectations, changes are unpredictable, and they converge to the true value.
