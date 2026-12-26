---
title: American options and better trees
mins: 100
sum: The right to act early, solved by working backwards. Trinomial lattices, the exercise boundary, and pricing early exercise by simulation.
pre: no-arbitrage, black-scholes, martingales
out: Price American options by backward induction and read the exercise boundary; Build a trinomial tree and explain its link to finite differences; Implement and criticise the Longstaff-Schwartz method
read: longstaff ~ The original regression method: short and readable after this lesson. | fmnm ~ The notebook on American options, as a second implementation.
---
## Problem | When is it right to stop waiting?

You own a put with strike 105 on a stock that has fallen to 75. Exercising now gives 30, today. Waiting keeps the chance of more, and costs interest on the 30. At some price the balance tips and you should act.

Almost all listed stock options are American: the holder may exercise on any day. There is no closed formula for the put. The problem is a small masterpiece of reasoning backwards. You cannot decide today without knowing what waiting is worth, and that depends on the best decision tomorrow. So start at the end.

## Mathematics | Value as the best of two choices

:::def American option value
$$V_0=\sup_{\tau\le T}\E^\Q\big[e^{-r\tau}g(S_\tau)\big],$$
the supremum over all [[lesson-martingales|stopping times]]. In a tree this becomes the **dynamic programming** recursion
$$V_n=\max\big(g(S_n),\ e^{-r\Delta t}\E^\Q[V_{n+1}\mid\F_n]\big),\qquad V_N=g(S_N).$$
:::

The second argument is the **continuation value**. The discounted value process is a supermartingale: it loses value on average exactly in those states where you should have exercised and did not.

:::def Exercise boundary
For a put there is a critical price $S^*(t)$. Exercise if $S\le S^*(t)$ and wait otherwise. $S^*$ rises towards expiry and reaches $\min(K,\,rK/q)$ just before it, for dividend yield $q>0$, and $K$ if $q\le r$.
:::

In continuous time the price satisfies the Black-Scholes equation in the waiting region and equals the payoff in the exercise region. At the boundary the two pieces join smoothly, in value and in slope: **smooth pasting**.

## Derivation | Calls, trinomials and regression

:::derive Never exercise a call early without dividends
-- Bound the European call from below
By parity $C\ge S-Ke^{-r(T-t)}$.
-- Compare with exercise
For $r>0$ and $t<T$, $S-Ke^{-r(T-t)}>S-K$.
-- Conclude
Selling the option always beats exercising it. The American call is worth the European. For a put the inequality runs the other way, since $K$ received today earns interest. Early exercise of a put is about the **interest on the strike**, and early exercise of a call is about the **dividend on the stock**.
:::

:::derive A trinomial tree
-- Allow three moves
In log price move by $+\Delta x,\,0,\,-\Delta x$ with probabilities $p_u,p_m,p_d$. Let $\nu=r-q-\tfrac12\sigma^2$.
-- Match mean and variance over $\Delta t$
$(p_u-p_d)\Delta x=\nu\Delta t$ and $(p_u+p_d)\Delta x^2=\sigma^2\Delta t+\nu^2\Delta t^2$. So
$$p_{u,d}=\tfrac12\Big(\frac{\sigma^2\Delta t+\nu^2\Delta t^2}{\Delta x^2}\pm\frac{\nu\Delta t}{\Delta x}\Big),\qquad p_m=1-p_u-p_d.$$
-- Choose the spacing
All three must be positive. $\Delta x=\sigma\sqrt{3\Delta t}$ gives $p_m\approx\tfrac23$ and matches the fourth moment of a normal step as well.
-- Notice what you have built
The value at a node is a weighted sum of three neighbours one step later. That is an explicit finite-difference scheme for the Black-Scholes equation. Trees and PDE solvers are the same idea in two languages.
:::

:::derive Longstaff and Schwartz: regression instead of a tree
-- See the difficulty
With several assets a tree is too large. Simulated paths go forwards, but the decision needs the continuation value, a conditional expectation.
-- Estimate it by regression
At each date, among the paths that are in the money, regress the discounted *later* cash flow on functions of the current price, for example $1,S,S^2$. The fitted value estimates $\E[\cdot\mid S]$.
-- Decide, and keep the realised cash
If exercise exceeds the fitted value, replace the path's cash flow by the payoff now. Otherwise keep the realised later cash flow and *not* the fitted value.
-- Know the direction of the error
Any rule that you can follow is worth at most the best rule. Applied to **new** paths, the method gives a value that is biased low. Applied to the paths used in the regression, it peeks a little and may be biased high.
:::

