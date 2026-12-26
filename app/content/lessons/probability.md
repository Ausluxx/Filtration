## Problem | You are pricing a payoff you cannot see yet

A company reports earnings after the close. If the number is good, a digital contract pays you 100. If not, it pays nothing. A dealer offers it at 60. Should you buy?

You cannot answer by asking what *will* happen. You can answer by describing what *could* happen, how much weight each outcome deserves given what you know, and what the payoff is worth on average under those weights. Then somebody tells you that a major supplier has just raised guidance. Nothing about the company has changed, but your information has, and the value you put on the contract should change with it.

That is the whole subject in miniature. A price is an average over possible futures, taken **conditional on information**. When information arrives, the average moves. Options, bonds and insurance contracts differ in the payoff and in how the future is modelled, and they all share this structure.

:::side Why this lesson comes first
Black-Scholes is a conditional expectation. So is a Monte Carlo price, a GARCH forecast and a credit spread. If conditional expectation is solid, the rest of the course is about choosing the model.
:::

## Mathematics | Outcomes, events, and what is known

A probability model has three parts, written $(\Omega, \F, \P)$.

- $\Omega$ is the **sample space**, the set of all outcomes $\omega$. For two days of up or down moves, $\Omega=\{uu, ud, du, dd\}$.
- $\F$ is a collection of **events**, the subsets of $\Omega$ whose probability we can talk about. It contains $\Omega$ and is closed under complements and countable unions. Such a collection is called a $\sigma$-algebra.
- $\P$ assigns each event a number in $[0,1]$, with $\P(\Omega)=1$ and $\P(\cup_i A_i)=\sum_i\P(A_i)$ for disjoint events.

The second item looks like bureaucracy. In finance it is the important one, because it represents **information**. After one day you know whether the first move was up or down. The questions you can answer are exactly the events

$$\F_1=\{\varnothing,\ \{uu,ud\},\ \{du,dd\},\ \Omega\}.$$

You cannot yet answer "did it go up twice?", and indeed $\{uu\}\notin\F_1$. After two days you can answer everything: $\F_2$ contains every subset. The growing sequence $\F_0\subseteq\F_1\subseteq\F_2$ is called a **filtration**. It is the mathematical record of what is known at each time, and it is where this course gets its name.

:::def Conditional probability
For $\P(B)>0$,
$$\P(A\mid B)=\frac{\P(A\cap B)}{\P(B)}.$$
Restrict attention to the outcomes in $B$, then rescale so they carry total probability one.
:::

Two consequences do most of the work. The **law of total probability** splits an event over a partition $B_1,\dots,B_n$ of $\Omega$, and **Bayes' rule** reverses the direction of conditioning:

$$\P(A)=\sum_i \P(A\mid B_i)\,\P(B_i),\qquad \P(B_j\mid A)=\frac{\P(A\mid B_j)\,\P(B_j)}{\sum_i \P(A\mid B_i)\,\P(B_i)}.$$

Events are **independent** when $\P(A\cap B)=\P(A)\P(B)$, so that learning $B$ tells you nothing about $A$. Independence is a modelling assumption, and in markets it is often the one that fails: defaults, for example, cluster.

For a random payoff $X$ taking value $x_i$ with probability $p_i$, the **expectation** is $\E[X]=\sum_i x_ip_i$. The **conditional expectation** $\E[X\mid B]$ is the same average using the conditional probabilities. When we condition on a whole information set $\F_t$ instead of a single event, we get one number for each thing we might have learned. So $\E[X\mid\F_t]$ is itself a **random variable**: before time $t$ you do not know which value it will take.

## Derivation | Conditional expectation is the best forecast, and forecasts must be consistent

Two results explain why pricing theory is built on conditional expectation and not on some other summary, such as the median or the most likely outcome.

