---
title: Random walks and Markov chains
mins: 90
sum: Processes that forget how they arrived. Gambler's ruin, transition matrices, long-run behaviour, and credit ratings as a chain.
pre: probability, linear-algebra
out: Compute hitting probabilities and expected durations; Work with transition matrices and stationary distributions; Test whether data really have the Markov property
read: quantecon ~ The lectures on finite Markov chains. | mit1805 ~ The units on random variables, if sums of independent variables are not yet familiar.
---
## Problem | A fair game that ruins you

You trade with a capital of 10 units and risk 1 unit per trade. The odds are exactly fair. You will stop when you have doubled your money or lost it. The chance of doubling is one half. Against a market with unlimited capital, however, you never "win": if you keep playing a fair game with no upper limit, ruin is certain.

Now tilt the odds a little, to 49 against 51. Doubling 10 units has a probability of 40%. Doubling 100 units, still one unit at a time, has a probability of 1.8%. A small disadvantage repeated often becomes near certainty. This is why casinos exist and why trading costs matter.

Both results come from one idea: the future depends on where you are and not on how you got there.

## Mathematics | Walks, chains and matrices

A **random walk** is $S_n=S_0+X_1+\dots+X_n$ with independent, identically distributed steps. If $\E X_i=\mu$ and $\Var X_i=\sigma^2$, then $\E S_n=S_0+n\mu$ and $\Var S_n=n\sigma^2$.

:::def Markov property
A process has the Markov property if, given the present state, the future is independent of the past:
$$\P(X_{n+1}=j\mid X_n=i,X_{n-1},\dots,X_0)=\P(X_{n+1}=j\mid X_n=i)=:P_{ij}.$$
:::

The numbers $P_{ij}$ form the **transition matrix**. Each row sums to 1. If the row vector $\pi_n$ holds the probabilities of the states at time $n$, then
$$\pi_{n+1}=\pi_nP,\qquad\pi_n=\pi_0P^n.$$

:::def Stationary distribution, absorbing state
$\pi$ is stationary if $\pi P=\pi$: a left eigenvector with eigenvalue 1. A state is absorbing if $P_{ii}=1$. Default, in a rating model, is absorbing.
:::

If every state can be reached from every other, and the chain does not cycle, $\pi_n\to\pi$ from any starting point. The speed is governed by the second-largest eigenvalue: distances shrink like $|\lambda_2|^n$.

## Derivation | Ruin, duration and default

:::derive The gambler's ruin
-- Set up an equation by looking one step ahead
Let $u_k$ be the probability of reaching $N$ before 0, starting from $k$. With up probability $p$ and $q=1-p$,
$$u_k=p\,u_{k+1}+q\,u_{k-1},\qquad u_0=0,\ u_N=1.$$
-- Rewrite it with differences
$p(u_{k+1}-u_k)=q(u_k-u_{k-1})$, so each difference is $q/p$ times the previous one.
-- Add up a geometric series
$$u_k=\frac{1-(q/p)^k}{1-(q/p)^N}\quad(p\ne q),\qquad u_k=\frac kN\quad(p=q).$$
-- Let the target move away
For $p\le\tfrac12$ and $N\to\infty$, $u_k\to0$: ruin is certain. For $p>\tfrac12$ the chance of never being ruined is $1-(q/p)^k$. With an edge, survival depends exponentially on capital.
:::

:::derive How long does it take?
-- One step ahead again
In the fair case the expected duration $d_k$ satisfies $d_k=1+\tfrac12d_{k+1}+\tfrac12d_{k-1}$ with $d_0=d_N=0$.
-- Guess a quadratic
$d_k=k(N-k)$: check that $\tfrac12(k+1)(N-k-1)+\tfrac12(k-1)(N-k+1)=k(N-k)-1$. ✓
-- Read it
From $k=N/2$ it takes $N^2/4$ steps. Distance grows with the square root of time, so time grows with the square of distance.
:::

