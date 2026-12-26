---
title: Finite differences for the pricing equation
mins: 100
sum: Turn a partial differential equation into a table. Explicit, implicit and Crank-Nicolson schemes, why some explode, and how to price early exercise and barriers.
pre: black-scholes, numerical, linear-algebra
out: Discretise the Black-Scholes equation and solve the resulting system; Derive the stability limit of the explicit scheme; Recognise and cure Crank-Nicolson oscillations
read: fmnm ~ The notebooks on the Black-Scholes PDE and on SOR. | grzelak ~ For comparison with Fourier pricing on the same contracts.
---
## Problem | A scheme that is right and explodes

The Black-Scholes equation says how the value of *any* claim on the stock evolves. A formula exists for a few claims. For the rest you can put the equation on a grid: prices along one side, dates along the other, start from the known payoff at expiry and step backwards.

Write the obvious scheme, refine the price grid to improve accuracy, and the answer becomes $10^{40}$. Nothing is wrong with the formula or with the code. The scheme is **unstable**: it amplifies rounding errors at every step. Understanding why is the central idea in the numerical solution of differential equations.

## Mathematics | From derivatives to differences

With $x=\ln S$ and time to maturity $\tau=T-t$, the equation has constant coefficients:

$$V_\tau=\tfrac12\sigma^2V_{xx}+\nu V_x-rV,\qquad\nu=r-q-\tfrac12\sigma^2.$$

On a grid $x_j=x_0+j\Delta x$, $\tau_n=n\Delta\tau$, replace

$$V_{xx}\approx\frac{V_{j+1}-2V_j+V_{j-1}}{\Delta x^2},\qquad V_x\approx\frac{V_{j+1}-V_{j-1}}{2\Delta x}.$$

Both errors are of order $\Delta x^2$. The right-hand side becomes $(AV)_j=lV_{j-1}+dV_j+uV_{j+1}$ with

$$l,u=\frac{\sigma^2}{2\Delta x^2}\mp\frac{\nu}{2\Delta x},\qquad d=-\frac{\sigma^2}{\Delta x^2}-r.$$

:::def The theta scheme
$$\big(I-\theta\Delta\tau A\big)V^{n+1}=\big(I+(1-\theta)\Delta\tau A\big)V^n.$$
$\theta=0$ is **explicit**, $\theta=1$ **implicit**, $\theta=\tfrac12$ **Crank-Nicolson**.
:::

The explicit scheme needs no linear system. The other two solve a **tridiagonal** system at every step, which costs only about $8m$ operations for $m$ points.

:::thm Lax equivalence
For a well-posed linear problem and a consistent scheme, **convergence is equivalent to stability**.
:::

## Derivation | Stability, step by step

:::derive When does the explicit scheme explode?
-- Follow one wave
Ignore drift and rate. Let the error be $e^{ikj\Delta x}$. The scheme multiplies it by
$$G=1-2\lambda(1-\cos k\Delta x),\qquad\lambda=\frac{\sigma^2\Delta\tau}{2\Delta x^2}.$$
-- Find the worst wave
$\cos=-1$: the error alternates in sign from point to point. Then $G=1-4\lambda$.
-- Demand $|G|\le1$
$$\lambda\le\tfrac12\quad\Longleftrightarrow\quad\Delta\tau\le\frac{\Delta x^2}{\sigma^2}.$$
-- Feel the cost
Halve $\Delta x$ and you must take four times as many time steps. With $\sigma=40\%$ and $\Delta x=0.01$, one year needs 1,600 steps.
-- See the tree inside
The explicit step is $V_j^{n+1}=\lambda V_{j-1}+(1-2\lambda)V_j+\lambda V_{j+1}$. For $\lambda\le\tfrac12$ the weights are probabilities: this is a trinomial tree. Instability means negative probabilities.
:::

:::derive The implicit schemes
-- Implicit
$G=\dfrac{1}{1+2\lambda(1-\cos k\Delta x)}\le1$ always. Unconditionally stable, first order in time.
-- Crank-Nicolson
$G=\dfrac{1-\lambda(1-\cos)}{1+\lambda(1-\cos)}$, so $|G|\le1$ always. Second order in time.
-- Look at the worst wave again
For large $\lambda$, Crank-Nicolson has $G\to-1$. The alternating error is not amplified, but it does not fade either. It flips sign at every step. A kink in the payoff contains exactly this wave, so prices near the strike wobble, and gamma wobbles violently.
-- Cure it
Start with two (or four) small **implicit** steps, which wipe out the high frequencies, and continue with Crank-Nicolson. This is Rannacher smoothing. Second-order accuracy is kept.
:::