## Worked example | Three steps by hand

A put with $S=100$, $K=105$, $T=1$, $r=5\%$, $\sigma=25\%$ in three steps: $u=1.1553$, $d=0.8656$, $q=0.5220$, discount per step 0.98347.

1. **Expiry.** Prices 154.19, 115.53, 86.56, 64.86. Payoffs 0, 0, 18.44, 40.14.
2. **After two steps**, at 74.93: waiting is worth $0.98347(0.522\times18.44+0.478\times40.14)=28.34$. Exercising gives 30.07. **Exercise.** At 100: waiting 8.67, exercising 5. Wait.
3. **After one step**, at 86.56: waiting $0.98347(0.522\times8.669+0.478\times30.07)=18.59$, exercising 18.44. Wait, by a hair.
4. **Today**: 10.83. The European value in the same tree is 10.45. The right to act early adds 0.38 here. With 2,000 steps the values are 10.64 and 9.88.

## Experiment | The boundary

:::fig exercise-boundary

Set the interest rate close to zero and the boundary sinks out of sight: without interest on the strike there is no reason to hurry.

## Python | Two methods for one price

```python A trinomial tree with early exercise and a boundary
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
def trinomial(S, K, T, r, sig, n, q=0.0, kind="put", american=True, boundary=False):
    dt = T/n; dx = sig*np.sqrt(3*dt); nu = r - q - sig**2/2
    a = (sig**2*dt + nu**2*dt**2)/dx**2; b = nu*dt/dx
    pu, pd, pm = .5*(a+b), .5*(a-b), 1-a
    assert min(pu, pm, pd) > 0, "negative probability: use more steps"
    x = S*np.exp(dx*np.arange(-n, n+1)); w = 1 if kind == "call" else -1
    pay = np.maximum(w*(x-K), 0); v = pay.copy(); edge = []
    for i in range(n-1, -1, -1):
        cont = np.exp(-r*dt)*(pd*v[:-2] + pm*v[1:-1] + pu*v[2:]); k = n - i            # nodes still reachable
        now = pay[k:len(pay)-k]; v = np.maximum(cont, now) if american else cont
        if american and boundary:
            ex = x[k:len(x)-k][(now > cont) & (now > 0)]; edge.append((i*dt, ex.max() if len(ex) else np.nan))
    return (float(v[0]), np.array(edge)) if boundary else float(v[0])
par = (100, 105, 1, .05, .25)
ref = fl.crr_price(*par, 4000, "put", True)
for n in (25, 50, 100, 200): print(f"n={n:3d}  trinomial error {trinomial(*par, n)-ref:8.4f}   binomial error {fl.crr_price(*par, n, 'put', True)-ref:8.4f}")
p, e = trinomial(*par, 400, boundary=True)
plt.plot(e[:, 0], e[:, 1]); plt.axhline(105, color="k", ls="--", lw=1); plt.title("Critical price of an American put: exercise below the line"); plt.xlabel("years");
```

```python Longstaff-Schwartz, with an honest second set of paths
def paths(S, T, r, sig, n, m, seed):
    z = np.random.default_rng(seed).standard_normal((m//2, n)); z = np.vstack([z, -z]); dt = T/n
    return S*np.exp(((r - sig**2/2)*dt + sig*np.sqrt(dt)*z).cumsum(1))
def basis(s, K): y = s/K; return np.column_stack([np.ones_like(y), y, y**2, y**3])
def lsm(S, K, T, r, sig, n=50, m=60_000):
    X = paths(S, T, r, sig, n, m, 1); D = np.exp(-r*T/n); cash = np.maximum(K - X[:, -1], 0); coef = [None]*n
    for i in range(n-2, -1, -1):
        cash *= D; itm = X[:, i] < K
        c = np.linalg.lstsq(basis(X[itm, i], K), cash[itm], rcond=None)[0]; coef[i] = c
        ex = K - X[itm, i] > basis(X[itm, i], K) @ c
        idx = np.where(itm)[0][ex]; cash[idx] = K - X[idx, i]
    same = cash.mean()*D
    Y = paths(S, T, r, sig, n, m, 2); alive = np.ones(m, bool); out = np.zeros(m)        # apply the fixed rule to new paths
    for i in range(n):
        g = np.maximum(K - Y[:, i], 0); go = alive & (g > 0) & ((g > basis(Y[:, i], K) @ coef[i]) if i < n-1 else True)
        out[go] = g[go]*D**(i+1); alive &= ~go
    return same, out.mean(), out.std()/m**.5
same, new, se = lsm(100, 105, 1, .05, .25)
print(f"same paths {same:.4f}   new paths {new:.4f} +- {2*se:.4f}   tree {ref:.4f}")
```