:::derive Cumulative default from one-year transitions
-- Put default in the last row
With an absorbing default state $D$, $(P^n)_{iD}$ is the probability of default within $n$ years.
-- Use the matrix power
One matrix of one-year probabilities gives every horizon, *if* the chain is Markov and does not change over time.
-- Find the hazard
The conditional probability of default in year $n$, given survival, is $\dfrac{(P^n)_{iD}-(P^{n-1})_{iD}}{1-(P^{n-1})_{iD}}$. For good ratings it rises with $n$: firms must first deteriorate. For poor ratings it falls: the survivors have improved.
:::

## Worked example | Three ratings

States: investment grade (I), speculative (S), default (D).

$$P=\begin{pmatrix}0.95&0.045&0.005\\0.10&0.82&0.08\\0&0&1\end{pmatrix}.$$

**Two years by hand, starting in I.** $(P^2)_{ID}=0.95(0.005)+0.045(0.08)+0.005(1)=0.00475+0.0036+0.005=1.335\%$. More than twice the one-year figure of 0.5%, because of the route through S.

**Ruin with a disadvantage.** For $p=0.49$, $q/p=1.0408$. From 10 to 20: $u=\dfrac{1-1.0408^{10}}{1-1.0408^{20}}=0.401$. From 100 to 200: $0.018$.

## Experiment | Capital, edge and ruin

:::fig ruin

Fix the edge and increase the capital. Then fix the capital and remove the edge. Which matters more?

## Python | Chains as matrices

```python Ratings over ten years
import numpy as np, matplotlib.pyplot as plt
P = np.array([[.95, .045, .005], [.10, .82, .08], [0, 0, 1]])
n = np.arange(0, 21)
pd_ = np.array([np.linalg.matrix_power(P, k)[:2, 2] for k in n])
hazard = np.diff(pd_, axis=0)/(1 - pd_[:-1])
print("two-year default from I:", pd_[2, 0].round(5))
print("ten-year default       :", pd_[10].round(3))
print("hazard, years 1, 5, 20 :", hazard[[0, 4, 19]].round(4).tolist())
plt.plot(n[1:], 100*hazard[:, 0], label="from investment grade"); plt.plot(n[1:], 100*hazard[:, 1], label="from speculative")
plt.legend(); plt.xlabel("year"); plt.title("Conditional default probability in each year, %");
```

The two hazard curves approach each other. Whatever the starting point, the survivors after a long time look the same. That is the chain forgetting its past.

```python A market with calm and turbulent months
import filtration as fl
r = fl.load("french_monthly").MktRF
s = (r.rolling(6).std() > r.rolling(6).std().median()).dropna().astype(int).values     # 1 = turbulent
C = np.zeros((2, 2))
for a, b in zip(s[:-1], s[1:]): C[a, b] += 1
Q = C/C.sum(1, keepdims=True)
lam, V = np.linalg.eig(Q.T); st = np.real(V[:, np.argmax(lam.real)]); st /= st.sum()
print("transition matrix\n", Q.round(3)); print("stationary", st.round(3), "  share in the data", s.mean().round(3))
print("average length of a turbulent spell:", round(1/(1 - Q[1, 1]), 1), "months")
```

## Validation | Is it really Markov?

