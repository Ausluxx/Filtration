## Problem | The market quotes a price. What is it telling you?

Black-Scholes turns five inputs into a price. Four of them can be looked up: spot, strike, expiry and the interest rate. The fifth, future volatility, cannot. Meanwhile the option's price is right there on the screen. So run the formula backwards: which volatility makes the model agree with the market?

If the model were true, every option on the same stock would give the same answer. They do not, and the way they disagree is among the most informative pictures in finance. In this lesson you clean a real option chain on SPY (the S&P 500 fund), extract the smile, and turn it into the market's implied distribution of the index six months ahead.

## Mathematics | Inverting the formula

Because vega is strictly positive, $C(\sigma)$ is strictly increasing. It rises from $\max(S_0e^{-qT}-Ke^{-rT},0)$ at $\sigma=0$ to $S_0e^{-qT}$ as $\sigma\to\infty$. So for any price strictly between those bounds there is **exactly one** implied volatility, and for a price outside them there is none.

No closed-form inverse exists, so we solve $C(\sigma)-C_{\text{mkt}}=0$ numerically.

:::derive Newton's method and where it fails
-- Linearise around a guess
$C_{\text{mkt}}\approx C(\sigma_k)+\text{Vega}(\sigma_k)(\sigma-\sigma_k)$.
-- Solve for the next guess
$$\sigma_{k+1}=\sigma_k-\frac{C(\sigma_k)-C_{\text{mkt}}}{\text{Vega}(\sigma_k)}.$$
Close to the root the number of correct digits roughly doubles at each step.
-- Find the weakness
Far from the money, vega is almost zero. Dividing by it throws the next guess far away, possibly to a negative volatility. A bracketing method such as Brent's is slower and cannot escape its bracket. The library here uses Brent. Production systems often try Newton first and fall back.
:::

A good first guess near the money comes from expanding the formula at $K=F$: $\ C\approx0.4\,\sigma\sqrt T\,Fe^{-rT}$, so $\sigma\approx\dfrac{2.5\,C}{Fe^{-rT}\sqrt T}$. It is a handy piece of mental arithmetic.

## Derivation | From option prices to a probability density

:::derive Breeden and Litzenberger (1978)
-- Write the call as an integral against the unknown density
Let $f$ be the risk-neutral density of $S_T$. No model is assumed:
$$C(K)=e^{-rT}\int_K^\infty(x-K)f(x)\,\dd x.$$
-- Differentiate once in $K$
The integrand vanishes at the lower limit, so only the inside contributes:
$$\frac{\partial C}{\partial K}=-e^{-rT}\int_K^\infty f(x)\,\dd x=-e^{-rT}\,\Q(S_T>K).$$
The slope of the call curve is a (discounted) probability.
-- Differentiate again
$$\boxed{\ f(K)=e^{rT}\,\frac{\partial^2C}{\partial K^2}\ }$$
The curvature of call prices across strikes *is* the density.
-- Connect it to a trade
A butterfly $C(K-h)-2C(K)+C(K+h)$ pays a triangle around $K$. Its price divided by $h^2$ approximates $\partial^2C/\partial K^2$. A negative butterfly price would mean a negative probability, which is an arbitrage. That is why call prices must be convex in strike.
:::

## Worked example | One contract, start to finish

The data are SPY quotes from the close of 2 July 2020, with SPY at 312.23, for expiry 15 January 2021 ($T=197/365=0.540$).

Suppose we take the forward to be 311.05 and look at an at-the-money option worth 23.48. The approximation gives
$$\sigma\approx\frac{2.5\times23.48}{311\times\sqrt{0.540}}=25.7\%.$$
The exact inversion gives 25.25%. The VIX, a model-free 30-day measure computed from S&P 500 options, closed at 27.68 that day. We are in the right area.

## Experiment | A wrong forward shows up as a split smile

A call and a put at the same strike must have the same implied volatility, because of parity. If yours disagree, the usual cause is not the market. It is your forward.

:::fig smile