## Validation | Properties of every American price

```python Checks that need no reference value
rng = np.random.default_rng(0); worst = [0, 0, 0]
for _ in range(60):
    S, K, T, r, s = rng.uniform(70, 130), 100, rng.uniform(.1, 2), rng.uniform(.01, .1), rng.uniform(.1, .5)
    A, E = trinomial(S, K, T, r, s, 150), trinomial(S, K, T, r, s, 150, american=False)
    C, c = trinomial(S, K, T, r, s, 150, kind="call"), trinomial(S, K, T, r, s, 150, kind="call", american=False)
    worst[0] = max(worst[0], E - A, max(K-S, 0) - A)                 # at least European, at least intrinsic
    worst[1] = max(worst[1], abs(C - c))                             # call without dividends: no premium
    worst[2] = max(worst[2], (S - K) - (C - A), (C - A) - (S - K*np.exp(-r*T)))     # S-K <= C-P <= S-Ke^-rT
print("violations (should be about 0):", np.round(worst, 10))
```

American options do not satisfy put-call parity. They satisfy the pair of *inequalities* in the last test. Applying the equality to American quotes leads to the puzzle that you meet in [[lesson-implied-volatility|the SPY data]].

## Interpretation | The premium as insurance against regret

- **Early exercise needs a reason:** interest for puts, dividends for calls. The reason and its size can be read from the model.
- **A missed exercise is a gift** from holder to writer. Studies of dividend dates find many call holders who fail to exercise.
- **The same mathematics** covers prepayment of loans, callable bonds, and the decision to close a mine.

## Limits | Where the methods strain

- **Discrete dividends** break recombination. Practitioners model the price without the present value of dividends.
- **Regression basis.** Poor basis functions give a poor rule, and the price is too low without warning. An upper bound by duality tells you by how much.
- **Trees have no room for many assets.** Two are feasible, five are not.

## Assessment

:::quiz american-trees