:::derive Solving a tridiagonal system
-- Eliminate downwards
For $a_iv_{i-1}+b_iv_i+c_iv_{i+1}=f_i$, replace $b_i\leftarrow b_i-\frac{a_i}{b_{i-1}}c_{i-1}$ and $f_i\leftarrow f_i-\frac{a_i}{b_{i-1}}f_{i-1}$.
-- Substitute upwards
$v_m=f_m/b_m$, then $v_i=(f_i-c_iv_{i+1})/b_i$. This is Gaussian elimination that skips the zeros, known as the Thomas algorithm.
:::

## Worked example | One explicit step by hand

Let $\sigma=20\%$, $r=0$, $\Delta x=0.1$, $\Delta\tau=0.05$. Then $\frac{\sigma^2}{2\Delta x^2}=2$ and $\nu=-0.02$, so $\nu/(2\Delta x)=-0.1$. This gives $l=2.1$, $d=-4$, $u=1.9$.

Near the strike 100 of a call, at $x=\ln 90.48,\ \ln100,\ \ln110.52$ the payoff is $0,\,0,\,10.52$. One step:
$$V_j=0+0.05\,(2.1\times0-4\times0+1.9\times10.52)=0.999.$$
The exact value for $\tau=0.05$ is 1.784. Two steps later the grid catches up, but a grid this coarse is only for learning. Stability: $\Delta x^2/\sigma^2=0.25>0.05$, so the scheme is stable.

## Experiment | Cross the stability line

:::fig fd-stability

Increase the time step slowly past the limit. The explosion starts at the strike, where the kink supplies the fastest wave.

## Python | One function, three schemes

```python The theta scheme
import numpy as np, matplotlib.pyplot as plt
from scipy.linalg import solve_banded
import filtration as fl
def fd(S, K, T, r, sig, m, n, theta, kind="call", q=0.0, smooth=0, american=False, full=False):
    L = 5*sig*np.sqrt(T); x = np.linspace(np.log(S)-L, np.log(S)+L, 2*(m//2)+1); dx = x[1]-x[0]; s = np.exp(x); w = 1 if kind == "call" else -1
    nu = r - q - sig**2/2; l, d, u = sig**2/2/dx**2 - nu/2/dx, -sig**2/dx**2 - r, sig**2/2/dx**2 + nu/2/dx
    pay = np.maximum(w*(s-K), 0); v = pay.copy(); tau = 0.
    steps = [(T/n/2, 1.0)]*(2*smooth) + [(T/n, theta)]*(n - smooth)            # Rannacher: half steps, implicit
    for dt, th in steps:
        tau += dt; rhs = v.copy(); rhs[1:-1] += (1-th)*dt*(l*v[:-2] + d*v[1:-1] + u*v[2:])
        edge = np.maximum(w*(s[[0,-1]]*np.exp(-q*tau) - K*np.exp(-r*tau)), 0); rhs[0], rhs[-1] = edge
        if th == 0: v = rhs
        else:
            ab = np.zeros((3, len(x))); ab[0, 2:] = -th*dt*u; ab[1] = 1 - th*dt*d; ab[2, :-2] = -th*dt*l; ab[1, 0] = ab[1, -1] = 1
            v = solve_banded((1, 1), ab, rhs)
        if american: v = np.maximum(v, pay)
    return (s, v) if full else float(v[len(x)//2])
A = (100, 100, 1, .05, .2); ex = fl.bs_price(*A)
print("explicit, 100 points: limit on steps is", int(np.ceil(.2**2*1/(2*5*.2/100)**2)))
for n in (90, 110, 400): print(f"  n={n:4d}  price {fd(*A, 100, n, 0):.6g}")
for name, th, sm in (("implicit", 1, 0), ("Crank-Nicolson", .5, 0), ("CN, smoothed", .5, 2)):
    print(f"{name:15s}", *[f"{fd(*A, m, m//4, th, smooth=sm)-ex:10.2e}" for m in (100, 200, 400, 800)])
```

