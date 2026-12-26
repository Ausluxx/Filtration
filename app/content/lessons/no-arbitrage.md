## Problem | Two people disagree about the future. Can they agree on a price?

You think a stock at 100 will rise with probability 70%. Your counterparty thinks 40%. You are negotiating a call option on it. It seems obvious that you should be willing to pay more.

You should not, and neither should they. If the option's payoff can be **manufactured** by trading the stock and borrowing cash, then its price is the cost of manufacture, whatever anyone believes. Quote anything else and someone will buy the cheap version, sell the expensive one, and keep the difference with no risk.

This is the central idea of derivatives pricing. It replaces "what is the expected payoff?" with "what does it cost to replicate?". This lesson develops it in a world with two outcomes, where all of it can be checked by hand, and then connects it to the continuous world.

## Mathematics | Arbitrage, portfolios and discounting

An **arbitrage** is a portfolio that costs nothing or less today, never loses, and has a positive chance of gaining. The working assumption of the field is that such portfolios do not persist. It is a much weaker claim than "markets are efficient": it requires only that somebody is willing to pick up free money.

A **bank account** grows at the risk-free rate: 1 becomes $e^{rT}$. A **replicating portfolio** for a payoff is a holding of $\Delta$ shares and $B$ in cash that produces the same value in every state. The **law of one price** follows: identical payoffs must have identical prices.

One application needs no model at all.

:::derive Put-call parity
-- Build two portfolios
Portfolio A: one European call plus cash $Ke^{-rT}$. Portfolio B: one European put plus one share (paying no dividends). Both options have strike $K$ and expiry $T$.
-- Compare them at expiry
If $S_T>K$: A is worth $(S_T-K)+K=S_T$, and B is worth $0+S_T=S_T$.
If $S_T\le K$: A is worth $0+K=K$, and B is worth $(K-S_T)+S_T=K$.
-- Conclude
They agree in every state, so they cost the same today:
$$\boxed{\ C-P=S_0-Ke^{-rT}\ }$$
With a continuous dividend yield $q$, replace $S_0$ by $S_0e^{-qT}$. No distribution was mentioned. If a model breaks parity, the model is broken.
:::

## Derivation | One step is enough to see everything

Let the stock be worth $S$ now and $uS$ or $dS$ after time $T$, with growth factor $R=e^{rT}$ for cash. A claim pays $V_u$ or $V_d$.

:::derive The replication price
-- Match both outcomes
Find $\Delta$ and $B$ with
$$\Delta uS+RB=V_u,\qquad \Delta dS+RB=V_d.$$
Two equations, two unknowns. That is why two outcomes and two assets fit together perfectly.
-- Solve
Subtract the equations:
$$\Delta=\frac{V_u-V_d}{(u-d)S},\qquad B=\frac{uV_d-dV_u}{(u-d)R}.$$
$\Delta$ is the sensitivity of the claim to the stock, a finite-difference slope.
-- Price the claim
Its value today must be the cost of the portfolio, $V_0=\Delta S+B$. Substitute and collect the terms in $V_u$ and $V_d$:
$$V_0=\frac1R\Big[\underbrace{\frac{R-d}{u-d}}_{q}V_u+\underbrace{\frac{u-R}{u-d}}_{1-q}V_d\Big].$$
-- Recognise an expectation
If $d<R<u$, then $q$ lies strictly between 0 and 1 and behaves like a probability:
$$\boxed{\ V_0=e^{-rT}\,\E^{\Q}[V_T],\qquad q=\frac{R-d}{u-d}\ }$$
The real probability $p$ appeared nowhere. We never assumed that investors are risk-neutral. The algebra of replication can simply be *written* as a discounted expectation under different weights.
-- Interpret the new weights
Under $q$, the stock's expected growth is $qu+(1-q)d=R$, the same as cash. So $\Q$ is the measure under which every discounted price is a martingale.
:::

:::thm What the condition $d<R<u$ is protecting
If $R\ge u$, cash always beats the stock: short the stock and lend the proceeds. If $R\le d$, borrow and buy. No-arbitrage holds **exactly when** a probability $q\in(0,1)$ exists that makes discounted prices martingales. In greater generality this is the first fundamental theorem of asset pricing. The second says that if every payoff can be replicated, that probability is unique.
:::

:::derive Many steps, and the drift that emerges in the limit
-- Chain the one-step argument
Split $T$ into $n$ periods of length $\delta=T/n$. At each node apply $V=e^{-r\delta}[qV_u+(1-q)V_d]$, working backwards from expiry. The portfolio is rebalanced at each node with no money added or removed.
-- Choose the step sizes to match volatility
Cox, Ross and Rubinstein set $u=e^{\sigma\sqrt\delta}$ and $d=1/u$, the $\sqrt\delta$ scaling from [[lesson-brownian-motion|the lesson on Brownian motion]]. Then
$$q=\frac{e^{r\delta}-d}{u-d}\approx\frac12+\frac{r-\frac12\sigma^2}{2\sigma}\sqrt\delta.$$
-- Compute the log-price moments under $q$
Each step moves $\ln S$ by $\pm\sigma\sqrt\delta$, so
$$\text{mean per step}\approx(2q-1)\sigma\sqrt\delta=(r-\tfrac12\sigma^2)\delta,\qquad\text{variance per step}\approx\sigma^2\delta.$$
-- Take the limit
By the central limit theorem, $\ln S_T\to\N\big(\ln S_0+(r-\tfrac12\sigma^2)T,\ \sigma^2T\big)$ under $\Q$. That is geometric Brownian motion with $\mu$ **replaced by $r$**. The volatility is untouched.
:::