Start with the dividend yield at zero, which many tutorials assume. Calls and puts separate visibly. Then increase $q$ until the two curves meet around the money. You have just measured the forward from the options themselves, and the parity regression below does the same thing systematically.

## Python | A real option chain, step by step

```python 1. Load and clean
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import filtration as fl

S, T = 312.23, 197/365
raw = fl.load("spy_options").query("expiry == '2021-01-15'")
chain = raw[(raw.bid > 0) & (raw.ask > raw.bid)].copy()
chain["spread"] = (chain.ask - chain.bid)/chain.mid
print(len(raw), "quotes,", len(chain), "with a live two-sided market")
quotes = chain.pivot(index="strike", columns="type", values="mid").dropna()
quotes.loc[300:325]
```

A zero bid means nobody will buy from you at any price, so the midpoint is fiction. Cleaning rules like this change results more than the choice of model does.

```python 2. The forward and discount factor from put-call parity
near = quotes[(quotes.index > .9*S) & (quotes.index < 1.1*S)]
slope, intercept = np.polyfit(near.index, near.call - near.put, 1)   # C - P = D*F - D*K
D, F = -slope, -intercept/slope
print(f"discount factor {D:.4f}  ->  implied rate {-np.log(D)/T:+.2%}")
print(f"forward {F:.2f}  against spot {S}")
```

**Stop here.** The fitted discount factor is above 1, an implied interest rate of about −1.1%, when six-month Treasury bills yielded +0.16%. Nothing crashed and the regression fits to within a few cents. Is it a bug, bad data, or something real?

It is real. SPY options are **American**, and parity is an equality only for European options. SPY pays dividends, so deep in-the-money calls carry an early-exercise premium, which is largest at low strikes. That tilts $C-P$ and steepens the slope. We can test the explanation by pricing American options with a *known* rate and running the same regression.

```python 3. Test the explanation: does early exercise reproduce the anomaly?
K = np.arange(282, 344, 4.0)
vols = np.interp(K, [280, 300, 320, 340], [.306, .274, .236, .200])
r_true, q_true = 0.0016, 0.018
for am in (False, True):
    y = [fl.crr_price(S,k,T,r_true,v,300,"call",am,q_true) - fl.crr_price(S,k,T,r_true,v,300,"put",am,q_true) for k, v in zip(K, vols)]
    b, a = np.polyfit(K, y, 1)
    print(f"{'American' if am else 'European':9s} implied rate {-np.log(-b)/T:+.2%}   (true {r_true:+.2%})")
```

European prices return the true rate. American prices return roughly −0.9%, close to what the market data gave. The explanation passes a test that it could have failed. In what follows we use out-of-the-money options, where the early-exercise premium is small, together with the parity forward.

```python 4. The implied volatility smile
r = -np.log(D)/T; q = -np.log(F*D/S)/T       # carry that reproduces the observed forward
iv = pd.Series({k: fl.implied_vol(quotes.loc[k, "call" if k >= F else "put"], S, k, T, r, "call" if k >= F else "put", q) for k in quotes.index}).dropna()
iv = iv[(iv.index > 150) & (iv.index < 430)]
plt.plot(iv.index, iv, ".-", lw=1); plt.axvline(F, color="k", lw=.8, ls="--")
plt.title("SPY, 15 January 2021 expiry, seen from 2 July 2020"); plt.xlabel("strike"); plt.ylabel("implied volatility")
iv.loc[[200, 250, 300, 310, 320, 350]].round(3)
```

If Black-Scholes were true this would be a horizontal line. A strike of 200 trades at 42% volatility and a strike of 350 at 18.5%.

