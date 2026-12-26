---
title: Forwards, futures and replication
mins: 85
sum: The price of buying later, found without any forecast. Cost of carry, currency forwards, hedge ratios, and where futures differ from forwards.
pre: yield-curve, inference
out: Derive forward prices by cash-and-carry for stocks, currencies and storable goods; Value an existing forward; Compute and test a minimum-variance hedge ratio
read: hull ~ The chapters on forward and futures prices and on hedging. | haugh-fe ~ The notes on forwards and swaps.
---
## Problem | The price of later

A stock trades at 2,400. You agree today to buy it in six months. What price is fair? The natural reaction is to ask what the stock will be worth in six months. That is the wrong question, and learning why is the most important step in derivatives.

You can *make* the forward yourself: borrow money, buy the stock now, hold it, repay in six months. The cost of doing so is known today. Whatever the stock does, a forward price that differs from this cost can be exploited. No forecast is needed, and two people who disagree completely about the stock must agree on the forward.

## Mathematics | Contracts and carry

:::def Forward contract
An agreement at time 0 to buy an asset at $T$ for a price $K$. The payoff to the buyer is $S_T-K$. The **forward price** $F_0$ is the $K$ that makes the contract worth zero today.
:::

| Asset | What holding it brings | Forward price |
|---|---|---|
| Stock without dividends | nothing | $S_0e^{rT}$ |
| Stock or index with yield $q$ | dividends | $S_0e^{(r-q)T}$ |
| Stock with dividends of present value $I$ | cash | $(S_0-I)e^{rT}$ |
| Foreign currency | foreign interest $r_f$ | $S_0e^{(r-r_f)T}$ |
| Storable commodity | storage cost $u$, convenience $\delta$ | $S_0e^{(r+u-\delta)T}$ |

The exponent is the **cost of carry**: what it costs to hold the asset, minus what the asset pays.

A **futures** contract is a standardised forward on an exchange. Gains and losses are settled daily, and both sides post **margin**. This removes most credit risk and changes the timing of cash. If interest rates are not random, futures and forward prices are equal.

:::def Basis
The basis is spot minus futures. At expiry it converges to zero. Before that it moves, and a hedger with futures exchanges price risk for the smaller **basis risk**.
:::

## Derivation | Forward price, value, and the best hedge

:::derive Cash-and-carry
-- Suppose the quoted forward is too high: $F>S_0e^{(r-q)T}$
Today: borrow $S_0e^{-qT}$ and buy $e^{-qT}$ shares, reinvesting dividends. Sell one forward. Net cost: zero.
-- At maturity
You hold exactly one share. Deliver it for $F$. Repay $S_0e^{(r-q)T}$. Profit: $F-S_0e^{(r-q)T}>0$, whatever $S_T$ is.
-- Suppose it is too low
Do the reverse: short the shares, invest the proceeds, buy forward.
-- Conclude
$F_0=S_0e^{(r-q)T}$. The expected return of the stock never appeared. An investor who expects a higher price should buy the stock *or* the forward. Both cost the same in present value.
:::

:::derive The value of an old forward
-- You bought at $K$ some time ago
Today the forward price for the same date is $F_t$. Sell a new forward at $F_t$.
-- Look at what is left
At $T$ you receive $F_t-K$ for certain. Discount it:
$$V_t=(F_t-K)\,e^{-r(T-t)}=S_te^{-q(T-t)}-Ke^{-r(T-t)}.$$
This is the right-hand side of put-call parity. A call minus a put with the same strike *is* a forward.
:::

:::derive The minimum-variance hedge ratio
-- Hedge one unit of $S$ with $h$ units of futures
The change in value is $\Delta S-h\,\Delta F$, with variance $\sigma_S^2-2h\rho\sigma_S\sigma_F+h^2\sigma_F^2$.
-- Minimise over $h$
$$h^*=\rho\,\frac{\sigma_S}{\sigma_F}=\frac{\Cov(\Delta S,\Delta F)}{\Var(\Delta F)}.$$
This is the slope of a regression of spot changes on futures changes.
-- Insert it
The remaining variance is $\sigma_S^2(1-\rho^2)$. The share removed is $\rho^2$, the $R^2$ of the regression. A hedge can never be better than the correlation allows.
:::

## Worked example | An index, a currency and a jet-fuel hedge

**Index.** Spot 2,400, rate 6.5%, dividend yield 1.2%, six months:
$F=2400\,e^{(0.065-0.012)0.5}=2{,}464.45$. If the exchange quotes 2,480, buy the index and sell the futures. The gain of 15.55 per unit must cover trading, financing spreads and margin.

**Currency.** The spot is 83.50 rupees per dollar, with one-year rates of 6.5% in rupees and 4.5% in dollars, simply compounded. The one-year forward is $83.50\times1.065/1.045=85.10$. The dollar trades at a forward premium because its interest is lower. This is **covered interest parity**. It does not say that the rupee is expected to fall by that amount.