```python Simulate the ruin formula, then test for memory
rng = np.random.default_rng(1)
def ruin_sim(k, N, p, paths=20000):
    x = np.full(paths, k); alive = np.ones(paths, bool); steps = np.zeros(paths)
    while alive.any():
        x[alive] += np.where(rng.random(alive.sum()) < p, 1, -1); steps[alive] += 1
        alive = (x > 0) & (x < N)
    return (x == N).mean(), steps.mean()
up, dur = ruin_sim(10, 20, .49); exact = (1 - (51/49)**10)/(1 - (51/49)**20)
print(f"P(double) simulated {up:.4f} +- {2*(up*(1-up)/20000)**.5:.4f}, formula {exact:.4f}")
print("fair-game duration from 10 of 20:", ruin_sim(10, 20, .5)[1].round(1), " formula", 10*10)

# in a Markov chain the chance of staying does not depend on how long the spell has lasted
age = np.zeros(len(s), int)
for i in range(1, len(s)): age[i] = age[i-1] + 1 if s[i] == s[i-1] else 0
stay = s[1:] == s[:-1]; young, old = stay[age[:-1] <= 1], stay[age[:-1] >= 5]
gap = old.mean() - young.mean(); se = (young.var()/len(young) + old.var()/len(old))**.5
print(f"P(stay): new spells {young.mean():.3f} (n={len(young)}), old spells {old.mean():.3f} (n={len(old)}), difference {gap:.3f}, z = {gap/se:.1f}")
```

In a Markov chain the last two probabilities would be equal, because the age of a spell is part of the past. They differ by about 2.6 standard errors. The six-month window creates memory: once every month in the window belongs to the same regime, a change takes time to show. A label computed from overlapping data is not a Markov state, however convenient that would be.

## Interpretation | Where this appears

- **Credit.** Rating agencies publish transition matrices. Capital models raise them to powers.
- **Position sizing.** Ruin probability falls exponentially with capital per unit of risk. Betting half as much squares the ruin probability in the formula $(q/p)^k$.
- **Trees.** The binomial model is a random walk in the logarithm of the price.

## Limits | When the past matters

- **Rating momentum.** Firms that were recently downgraded are more likely to be downgraded again. The real process has memory.
- **Changing conditions.** Transition matrices in a recession look nothing like the average. Condition on the economy or lose the clustering of defaults.
- **More states cost data.** An eight-state matrix has 56 free probabilities, many of them close to zero and hardly observed.

## Assessment

:::quiz random-walks