```python 5. The risk-neutral density
from scipy.optimize import least_squares
x = np.log(iv.index.values/F); w = iv.values**2*T
def svi(p, x):        # Gatheral's five-parameter form for total variance
    a, b, rho, m, s = p
    return a + b*(rho*(x - m) + np.sqrt((x - m)**2 + s**2))
keep = np.abs(x) < .35
fit = least_squares(lambda p: np.sqrt(np.maximum(svi(p, x[keep]), 1e-9)/T) - iv.values[keep], [.01, .1, -.5, 0, .1], bounds=([-1,0,-.999,-1,1e-4],[1,5,.999,1,2]))
print(f"fit error {np.sqrt(np.mean(fit.fun**2))*100:.2f} volatility points")

k = np.arange(150, 480, 1.0)
C = fl.bs_price(S, k, T, r, np.sqrt(svi(fit.x, np.log(k/F))/T), "call", q)
pdf = np.exp(r*T)*np.gradient(np.gradient(C, k), k)
k, pdf = k[2:-2], pdf[2:-2]                         # one-sided differences at the edges are unreliable
atm = np.sqrt(svi(fit.x, 0.0)/T)
from scipy.stats import lognorm
flat = lognorm(atm*np.sqrt(T), scale=F*np.exp(-atm**2*T/2)).pdf(k)
plt.plot(k, pdf, label="implied by the smile"); plt.plot(k, flat, label="lognormal at the same ATM volatility"); plt.legend()
plt.title("Risk-neutral density of SPY for January 2021")
print(f"mass on the grid {pdf.sum():.3f}, minimum density {pdf.min():.1e}")
print(f"P(S < 200): smile {pdf[k < 200].sum():.3f}, lognormal {flat[k < 200].sum():.3f}")
print(f"P(S > 380): smile {pdf[k > 380].sum():.3f}, lognormal {flat[k > 380].sum():.3f}")
```

We fit a smooth curve before differentiating because second differences of raw quotes amplify noise by a factor of $1/h^2$.

## Validation | Did we do anything that data cannot support?

```python Round trip, vendor comparison, convexity
otm = {k: ("call" if k >= F else "put") for k in iv.index}
back = np.array([fl.bs_price(S, k, T, r, iv[k], otm[k], q) for k in iv.index])
mkt = np.array([quotes.loc[k, otm[k]] for k in iv.index])
print("largest round-trip error", np.abs(back - mkt).max())

vend = chain.set_index(["strike", "type"]).vendor_iv
diff = pd.Series({k: iv[k] - vend[(k, otm[k])] for k in iv.index if .8*S < k < 1.2*S})
print(f"against the data vendor's own implied volatilities: mean {diff.mean()*100:+.2f}, worst {diff.abs().max()*100:.2f} volatility points")

c = quotes.call.loc[250:360]; h = np.diff(c.index.values)
s = np.diff(c.values)/h
print("violations of convexity in raw call mid prices:", int((np.diff(s) < 0).sum()), "of", len(s) - 1)
```

The vendor uses its own rate and dividend assumptions, so small systematic differences are expected. Convexity violations in the raw mids are usually smaller than the bid-ask spread: they are quoting noise and not an arbitrage you could trade.

## Interpretation | Reading the skew

- **The left tail is expensive.** Investors pay up for crash protection. The smile density has a longer left tail and a lower chance of a very large rise than a lognormal with the same central volatility.
- **These are risk-neutral probabilities.** They combine beliefs with the price of insurance. An implied probability of a crash is normally higher than the frequency with which crashes occur. Do not quote it as a forecast.
- **The skew is a measurement of a missing mechanism.** Volatility tends to rise when prices fall, and prices jump. Local volatility, Heston and jump models each supply one of these. Compare them in the [[lab-volatility|volatility laboratory]].

## Limits | What this analysis cannot tell you

- **One day, one underlying.** July 2020 was an unusual period. The *shape* of equity index skew is persistent, and its level is not.
- **Stale and asynchronous quotes.** End-of-day option mids and the closing index level are not from the same second.
- **American options treated as European.** The bias is small out of the money. For precise work, imply volatility with an American pricer.
- **The tails are extrapolated.** Beyond the last liquid strike the density comes from the shape of the fitted curve and not from prices.

You have now gone from probability axioms to an independent piece of options research. The [[case-options|options case study]] asks you to repeat it on a different expiry, where the data are worse, and to defend your choices.

## Assessment

:::quiz implied-volatility