In continuous time the change from $\P$ to $\Q$ is described by **Girsanov's theorem**: if $W$ is a Brownian motion under $\P$, then $\widetilde W_t=W_t+\lambda t$ is one under a new measure $\Q$, where $\lambda=(\mu-r)/\sigma$ is the market price of risk. Substitute into $\dd S=\mu S\,\dd t+\sigma S\,\dd W$ and the drift becomes $r$. You have already met the mechanism: multiplying a normal density by $e^{sz}$ shifts its centre, which was the completed square in [[lesson-random-variables|the lesson on random variables]].

## Worked example | Manufacturing a call

$S=100$, $u=1.2$, $d=0.9$, $K=105$, one year, $r=5\%$ so $R=1.05127$.

The call pays 15 or 0. Then
$$\Delta=\frac{15}{30}=0.5,\qquad B=\frac{0-0.5(90)}{1.05127}=-42.81,\qquad C=50-42.81=7.19.$$

Buy half a share, borrow 42.81. Up: $60-45=15$. Down: $45-45=0$. Exactly the call.

With risk-neutral weights, $q=(1.05127-0.9)/0.3=0.5042$ and $C=0.5042(15)/1.05127=7.19$.

Now suppose you believe $p=0.7$ and quote the discounted real-world expectation, using the stock's own expected growth of 1.11 as the discount rate: $10.5/1.11=9.46$. A trader sells you the call at 9.46, spends 7.19 on the replicating portfolio and keeps 2.27, whatever happens. The error is subtle: the option is riskier than the stock, so the stock's discount rate is the wrong one for it. Risk-neutral pricing avoids having to know the right one.

## Experiment | Replicate it, then break it

:::fig replicate

Move the real-world probability $p$ and watch the price refuse to respond. Then drag the interest rate until cash beats the up-move. $q$ leaves $(0,1)$, and the panel shows the arbitrage that has opened. The [[lab-binomial|binomial laboratory]] extends this to many steps and early exercise.

## Python | A binomial pricer

```python Cox-Ross-Rubinstein, European and American
import numpy as np

def crr(S, K, T, r, sigma, n, kind="call", american=False):
    dt = T / n
    u, d = np.exp(sigma*np.sqrt(dt)), np.exp(-sigma*np.sqrt(dt))
    q = (np.exp(r*dt) - d) / (u - d)
    assert 0 < q < 1, "arbitrage in the tree: use smaller steps"
    disc = np.exp(-r*dt)
    sign = 1 if kind == "call" else -1
    prices = S * u**np.arange(n, -n-1, -2.0)            # terminal prices, highest first
    value = np.maximum(sign*(prices - K), 0.0)
    for i in range(n - 1, -1, -1):
        value = disc * (q*value[:-1] + (1-q)*value[1:])   # one-step replication at every node
        if american:
            prices = S * u**np.arange(i, -i-1, -2.0)
            value = np.maximum(value, sign*(prices - K))  # exercise when that is worth more
    return value[0]

print("European call", round(crr(100, 105, 1, .05, .2, 500), 4))
print("European put ", round(crr(100, 105, 1, .05, .2, 500, "put"), 4))
print("American put ", round(crr(100, 105, 1, .05, .2, 500, "put", True), 4))
```

The loop runs over time only. Each backward step is a single vectorised operation on every node at that date, so 500 steps take a few milliseconds.

## Validation | Parity, martingales and known results

```python Properties that need no benchmark
S, K, T, r, s = 100, 105, 1, .05, .2
c, p = crr(S, K, T, r, s, 400), crr(S, K, T, r, s, 400, "put")
print("parity error        ", c - p - (S - K*np.exp(-r*T)))
print("K=0 call is the stock", crr(S, 1e-12, T, r, s, 400))
print("American call premium", crr(S, K, T, r, s, 400, "call", True) - c, "(theory: zero without dividends)")
print("American put premium ", round(crr(S, K, T, r, s, 400, "put", True) - p, 4), "(theory: positive)")

import filtration as fl
exact = fl.bs_price(S, K, T, r, s)
for n in (10, 40, 160, 640):
    print(f"n={n:4d}  error {crr(S, K, T, r, s, n) - exact:+.5f}")
```

Parity holds to rounding error at *any* number of steps, because it is an algebraic consequence of the martingale condition. Convergence to the continuous-time price is a separate matter, and it is slow and uneven. [[lesson-validation|The lesson on validation]] explains the pattern.

## Interpretation | What risk-neutral does and does not mean

- **It is a pricing device, not a forecast.** $q=0.504$ does not say that an up-move is about even. It is the weight that makes replication arithmetic work.
- **Risk preferences have not vanished.** They are already inside the stock price of 100. A more frightened market would have a lower $S$, and the option price would move with it.
- **Delta is a recipe.** The price is credible because someone can follow the recipe. Where replication is expensive or impossible, the price is only as good as the hedge.

## Limits | When replication fails

- **Three outcomes, two assets.** With a middle state there are three equations and two unknowns. Replication fails, $q$ is not unique, and no-arbitrage gives a *range* of prices. Such markets are called **incomplete**, and real ones are, because of jumps and random volatility.
- **Frictions.** Bid-ask spreads and short-sale fees leave a band inside which mispricing cannot be harvested.
- **Funding.** The single rate $r$ at which everyone borrows and lends disappeared for practical purposes in 2008. Desks now discount at the rate earned on the collateral.
- **Limits to arbitrage.** A sure profit at expiry can produce ruinous margin calls along the way.

## Assessment

:::quiz no-arbitrage