**Hedge ratio.** An airline hedges jet fuel with crude futures. Volatilities are 22% and 25%, correlation 0.8. Then $h^*=0.8\times22/25=0.704$, and the hedge removes $0.8^2=64\%$ of the variance, which is only $1-\sqrt{0.36}=40\%$ of the volatility.

## Experiment | Hedge effectiveness

:::fig hedge-ratio

The variance is a parabola in $h$. With a correlation of 0.7, hedging one for one can be *worse* than hedging half.

## Python | Arbitrage, value and a hedge that is tested out of sample

```python Prove the forward price by running the trade
import numpy as np
S0, r, q, T = 2400., .065, .012, .5
F = S0*np.exp((r-q)*T)
rng = np.random.default_rng(0)
ST = S0*np.exp(rng.normal(.10, .35, 5))                      # any future you like
quoted = 2480.
shares = np.exp(-q*T)                                        # dividends reinvested: one share at T
profit = quoted - ST + shares*np.exp(q*T)*ST - S0*shares*np.exp(r*T)
print("fair forward", F.round(2)); print("final prices", ST.round(0)); print("profit      ", profit.round(6))
```

Five very different futures and one profit. This is what an arbitrage looks like in code: no randomness survives.

```python A hedge ratio estimated on the past, judged on the future
import filtration as fl
f = fl.load("french_monthly")
tech, mkt = f.BusEq.values, (f.MktRF + f.RF).values
est, test = slice(-240, -120), slice(-120, None)
h = np.cov(tech[est], mkt[est])[0, 1]/mkt[est].var(ddof=1)
se = fl.ols(tech[est], mkt[est])["se"][1]
for name, ratio in (("no hedge", 0), ("one for one", 1), (f"estimated {h:.2f}", h)):
    hedged = tech[test] - ratio*mkt[test]
    print(f"{name:16s} volatility {hedged.std(ddof=1)*12**.5:.1%}   variance removed {1 - hedged.var()/tech[test].var():.0%}")
print("standard error of the ratio", se.round(3), "  best ratio with hindsight", (np.cov(tech[test], mkt[test])[0,1]/mkt[test].var(ddof=1)).round(2))
```

The ratio estimated in one decade, which contains the technology boom, is too high for the next. Here the simple one-for-one hedge does better. Estimated hedges must be judged on data that did not produce them.

## Validation | Consistency between contracts

```python Parity, convergence and value
from filtration import bs_price
K, sig = 2450., .2
call, put = bs_price(S0, K, T, r, sig, "call", q), bs_price(S0, K, T, r, sig, "put", q)
print("call - put       ", round(call - put, 8), "   forward value", round((F - K)*np.exp(-r*T), 8))
for tau in (.5, .1, .01, 0): print(f"time left {tau:4.2f}: basis {S0 - S0*np.exp((r-q)*tau):8.3f}")
rd, rf_, X = .065, .045, 83.5
dollars = (1/X)*(1+rf_)                                       # invest one rupee through dollars, sold forward
print("round trip through dollars earns", dollars*X*(1+rd)/(1+rf_) - 1, " the same as the rupee rate", rd)
```

## Interpretation | What a forward price tells you

- **It is a financing statement and not a forecast.** An index forward above spot shows that interest exceeds dividends.
- **For things you cannot store or borrow, the argument weakens.** Electricity forwards do contain expectations, because no one can buy it now and deliver it later.
- **Backwardation**, with futures below spot, in a storable commodity signals a convenience yield: people pay to have the goods now.

## Limits | Where the free profit goes

- **Short-selling costs.** If a stock is expensive to borrow, the forward can stay below fair value.
- **Margin calls.** A hedge that is right in the long run can fail in the short run for lack of cash. Metallgesellschaft lost over a billion dollars in 1993 this way.
- **Covered interest parity has gaps.** Since 2008 currency forwards have deviated by tens of basis points, because balance sheets are costly to use.

## Assessment

:::quiz forwards-futures