=== questions
?mc rw1 1 Markov property
Which process does *not* have the Markov property in the stated variable?
* The 20-day moving average of a random walk, viewed on its own
- A random walk
- The account balance of a gambler who bets a fixed fraction of it
- A credit rating with constant transition probabilities
> The next average depends on the price that drops out of the window, which the current average does not reveal.
?mc rw2 1 gambler's ruin
A player with a tiny disadvantage wants the best chance of doubling a fixed sum. She should
* stake it all at once
- place many small bets, to let luck average out
- place medium bets until ahead
- the size of the bets does not matter
> With $p<\tfrac12$ the law of large numbers works against her. One bold bet wins with probability $p\approx\tfrac12$. Many small ones win with probability close to zero.
?mc rw3 1 stationary distributions
A two-state chain leaves state A with probability 0.1 and state B with probability 0.3. What share of time does it spend in A in the long run?
* 75%
- 25%
- 90%
- 50%
> Flows must balance: $0.1\pi_A=0.3\pi_B$, so $\pi_A=0.75$.
?num rw4 transition matrices | 0.9*0.02+0.08*0.15+0.02 | 0.0005
From grade A the one-year probabilities are 0.90 to A, 0.08 to B and 0.02 to default. From B the one-year default probability is 0.15. What is the two-year default probability from A?
> $0.90(0.02)+0.08(0.15)+0.02=0.05$.
?num rw5 gambler's ruin | (1-(0.45/0.55)**5)/(1-(0.45/0.55)**10) | 0.002
You win each round with probability 0.55. Starting with 5 units, what is the probability of reaching 10 before 0?
> $q/p=0.8182$. $\dfrac{1-0.8182^5}{1-0.8182^{10}}=0.732$.
?expr rw6 hitting times | k,N | k*(N-k)
In a fair game, starting from $k$, what is the expected number of steps until you hit 0 or $N$?
> $d_k=k(N-k)$ solves $d_k=1+\tfrac12(d_{k+1}+d_{k-1})$ with zero boundary values.
?code rw7 3 Markov chains | Expected time to default by linear algebra
Write `time_to_absorption(P)`: `P` is a transition matrix whose *last* state is absorbing. Return the expected number of steps to absorption from each other state. Use a linear system and not a simulation.
```starter
import numpy as np

def time_to_absorption(P):
    P = np.asarray(P, float)
    # your code here
    ...
```
```tests
import numpy as np
def test_one_state():
    "One live state with default probability 0.2 lasts 5 steps on average"
    assert np.allclose(time_to_absorption([[.8, .2], [0, 1]]), [5])
def test_equation():
    "Satisfies t = 1 + Q t"
    P = np.array([[.95,.045,.005],[.10,.82,.08],[0,0,1]]); t = np.asarray(time_to_absorption(P)); assert t.shape == (2,); assert np.allclose(t, 1 + P[:2,:2] @ t)
def test_simulation():
    "Agrees with simulation"
    P = np.array([[.7,.2,.1],[.3,.4,.3],[0,0,1]]); t = time_to_absorption(P); rng = np.random.default_rng(0); T = []
    for _ in range(4000):
        s = n = 0
        while s != 2: s = rng.choice(3, p=P[s]); n += 1
        T.append(n)
    assert abs(np.mean(T) - t[0]) < 4*np.std(T)/4000**.5
```
```sol
import numpy as np

def time_to_absorption(P):
    P = np.asarray(P, float); Q = P[:-1, :-1]
    return np.linalg.solve(np.eye(len(Q)) - Q, np.ones(len(Q)))
```
! One step ahead: $t_i=1+\sum_jQ_{ij}t_j$, where $Q$ holds the transitions among live states.
?open rw8 model risk
A bank computes a ten-year default probability by raising a one-year transition matrix, averaged over twenty years, to the tenth power. Criticise the method and propose how to test it.
* Questions time-homogeneity: transitions depend on the economic cycle
* Questions the Markov assumption, for example downgrade momentum
* Notes the estimation error of rare transitions
* Proposes comparing predicted with observed cumulative default rates by cohort
* Explains the effect on portfolios: defaults cluster, so averages understate tail losses
> The power assumes that every year is an average year and that only the present rating matters. Both fail: recessions raise all default probabilities together, and recently downgraded firms fare worse than others in their class. The probability of moving directly from the top grade to default rests on a handful of events, perhaps none. Test it by forming cohorts by rating and year, following them for ten years, and comparing realised cumulative default rates with $P^{10}$, with confidence bands. Then estimate separate matrices for expansions and recessions. For a single loan the average may be adequate, and for a portfolio the clustering matters more than the average.
?card
Gambler's ruin: probability of reaching $N$ before 0 from $k$.
> $\dfrac{1-(q/p)^k}{1-(q/p)^N}$, and $k/N$ in the fair case.
?card
How do you find a stationary distribution?
> Solve $\pi P=\pi$ with $\sum\pi_i=1$: a left eigenvector for eigenvalue 1.
?card
What does "Markov" mean, in one sentence?
> Given the present state, the future does not depend on the past.
?recall Derive the ruin probability
From memory: derive the probability of reaching $N$ before 0 from $k$ with up probability $p$. Treat the fair case separately and interpret the limit $N\to\infty$.
* Conditions on the first step to get the recurrence with boundary values
* Turns it into a geometric relation between differences
* Sums to the closed form and handles $p=\tfrac12$
* Interprets the limit for $p\le\tfrac12$ and $p>\tfrac12$
> $u_k=pu_{k+1}+qu_{k-1}$ gives $u_{k+1}-u_k=(q/p)(u_k-u_{k-1})$. Summing and using $u_0=0,u_N=1$ gives $u_k=\frac{1-(q/p)^k}{1-(q/p)^N}$, or $k/N$ if $p=q$. As $N\to\infty$ the probability of never being ruined is 0 for $p\le\tfrac12$ and $1-(q/p)^k$ otherwise.
