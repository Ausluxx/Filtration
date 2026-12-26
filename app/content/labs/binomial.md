## Background | Replication, one step at a time

With $u=e^{\sigma\sqrt{\Delta t}}$ and $d=1/u$, each node is worth $e^{-r\Delta t}[qV_u+(1-q)V_d]$ with $q=\dfrac{e^{r\Delta t}-d}{u-d}$. An American option takes the larger of that value and immediate exercise. See [[lesson-no-arbitrage|the lesson on no-arbitrage]].

A **trinomial** tree adds a middle branch. With $u=e^{\sigma\sqrt{2\Delta t}}$ and Boyle's probabilities
$$p_u=\left(\frac{e^{r\Delta t/2}-e^{-\sigma\sqrt{\Delta t/2}}}{e^{\sigma\sqrt{\Delta t/2}}-e^{-\sigma\sqrt{\Delta t/2}}}\right)^2,\quad p_d=\left(\frac{e^{\sigma\sqrt{\Delta t/2}}-e^{r\Delta t/2}}{e^{\sigma\sqrt{\Delta t/2}}-e^{-\sigma\sqrt{\Delta t/2}}}\right)^2,\quad p_m=1-p_u-p_d,$$
one trinomial step equals two binomial steps of half the length. Details are in [[lesson-american-trees|the lesson on better trees]].

## Assumptions | The tree's own limits

No dividends, constant volatility and rate. If the periods are so long that $e^{r\Delta t}>u$, then $q>1$ and the tree itself contains an arbitrage. The lab reports this and gives no price.

## Implementation | The early-exercise boundary

```python Where should an American put be exercised?
import numpy as np
import matplotlib.pyplot as plt
S0, K, T, r, sigma, n = 100, 105, 1.0, .05, .25, 400
dt = T/n; u = np.exp(sigma*np.sqrt(dt)); q = (np.exp(r*dt) - 1/u)/(u - 1/u); disc = np.exp(-r*dt)
v = np.maximum(K - S0*u**np.arange(n, -n-1, -2.0), 0); edge = np.full(n, np.nan)
for i in range(n - 1, -1, -1):
    s = S0*u**np.arange(i, -i-1, -2.0); cont = disc*(q*v[:-1] + (1-q)*v[1:]); ex = K - s > cont
    if ex.any(): edge[i] = s[ex].max()
    v = np.where(ex, K - s, cont)
plt.plot(np.arange(n)*dt, edge); plt.axhline(K, color="k", lw=.8, ls="--")
plt.title(f"Exercise below this price. American put = {v[0]:.3f}"); plt.xlabel("time in years"); plt.ylabel("stock price")
```

## Validation | Parity is exact, convergence is not

Parity holds to about twelve decimals for any number of periods, since it depends only on the martingale condition. The distance to Black-Scholes falls like $1/n$ and oscillates, for the reason given in [[lesson-validation|the lesson on validation]].

## Further experiments | Questions to answer by using the lab

1. Set the rate to zero for a put. What happens to the yellow nodes? Explain why.
2. Compare the early-exercise premium at strikes 80, 100 and 120. Is it larger in absolute or relative terms for deep in-the-money puts?
3. In *Binomial against trinomial*, how many binomial steps match 50 trinomial ones? Compare the number of nodes, not only the steps.
4. Why does averaging the trees with $n$ and $n+1$ steps work so well? Look at the zigzag.
5. How many periods keep the European error below one cent for good, not only at a lucky $n$?