:::derive Why the conditional mean is the best forecast
-- State the problem
We observe information $\F$ and must announce a forecast $Y$ of $X$ that uses only $\F$. Judge it by mean squared error:
$$\min_{Y\ \text{known given}\ \F}\ \E\big[(X-Y)^2\big].$$
-- Add and subtract the candidate
Let $M=\E[X\mid\F]$ and write $X-Y=(X-M)+(M-Y)$. Then
$$\E[(X-Y)^2]=\E[(X-M)^2]+2\,\E[(X-M)(M-Y)]+\E[(M-Y)^2].$$
-- Show that the cross term vanishes
Condition on $\F$ first. Given $\F$, the factor $M-Y$ is known and comes out of the inner expectation:
$$\E[(X-M)(M-Y)]=\E\big[(M-Y)\,\underbrace{\E[X-M\mid\F]}_{=\,M-M\,=\,0}\big]=0.$$
The forecast error $X-M$ is uncorrelated with anything you knew when you made the forecast. If it were not, you could have used that correlation to do better.
-- Read off the minimum
$$\E[(X-Y)^2]=\E[(X-M)^2]+\E[(M-Y)^2]\ \ge\ \E[(X-M)^2],$$
with equality only when $Y=M$. The first term is irreducible uncertainty. The second is the cost of not using your information properly.
:::

:::derive The tower property: today's forecast of tomorrow's forecast is today's forecast
-- Set up a partition
Let $B_1,\dots,B_n$ be the things you might learn tomorrow, so that $\E[X\mid\F_1]$ equals $\E[X\mid B_i]$ when $B_i$ occurs.
-- Average the conditional averages
$$\E\big[\E[X\mid\F_1]\big]=\sum_i \E[X\mid B_i]\,\P(B_i)=\sum_i\sum_\omega X(\omega)\,\frac{\P(\{\omega\}\cap B_i)}{\P(B_i)}\,\P(B_i).$$
-- Cancel and recombine
The $\P(B_i)$ cancel, and because the $B_i$ partition $\Omega$ each outcome is counted once:
$$\E\big[\E[X\mid\F_1]\big]=\sum_\omega X(\omega)\,\P(\omega)=\E[X].$$
-- State it for any two dates
The same argument inside each branch gives, for $s\le t$,
$$\E\big[\E[X\mid\F_t]\,\big|\,\F_s\big]=\E[X\mid\F_s].$$
You cannot expect your opinion to change in a particular direction. If you did, you should already have changed it.
:::

A process $M_t$ with $\E[M_t\mid\F_s]=M_s$ is called a **martingale**. The tower property says that *any* sequence of conditional expectations of a fixed quantity is one. [[lesson-no-arbitrage|The lesson on no-arbitrage]] shows that discounted prices must be martingales under a suitable probability measure, and this derivation is the reason.

## Worked example | Earnings, a signal, and a two-step price

**Updating on a signal.** Your prior is $\P(U)=0.55$ that earnings beat expectations. Supplier upgrades precede 60% of beats and 35% of misses. An upgrade $S$ arrives. Then

$$\P(S)=0.60(0.55)+0.35(0.45)=0.4875,\qquad \P(U\mid S)=\frac{0.33}{0.4875}=0.677.$$

The digital contract paying 100 was worth 55.0 to you before the signal and is worth 67.7 after it (ignoring interest). At 60 it goes from a bad purchase to a good one. Had no upgrade come, $\P(U\mid S^c)=0.22/0.5125=0.429$, and the value would be 42.9. Check the tower property: $0.4875(67.7)+0.5125(42.9)=55.0$.

**A two-step price.** A stock at 100 moves by a factor 1.1 with probability 0.55 or 0.9 with probability 0.45, twice, independently.

| Information | Value of $\E[S_2\mid\cdot]$ | Calculation |
|---|---|---|
| Nothing, $\F_0$ | 102.01 | $100\times1.01^2$ |
| First move up | 111.10 | $110\times1.01$ |
| First move down | 90.90 | $90\times1.01$ |
| Both moves | 121, 99 or 81 | known exactly |

Average the middle rows: $0.55(111.10)+0.45(90.90)=102.01$. Each move multiplies the expected value by $0.55(1.1)+0.45(0.9)=1.01$, so $\E[S_2\mid\F_1]=1.01\,S_1$. The raw price drifts upward and is not a martingale, but $S_n/1.01^n$ is.

## Experiment | Watch an expectation respond to information

:::fig tree-info

Try three things. Set $p$ so that $pu+(1-p)d=1$ and look at what happens to the expectations at each date. Then make $u$ and $d$ far apart while keeping the expected growth the same: the forecast at time 0 does not move, but the amount you learn on day one does. Finally, check that the probability-weighted average of the two day-one forecasts always equals the time-0 forecast.