=== questions
?mc at1 1 early exercise
Interest rates are zero and the stock pays no dividends. The American put is worth
* the same as the European put
- more, because early exercise is always valuable
- its intrinsic value
- less, because holders make mistakes
> The only benefit of early exercise of a put is interest on the strike. With $r=0$ waiting costs nothing.
?mc at2 1 early exercise
When can it be optimal to exercise an American *call* early?
* Just before a sufficiently large dividend
- When it is deep in the money and rates are high
- When volatility rises sharply
- Never, for any stock
> Exercising captures the dividend. Without one, selling the call always gives more than exercising it.
?mc at3 1 Longstaff-Schwartz
Why evaluate the exercise rule on a fresh set of paths?
* The rule was fitted to the first set, so its value there can be too high
- The first set does not contain enough paths in the money
- New paths reduce the regression error
- The method requires independent dates
> On new paths the rule cannot peek, so the estimate is a true lower bound up to noise.
?num at4 backward induction | max(100-85, exp(-0.02)*(0.5*0+0.5*28)) | 0.01
At a node the stock is 85, the strike of a put is 100, and next step's values are 0 and 28 with risk-neutral probability 0.5 each. The rate is 2% per step (continuous). What is the American value?
> Continuation is $14e^{-0.02}=13.72$ and exercise gives 15. Exercise.
?num at5 trinomial trees | 2/3 | 0.0005
In a trinomial tree with $\nu=0$ and $\Delta x=\sigma\sqrt{3\Delta t}$, what is the probability of the middle move?
> $p_u+p_d=\sigma^2\Delta t/\Delta x^2=\tfrac13$, so $p_m=\tfrac23$.
?expr at6 bounds | S,K,r,T | S-K*exp(-r*T)
Give the upper bound for $C-P$ for American options on a stock without dividends.
> $C$ equals the European call, and $P$ is at least the European put. So $C-P\le c-p=S-Ke^{-rT}$.
?code at7 3 backward induction | A callable payoff on a tree
Write `bermudan_put(S, K, T, r, sigma, n, dates)`: a CRR tree with `n` steps in which exercise is allowed only at the step numbers in `dates` (and at expiry). With no dates it is European, with all dates American.
```starter
import numpy as np

def bermudan_put(S, K, T, r, sigma, n, dates):
    # your code here
    ...
```
```tests
import numpy as np, filtration as fl
A = (100, 105, 1, .05, .25, 60)
def test_european():
    "No early dates gives the European tree"
    assert abs(bermudan_put(*A, []) - fl.crr_price(*A, "put")) < 1e-9
def test_american():
    "All dates gives the American tree"
    assert abs(bermudan_put(*A, range(60)) - fl.crr_price(*A, "put", True)) < 1e-9
def test_order():
    "More dates are worth more, and lie between the two"
    a, b, c, d = (bermudan_put(*A, x) for x in ([], [30], [15, 30, 45], range(60))); assert a < b < c < d, (a, b, c, d)
def test_now():
    "Exercise at step 0 is included when allowed"
    assert abs(bermudan_put(50, 105, 1, .05, .25, 60, [0]) - 55) < 1e-9
```
```sol
import numpy as np

def bermudan_put(S, K, T, r, sigma, n, dates):
    dates = set(dates); dt = T / n
    u = np.exp(sigma * np.sqrt(dt)); d = 1 / u
    q = (np.exp(r * dt) - d) / (u - d); D = np.exp(-r * dt)
    v = np.maximum(K - S * u ** np.arange(n, -n - 1, -2.0), 0)
    for i in range(n - 1, -1, -1):
        v = D * (q * v[:-1] + (1 - q) * v[1:])
        if i in dates:
            v = np.maximum(v, K - S * u ** np.arange(i, -i - 1, -2.0))
    return float(v[0])
```
! Take the maximum with the exercise value only at the permitted steps.
?open at8 method choice
You must price an American option on the worst of three stocks. Compare a tree, a finite-difference grid and regression on simulated paths. Choose one and explain how you would bound its error.
* Compares the growth of work with the number of assets
* Chooses regression Monte Carlo with a reason
* Specifies basis functions that include the payoff or the worst asset
* Uses independent paths for a lower bound and mentions a dual upper bound
* Validates on a case with a known answer, such as one asset or identical assets
> A grid with 200 points per asset has eight million nodes per time step, and a three-dimensional tree is similar. Both are possible but awkward, and impossible for five assets. Regression on paths scales easily. Basis: constant, the worst price and its powers, the other two in sorted order, and the payoff. Fit on 100,000 paths and evaluate on a new 100,000 to obtain a lower bound with a standard error. A dual upper bound from the estimated martingale shows the remaining gap. Tests: with perfectly correlated identical stocks the price equals the one-asset tree, and without early exercise it equals simple simulation.
?card
State the backward recursion for an American option.
> $V_n=\max(g(S_n),e^{-r\Delta t}\E^\Q[V_{n+1}\mid\F_n])$ with $V_N=g(S_N)$.
?card
Why is an American call without dividends never exercised early?
> $C\ge S-Ke^{-r(T-t)}>S-K$. Selling it gives more than exercising it.
?card
In Longstaff-Schwartz, which cash flow is kept when you do not exercise?
> The realised later cash flow of that path, discounted. The fitted value is used only for the decision.
?recall Early exercise: put against call
From memory: explain with a proof why the call without dividends is never exercised early, and why the same argument fails for the put. Say what drives early exercise in each case.
* Lower bound for the call from parity
* Compares it with intrinsic value for $r>0$
* Shows that the put's bound $Ke^{-r(T-t)}-S$ lies below $K-S$
* Names interest on the strike and dividends as the drivers
> $C\ge S-Ke^{-r(T-t)}>S-K$, so exercise is dominated by selling. For the put the analogous bound is $Ke^{-r(T-t)}-S<K-S$, which leaves room for the European put to be worth less than its intrinsic value, and then exercising wins. Exercising a put brings the strike forward and earns interest. Exercising a call brings the stock forward and earns its dividend.