```python Crank-Nicolson's hidden wobble
fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.3), sharey=True)
for a, sm, t in ((ax[0], 0, "Crank-Nicolson"), (ax[1], 2, "with two smoothing steps")):
    s, v = fd(100, 100, .1, .05, .2, 1200, 12, .5, smooth=sm, full=True)
    d = np.gradient(v, s); g = np.gradient(d, s); k = (s > 90) & (s < 111)
    a.plot(s[k], g[k]); a.plot(s[k], fl.bs_greeks(s[k], 100, .1, .05, .2)["gamma"], "k--", lw=1); a.set_title("Gamma: " + t)
```

The *price* from the left-hand run looks fine. Its second derivative does not. Always plot the Greeks of a numerical method.

## Validation | Order, bounds and a second method

```python Measured order in each direction, and an American option
fine = fd(*A, 3200, 1600, .5, smooth=2)
ez = [fd(*A, m, 1600, .5, smooth=2) - ex for m in (50, 100, 200)]
et = [fd(*A, 1600, n, .5, smooth=2) - fd(*A, 1600, 3200, .5, smooth=2) for n in (8, 16, 32)]
ei = [fd(*A, 1600, n, 1.0) - fd(*A, 1600, 6400, 1.0) for n in (8, 16, 32)]
o = lambda e: np.log2(np.abs(np.array(e[:-1])/np.array(e[1:]))).round(2)
print("order in space", o(ez), "  in time, smoothed CN", o(et), "  in time, implicit", o(ei))
am = fd(100, 105, 1, .05, .25, 800, 800, .5, "put", smooth=2, american=True)
print("American put:", round(am, 4), "  tree:", round(fl.crr_price(100, 105, 1, .05, .25, 4000, "put", True), 4))
c, p = fd(100, 95, 1, .05, .2, 800, 200, .5, smooth=2), fd(100, 95, 1, .05, .2, 800, 200, .5, "put", smooth=2)
print("parity gap", c - p - 100 + 95*np.exp(-.05))
```

## Interpretation | When to use a grid

- **One or two factors, early exercise, barriers:** finite differences are hard to beat. One run gives values and Greeks for every starting price.
- **Three factors:** possible, with splitting methods.
- **More, or strongly path-dependent:** simulation.

A grid gives the whole function $V(S,t)$. That makes it a natural tool for risk reports.

## Limits | Details that decide success

- **Boundaries.** Too close, and the edge pollutes the centre. Five standard deviations is a good start. Barriers *are* boundaries, and must lie exactly on the grid.
- **Projection for American options** is only first-order in time. Better methods solve the constraint together with the step.
- **Drift against diffusion.** If $|\nu|\Delta x>\sigma^2$, a weight becomes negative and oscillations return. Low volatility with high rates is the dangerous corner.

## Assessment

:::quiz finite-difference