:::fig lln

## Python | Conditional expectation by enumeration and by simulation

With finitely many outcomes we can hold the whole probability space in memory. That makes conditional expectation concrete: group outcomes by what is known, then average within groups.

```python The whole probability space, held in memory
import itertools
import pandas as pd

def tree(S0, u, d, p, n):
    """Every path of an n-step up/down tree with its probability and prices."""
    rows = []
    for path in itertools.product("ud", repeat=n):
        s, prob, prices = S0, 1.0, [S0]
        for move in path:
            s *= u if move == "u" else d
            prob *= p if move == "u" else 1 - p
            prices.append(s)
        rows.append(("".join(path), prob, *prices))
    return pd.DataFrame(rows, columns=["path", "prob"] + [f"S{i}" for i in range(n + 1)])

omega = tree(100, 1.1, 0.9, 0.55, 2)
omega
```

```python E[X | F_t]: group by what has been observed, then average
def cond_exp(space, X, t):
    """One value per outcome, constant on groups that look the same at time t."""
    known = space["path"].str[:t]
    num = (space[X] * space["prob"]).groupby(known).transform("sum")
    den = space["prob"].groupby(known).transform("sum")
    return num / den

for t in range(3):
    omega[f"E[S2|F{t}]"] = cond_exp(omega, "S2", t)
omega.round(3)
```

`transform` returns a value for every outcome, not one per group. That mirrors the mathematics: $\E[X\mid\F_t]$ is a function on $\Omega$ that is constant wherever your information cannot tell outcomes apart.

## Validation | Three checks before trusting it

A correct implementation has to satisfy properties that do not depend on how it was written.

```python Total probability, the tower property, and orthogonal errors
import numpy as np
big = tree(100, 1.07, 0.95, 0.52, 10)
P = big["prob"]

print("probabilities sum to", round(P.sum(), 12))

outer = cond_exp(big, "S10", 3)
big["inner"] = cond_exp(big, "S10", 7)
print("tower property holds:", np.allclose(cond_exp(big, "inner", 3), outer))

error = big["S10"] - big["inner"]
known = big["S7"]                       # something observable at time 7
print("E[error x known] =", round((error * known * P).sum(), 9))

exact = 100 * (0.52*1.07 + 0.48*0.95)**10
print("E[S10] enumerated", round((big["S10"]*P).sum(), 6), " closed form", round(exact, 6))
```

Notice what kind of evidence each line provides. The first catches lost or duplicated outcomes. The second and third test the definition of conditional expectation. The last compares two independent routes to the same number. You will use this pattern for every model that follows.

## Interpretation | What a price reveals and what it does not

If the digital contract trades at 60 and interest is negligible, the market is quoting 0.60. It is tempting to call that "the market's probability". It is a probability in the formal sense, but it mixes two things: beliefs about the outcome, and how much people will pay for money in that state of the world. Insurance against a crash trades above its actuarial value because the payment arrives when money is scarce. Keep the two apart from the beginning:

- $\P$, the **real-world measure**, describes how often things happen. Forecasting and risk management live here.
- $\Q$, the **pricing measure**, is implied by traded prices. Derivatives pricing lives here.

They agree on what is possible and disagree on the weights. Most serious mistakes in applied quantitative finance come from using one where the other belongs.

The tower property also has a practical reading. If a model's forecast of volatility, default or earnings drifts predictably as the date approaches, the model is wasting information it already has.

## Limits | Where this breaks

- **The probabilities are inputs.** Bayes' rule propagates your 60% and 35% exactly and says nothing about whether they are right. Estimates from a handful of events carry large errors.
- **The sample space is a choice.** An outcome you left out has probability zero forever, and no amount of updating brings it back. Negative oil prices in April 2020 were outside many models' $\Omega$.
- **Independence is convenient and often false.** Multiplying ten 2% default probabilities gives a comfortingly tiny number. If one recession drives all ten, the joint probability is larger by orders of magnitude.
- **Expected value ignores risk.** Two contracts with the same expectation and very different spreads are not equally attractive. The next lesson gives us the language for spread.

## Assessment

:::quiz probability