=== questions
?mc ff1 1 forward pricing
Two analysts agree on spot, rate and dividends, but one expects the stock to double. Their fair forward prices
* are equal, because the forward is priced by replication
- differ, and the optimist's is higher
- differ, and the optimist's is lower because of discounting
- are equal only if both are risk-neutral
> The cash-and-carry trade uses no forecast. Opinions affect whether you want the position and not its price.
?mc ff2 1 basis risk
A gold miner sells futures on exactly the metal and the delivery date that it will supply. Its remaining risk is mainly
* liquidity: margin payments before the gold is sold
- the final price of gold
- the correlation between gold and the futures
- the drift of the gold price
> The hedge locks in the price. If gold rises, daily losses on the futures must be paid now while the gain on the metal comes later.
?mc ff3 1 hedge ratios
The correlation between your exposure and the futures is 0.6. The best possible hedge reduces *volatility* by
* 20%
- 60%
- 36%
- 40%
> Remaining volatility is $\sqrt{1-0.36}=0.8$ of the original. A correlation of 0.6 buys surprisingly little.
?num ff4 forward pricing | 150*exp((0.05-0.02)*0.75) | 0.02
A stock index is at 150, the rate is 5% and the dividend yield 2%, both continuous. What is the nine-month forward price?
> $150e^{0.03\times0.75}=153.41$.
?num ff5 value of a forward | (108-100)*exp(-0.04*0.5) | 0.02
You are long a forward struck at 100. The current forward price for the same date, six months ahead, is 108, and the rate is 4%. What is your contract worth?
> $(108-100)e^{-0.02}=7.84$.
?expr ff6 covered interest parity | S,r,f,T | S*exp((r-f)*T)
Give the forward exchange rate for maturity $T$ with spot $S$, domestic rate $r$ and foreign rate $f$, continuously compounded.
> Holding the foreign currency earns $f$, which plays the role of a dividend yield.
?code ff7 3 arbitrage | Find the arbitrage
Write `carry_trade(S, F, r_borrow, r_lend, q, T, cost)`. `cost` is the total trading cost per unit, paid at maturity. Return `("sell forward", profit)`, `("buy forward", profit)` or `("none", 0.0)`, where profit is per unit of forward at maturity. Borrowing is more expensive than lending.
```starter
import numpy as np

def carry_trade(S, F, r_borrow, r_lend, q, T, cost):
    # your code here
    ...
```
```tests
import numpy as np
def test_high():
    "A forward that is too high"
    a, p = carry_trade(100, 110, .05, .05, 0, 1, 0); assert a == "sell forward" and abs(p - (110-100*np.exp(.05))) < 1e-9, (a, p)
def test_low():
    "A forward that is too low"
    a, p = carry_trade(100, 101, .05, .05, 0, 1, 0); assert a == "buy forward" and abs(p - (100*np.exp(.05)-101)) < 1e-9, (a, p)
def test_band():
    "Inside the band nothing can be done"
    F = 100*np.exp(.05); assert carry_trade(100, F, .06, .04, 0, 1, 0)[0] == "none"
def test_costs():
    "Costs remove a small gain"
    F = 100*np.exp(.05)+.3; assert carry_trade(100, F, .05, .05, 0, 1, .5)[0] == "none"; assert carry_trade(100, F, .05, .05, 0, 1, .1)[0] == "sell forward"
def test_dividends():
    "Dividends lower the fair forward"
    assert carry_trade(100, 100*np.exp(.03), .05, .05, .02, 1, 1e-6)[0] == "none"
```
```sol
import numpy as np

def carry_trade(S, F, r_borrow, r_lend, q, T, cost):
    upper = S * np.exp((r_borrow - q) * T) + cost      # make a long position with borrowed money
    lower = S * np.exp((r_lend - q) * T) - cost        # short the asset and lend the proceeds
    if F > upper: return "sell forward", float(F - upper)
    if F < lower: return "buy forward", float(lower - F)
    return "none", 0.0
```
! Each direction has its own bound: buying the asset uses the borrowing rate, shorting it uses the lending rate.
?open ff8 hedging policy
An exporter will receive 10 million dollars in a year and reports in rupees. The board asks whether to sell the dollars forward at a premium of 2% to spot, "since the premium is free money". Advise them.
* Explains that the premium reflects the interest differential and is not a gain
* States what the forward removes and what the firm gives up
* Considers whether the receipt is certain, and what happens if it does not arrive
* Compares alternatives such as a partial hedge or options, with their costs
* Suggests a policy fixed in advance, not a view on the rupee
> The forward is 2% above spot because rupee interest is higher than dollar interest. Someone who converts at spot today and invests gets the same. So it is neither profit nor forecast. The forward fixes the rupee amount and gives up any gain from a weaker rupee. If the sale may fall through, a forward becomes a speculative position, so hedge only the reliable part, or use a put on the dollar, whose premium is the known cost of keeping the upside. The decision depends on how much rupee variation the firm can bear given its costs and debt. Write the policy as a percentage of forecast receipts by horizon and apply it whatever the market view.
?card
Forward price with continuous dividend yield, and the trade behind it.
> $F=Se^{(r-q)T}$: borrow, buy $e^{-qT}$ shares, reinvest dividends, deliver.
?card
Value of a forward struck at $K$ when the current forward is $F$.
> $(F-K)e^{-r(T-t)}$.
?card
Minimum-variance hedge ratio and the variance it removes.
> $h=\rho\sigma_S/\sigma_F$, and a share $\rho^2$ of the variance.
?recall Prove the forward price
From memory: derive the forward price of an asset with dividend yield $q$ by describing both arbitrage trades and their cash flows.
* Describes the zero-cost trade when the forward is too high, with $e^{-qT}$ units
* Shows that the profit at $T$ does not depend on $S_T$
* Describes the reverse trade
* States the conclusion and points out that no expected return was used
> If $F>S_0e^{(r-q)T}$: borrow $S_0e^{-qT}$, buy $e^{-qT}$ units, reinvest dividends to hold one unit at $T$, and sell forward. At $T$ receive $F$ and repay $S_0e^{(r-q)T}$. If $F$ is lower, short $e^{-qT}$ units, lend the proceeds and buy forward. Both profits are certain, so $F=S_0e^{(r-q)T}$. The drift of the asset plays no part.