=== questions
?mc fd1 1 stability
An explicit scheme is stable. You double the number of price points and leave the time steps unchanged. What may happen?
* It can become unstable, because the largest allowed time step falls by a factor of four
- It becomes more accurate, because the grid is finer
- It becomes stable for larger volatility
- Nothing, because stability depends only on time steps
> $\Delta\tau\le\Delta x^2/\sigma^2$.
?mc fd2 1 Crank-Nicolson
Gamma computed from a Crank-Nicolson grid shows spikes near the strike, although the price is accurate. The best remedy is to
* begin with a few implicit steps
- switch to the explicit scheme
- use more price points only
- average gamma over neighbouring points
> The fastest wave is multiplied by nearly $-1$ at each Crank-Nicolson step. Implicit steps remove it. More price points alone make $\lambda$ larger, and the wobble worse.
?mc fd3 1 convergence
According to the Lax theorem, a consistent scheme for a well-posed linear problem converges if and only if it is
* stable
- implicit
- second order
- monotone
> Consistency makes local errors small. Stability keeps them from growing.
?num fd4 stability | 0.3**2*1/0.02**2 | 1
What is the minimum number of time steps for one year in the explicit scheme with $\sigma=30\%$ and $\Delta x=0.02$?
> $\Delta\tau\le\Delta x^2/\sigma^2=0.00444$, so $1/0.00444=225$.
?num fd5 amplification | 1-4*0.6 | 0.01
In the explicit scheme with $\lambda=0.6$, by what factor is the fastest wave multiplied at each step?
> $G=1-4\lambda=-1.4$. After 50 steps it has grown by $1.4^{50}\approx2\times10^7$.
?expr fd6 amplification | L | (1-2*L)/(1+2*L)
Give the Crank-Nicolson amplification factor of the fastest wave ($\cos=-1$) in terms of $L=\lambda=\frac{\sigma^2\Delta\tau}{2\Delta x^2}$.
> Insert $1-\cos=2$ into $\frac{1-\lambda(1-\cos)}{1+\lambda(1-\cos)}$. It tends to $-1$ for large $L$.
?code fd7 3 tridiagonal systems | The Thomas algorithm
Write `thomas(a, b, c, f)` for $a_iv_{i-1}+b_iv_i+c_iv_{i+1}=f_i$. All arguments have length $m$; `a[0]` and `c[-1]` are ignored. Do not modify the inputs and do not call a library solver.
```starter
import numpy as np

def thomas(a, b, c, f):
    # your code here
    ...
```
```tests
import numpy as np
def dense(a, b, c): return np.diag(b) + np.diag(a[1:], -1) + np.diag(c[:-1], 1)
def test_random():
    "Solves random diagonally dominant systems"
    rng = np.random.default_rng(0)
    for m in (2, 5, 60):
        a, c, f = rng.uniform(-1, 1, (3, m)); b = 2.5 + rng.random(m); v = thomas(a, b, c, f); assert np.allclose(dense(a, b, c) @ v, f), f"size {m}"
def test_inputs():
    "The inputs are unchanged"
    a, b, c, f = np.ones(4)*.1, np.ones(4)*2., np.ones(4)*.1, np.arange(4.); z = [x.copy() for x in (a, b, c, f)]; thomas(a, b, c, f); assert all((x == y).all() for x, y in zip((a, b, c, f), z)), "an input was modified"
def test_no_library():
    "No library solver"
    assert "solve" not in SOURCE and "inv(" not in SOURCE
```
```sol
import numpy as np

def thomas(a, b, c, f):
    m = len(b); b, f = np.array(b, float), np.array(f, float)      # copies
    for i in range(1, m):
        w = a[i] / b[i - 1]
        b[i] -= w * c[i - 1]
        f[i] -= w * f[i - 1]
    v = np.empty(m); v[-1] = f[-1] / b[-1]
    for i in range(m - 2, -1, -1):
        v[i] = (f[i] - c[i] * v[i + 1]) / b[i]
    return v
```
! Work down removing the lower diagonal, then up. Copy `b` and `f` first.
?open fd8 method review
A colleague prices a daily-monitored knock-out option with Crank-Nicolson, 200 price points and one time step per day. The price looks plausible. Name the numerical risks and the tests you would ask for.
* The barrier must coincide with a grid point, or the error is first-order
* Each monitoring date creates a new discontinuity, so smoothing is needed after each date
* Asks for a convergence table in both directions
* Compares with simulation or the continuous-barrier formula with a correction
* Examines Greeks near the barrier
> Every monitoring date sets the value to zero beyond the barrier and creates a fresh jump. Crank-Nicolson then produces undamped oscillations each day, and one step per day gives them no chance to decay. Put the barrier halfway between or exactly on grid points consistently, take a few small implicit steps after each date, and use several steps per day. Ask for prices with 200, 400 and 800 points and with 1, 2 and 4 steps, which should differ in a regular pattern. Compare with Monte Carlo on the same dates. Finally plot delta and gamma near the barrier: this is where the desk will hedge and where a wobbling grid does harm.
?card
Stability limit of the explicit scheme in log-price.
> $\Delta\tau\le\Delta x^2/\sigma^2$, equivalent to non-negative weights.
?card
Why do Crank-Nicolson prices wobble near a kink, and what is the cure?
> The fastest wave is multiplied by about $-1$ per step and does not decay. Start with a few implicit steps (Rannacher).
?card
Orders in time and space of the three standard schemes?
> Space: 2 for all. Time: explicit 1, implicit 1, Crank-Nicolson 2.
?recall Derive the stability limit
From memory: use a wave $e^{ikj\Delta x}$ to derive the stability condition of the explicit scheme and connect it to probabilities.
* Inserts the wave and finds the amplification factor
* Identifies the worst case, an alternating wave
* Solves $|1-4\lambda|\le1$
* Notes that the weights $\lambda,1-2\lambda,\lambda$ are then non-negative
> The step multiplies the wave by $G=1-2\lambda(1-\cos k\Delta x)$ with $\lambda=\sigma^2\Delta\tau/2\Delta x^2$. The worst case is $\cos=-1$ and $G=1-4\lambda$. $|G|\le1$ needs $\lambda\le\tfrac12$, so $\Delta\tau\le\Delta x^2/\sigma^2$. Exactly then the middle weight $1-2\lambda$ is non-negative and the scheme is an average over a trinomial tree.
