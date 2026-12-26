---
title: Pricing with characteristic functions
mins: 100
sum: Many models have no density in closed form but a simple Fourier transform. How to turn it into prices, fast enough for calibration.
pre: black-scholes, integration
out: Define and use characteristic functions; Derive the COS method and the single-integral formula; Validate a transform pricer against known cases
read: grzelak ~ The lectures on the COS method, by one of the community that developed it. | fmnm ~ The notebook on Fourier inversion. | cos ~ The original COS paper.
---
## Problem | The density you cannot write down

Add random jumps to a stock price, or let its volatility wander. The distribution of the final price then has no simple formula. An integral of payoff times density is of no use without the density.

But another object *is* simple for these models: the **characteristic function**, the average of $e^{iuX}$. For independent sums it is just a product. It contains exactly the same information as the density. If we can price from it directly, a whole family of models opens up, and each price costs microseconds and not seconds. This matters because calibration needs thousands of prices.

## Mathematics | A fingerprint of a distribution

:::def Characteristic function
$$\phi_X(u)=\E\big[e^{iuX}\big]=\int e^{iux}f(x)\,\dd x,\qquad u\in\R.$$
It always exists, $\phi(0)=1$, $|\phi(u)|\le1$, and it determines the distribution uniquely.
:::

Three properties do the work.

- **Sums become products.** For independent $X,Y$: $\phi_{X+Y}=\phi_X\phi_Y$.
- **Moments are derivatives.** $\E[X^k]=i^{-k}\phi^{(k)}(0)$. The **cumulants** $c_k$ are the derivatives of $\ln\phi$.
- **Inversion.** $f(x)=\dfrac1{2\pi}\displaystyle\int e^{-iux}\phi(u)\,\dd u$.

| Model for $\ln(S_T/S_0)$ | $\ln\phi(u)/T$ |
|---|---|
| Black-Scholes | $iu(r-\tfrac12\sigma^2)-\tfrac12\sigma^2u^2$ |
| Merton jumps | the line above, $+\lambda\big(e^{iu m-\frac12s^2u^2}-1\big)-iu\lambda k$ with $k=e^{m+s^2/2}-1$ |
| Heston | closed form with complex logarithms |

The last term in Merton's line keeps the discounted stock a martingale: jumps with a positive average must be paid for by a lower drift. The test is $\phi(-i)=\E[S_T/S_0]=e^{rT}$.

## Derivation | From $\phi$ to prices

:::derive The COS method
-- Expand the density in cosines
On an interval $[a,b]$ that contains nearly all the mass,
$$f(x)=\sideset{}{'}\sum_{k=0}^\infty A_k\cos\Big(k\pi\frac{x-a}{b-a}\Big),\qquad A_k=\frac2{b-a}\int_a^bf(x)\cos\Big(k\pi\frac{x-a}{b-a}\Big)\dd x.$$
The prime means that the first term is halved.
-- Recognise the characteristic function
A cosine is the real part of a complex exponential. Extending the integral to the whole line costs almost nothing:
$$A_k\approx\frac2{b-a}\operatorname{Re}\Big\{\phi\Big(\frac{k\pi}{b-a}\Big)e^{-ik\pi a/(b-a)}\Big\}.$$
-- Insert it into the price
$V=e^{-rT}\int g(x)f(x)\,\dd x$. Exchange sum and integral:
$$V\approx e^{-rT}\sideset{}{'}\sum_{k=0}^{N-1}\operatorname{Re}\Big\{\phi\Big(\frac{k\pi}{b-a}\Big)e^{-ik\pi a/(b-a)}\Big\}\,V_k,$$
where $V_k=\frac2{b-a}\int_a^bg(x)\cos(\dots)\dd x$ depends only on the payoff.
-- Do the payoff integral once
For puts and calls $V_k$ is elementary. The model enters only through $\phi$. New model, one new line.
-- Understand the speed
For a smooth density the $A_k$ fall faster than any power of $k$. 64 to 128 terms usually give ten digits.
:::

:::derive One integral for any strike
-- Start from the forward and the log-moneyness
With $F$ the forward, $k=\ln(F/K)$ and $\phi$ the characteristic function of $\ln(S_T/F)$, Lewis (2001) shows
$$C=e^{-rT}\Big(F-\frac{\sqrt{FK}}\pi\int_0^\infty\operatorname{Re}\big[e^{iuk}\phi(u-\tfrac i2)\big]\frac{\dd u}{u^2+\frac14}\Big).$$
-- Say why it is convenient
One integral, no damping parameter to choose, and the same $\phi$ values for every strike. The library function `fl.heston_call` uses it.
:::

## Worked example | Jumps by hand

A stock has diffusion volatility 15%. On average it jumps 0.5 times a year, with log-jumps of mean $-10\%$ and standard deviation $15\%$.

- Average relative jump: $k=e^{-0.10+0.01125}-1=-8.49\%$. The drift must be raised by $0.5\times8.49\%=4.25\%$ to compensate.
- Total variance per year: $0.15^2+0.5(0.10^2+0.15^2)=0.0225+0.01625=0.03875$, so total volatility is 19.7%.
- Third cumulant: $\lambda(m^3+3ms^2)=0.5(-0.001-0.00675)=-0.003875$. Skewness over one year is $-0.003875/0.03875^{1.5}=-0.51$.
- Over a *week* the skewness is $\sqrt{52}$ times larger, $-3.7$. Jumps make short-dated smiles steep. A diffusion cannot do that.

## Experiment | How many terms?

:::fig cos-terms

Shorten the maturity. The density becomes a spike, and more waves are needed to draw it.

## Python | One pricer, several models

```python The COS method for puts and calls
import numpy as np, matplotlib.pyplot as plt
import filtration as fl
def cf_bs(u, T, r, sig): return np.exp(T*(1j*u*(r - sig**2/2) - sig**2*u**2/2))
def cf_merton(u, T, r, sig, lam, m, s):
    k = np.exp(m + s*s/2) - 1
    return cf_bs(u, T, r, sig)*np.exp(T*lam*(np.exp(1j*u*m - s*s*u*u/2) - 1 - 1j*u*k))
def cos_price(cf, S, K, T, r, c1, c2, c4=0., N=128, L=10, kind="call"):
    """cf: characteristic function of ln(S_T/S). c1, c2, c4: its cumulants, used to choose the interval."""
    K = np.atleast_1d(np.asarray(K, float)); w = L*np.sqrt(c2 + np.sqrt(c4)); a, b = c1 - w, c1 + w
    k = np.arange(N); om = k*np.pi/(b - a); x0 = np.log(K/S)                       # payoff kink in log-return
    c, d = np.full_like(x0, a), np.clip(x0, a, b)                                   # a put pays on [a, x0]
    chi = lambda y: (np.cos(np.outer(y-a, om))*np.exp(y)[:, None] + om*np.sin(np.outer(y-a, om))*np.exp(y)[:, None])/(1 + om**2)
    psi = lambda y: np.where(k == 0, (y-a)[:, None], np.sin(np.outer(y-a, om))/np.where(k == 0, 1, om))
    Vk = 2/(b-a)*(K[:, None]*(psi(d) - psi(c)) - S*(chi(d) - chi(c)))
    A = np.real(cf(om)*np.exp(-1j*om*a)); A[0] *= .5
    put = np.exp(-r*T)*(Vk*A).sum(1)
    return put if kind == "put" else put + S - K*np.exp(-r*T)                       # calls by parity: more stable
S, T, r, sig = 100., .5, .03, .2; K = np.array([80, 100, 120.])
for N in (16, 32, 64, 128):
    e = cos_price(lambda u: cf_bs(u, T, r, sig), S, K, T, r, (r-sig**2/2)*T, sig**2*T, N=N) - fl.bs_price(S, K, T, r, sig)
    print(f"N={N:4d}  largest error {np.abs(e).max():.1e}")
```

```python What jumps do to the smile
p = dict(sig=.15, lam=.5, m=-.10, s=.15)
def merton_cum(T, r, sig, lam, m, s): k = np.exp(m+s*s/2)-1; return T*(r - sig**2/2 - lam*k + lam*m), T*(sig**2 + lam*(m*m+s*s)), T*lam*(m**4 + 6*m*m*s*s + 3*s**4)
for T_ in (1/12, .5, 2):
    F = 100*np.exp(r*T_); ks = F*np.exp(np.linspace(-1.6, 1.1, 25)*.2*np.sqrt(T_))
    c = cos_price(lambda u: cf_merton(u, T_, r, **p), 100., ks, T_, r, *merton_cum(T_, r, **p), N=1024)
    iv = [fl.implied_vol(x if k > F else x - 100 + k*np.exp(-r*T_), 100, k, T_, r, "call" if k > F else "put") for x, k in zip(c, ks)]
    plt.plot(ks/F, 100*np.array(iv), label=f"{T_:.2g} years")
plt.legend(); plt.title("Implied volatility in Merton's jump model, %"); plt.xlabel("strike / forward");
```

## Validation | Four tests for a transform pricer

```python Martingale, series, simulation, limits
from math import factorial
T = .5; cum = merton_cum(T, r, **p); cf = lambda u: cf_merton(u, T, r, **p)
print("1 martingale: phi(-i) exp(-rT) =", np.real(cf(np.array([-1j]))[0]*np.exp(-r*T)).round(12))
def merton_series(K, T, r, sig, lam, m, s, n=60):                                    # independent derivation: condition on the number of jumps
    k = np.exp(m+s*s/2)-1; out = 0
    for j in range(n):
        v = np.sqrt(sig**2 + j*s*s/T); rj = r - lam*k + j*(m+s*s/2)/T
        out += np.exp(-lam*T)*(lam*T)**j/factorial(j)*np.exp((rj-r)*T)*fl.bs_price(100, K, T, rj, v)
    return out
cp = cos_price(cf, 100., K, T, r, *cum, N=512)
print("2 series agrees to", np.abs(cp - merton_series(K, T, r, **p)).max())
rng = np.random.default_rng(0); n = 400_000; J = rng.poisson(p["lam"]*T, n)
X = cum[0] - T*p["lam"]*p["m"] + p["sig"]*T**.5*rng.standard_normal(n) + p["m"]*J + p["s"]*np.sqrt(J)*rng.standard_normal(n)
y = np.exp(-r*T)*np.maximum(100*np.exp(X) - 100, 0); print(f"3 simulation {y.mean():.4f} +- {2*y.std()/n**.5:.4f}, COS {cp[1]:.4f}")
z = cos_price(lambda u: cf_merton(u, T, r, .2, 0., -.1, .15), 100., K, T, r, (r-.02)*T, .04*T); print("4 no jumps:", np.abs(z - fl.bs_price(100, K, T, r, .2)).max())
```

## Interpretation | Why this method changed practice

- **Speed changes what is possible.** A Heston smile with twenty strikes costs one evaluation of $\phi$ per term. Calibration in a fraction of a second becomes normal.
- **Separation of roles.** Model in $\phi$, contract in $V_k$. Test each alone.
- **Cumulants tell a story.** The third says skew, the fourth says curvature of the smile, and both fade with maturity when increments are independent.

## Limits | Where it needs care

- **Truncation range.** Too narrow loses tail mass, and too wide needs more terms. Cumulants are a guide and not a guarantee, especially for heavy tails.
- **Complex logarithms** can jump between branches. The Heston formula has a safe form, and an unsafe one that was printed in many places.
- **Path dependence.** Barriers and Asians need extensions. The basic method prices European payoffs.

## Assessment

:::quiz fourier-pricing

=== questions
?mc fp1 1 characteristic functions
Why are characteristic functions convenient for processes with independent increments?
* The function of a sum is the product of the functions of its parts
- They are always real
- They exist only for processes with jumps
- They give the density without any integration
> $\E e^{iu(X+Y)}=\E e^{iuX}\,\E e^{iuY}$ for independent variables.
?mc fp2 1 martingale test
A characteristic function of $\ln(S_T/S_0)$ under $\Q$ gives $\phi(-i)=1.08$ for $T=1$ and $r=3\%$. What does this show?
* The drift is wrong, because the discounted stock is not a martingale
- The model has positive skewness
- The model is correct, because $\phi(-i)>1$
- The interval for the COS method is too narrow
> $\phi(-i)=\E[S_T/S_0]$ must equal $e^{0.03}=1.030$.
?mc fp3 1 jumps and smiles
In Merton's model the smile becomes flatter with maturity because
* skewness and excess kurtosis of sums of independent increments fade with time
- jumps become rarer over long periods
- the diffusion part grows faster than the jumps
- volatility reverts to its mean
> Skewness falls like $1/\sqrt T$ and kurtosis like $1/T$: the central limit theorem at work.
?num fp4 jump variance | sqrt(0.2**2 + 1*(0.05**2+0.1**2)) | 0.0005
Diffusion volatility is 20%. Jumps arrive once a year on average, with log-size mean −5% and standard deviation 10%. What is the total annual volatility?
> $\sqrt{0.04+1(0.0025+0.01)}=\sqrt{0.0525}=0.2291$.
?num fp5 cumulants | -0.6/2 | 0.002
The one-year skewness of a model with independent increments is −0.6. What is the four-year skewness?
> It scales like $1/\sqrt T$: $-0.6/2=-0.3$.
?expr fp6 compensation | m,s | exp(m+s^2/2)-1
Log-jumps are normal with mean $m$ and standard deviation $s$. What is the expected relative jump of the price?
> $\E[e^J]-1$ for a normal $J$.
?code fp7 3 Fourier inversion | Recover a density
Write `density(cf, x, umax=60, n=4000)`: approximate $f(x)=\frac1\pi\int_0^{u_{\max}}\operatorname{Re}[e^{-iux}\phi(u)]\,\dd u$ with the trapezoid rule. `cf` accepts an array of real $u$, and `x` is an array.
```starter
import numpy as np

def density(cf, x, umax=60, n=4000):
    # your code here
    ...
```
```tests
import numpy as np
def test_normal():
    "Recovers a normal density"
    x = np.linspace(-1, 1, 9); f = density(lambda u: np.exp(1j*u*.1-.5*.04*u*u), x); ex = np.exp(-(x-.1)**2/.08)/np.sqrt(2*np.pi*.04); assert np.allclose(f, ex, atol=1e-8), f"largest error {np.abs(f-ex).max():.1e}"
def test_shape():
    "One value per x"
    assert density(lambda u: np.exp(-.5*u*u), np.zeros(5)).shape == (5,)
def test_gamma():
    "Recovers a gamma density with shape 5"
    from scipy.stats import gamma
    x = np.array([1., 3, 6]); assert np.allclose(density(lambda u: (1-1j*u)**-5, x), gamma(5).pdf(x), atol=1e-6)
def test_mass():
    "The density integrates to one"
    x = np.linspace(-6, 6, 801); f = density(lambda u: np.exp(-.5*u*u), x); assert abs(f.sum()*(x[1]-x[0]) - 1) < 1e-8
```
```sol
import numpy as np

def density(cf, x, umax=60, n=4000):
    u = np.linspace(0, umax, n + 1); w = np.ones(n + 1); w[[0, -1]] = .5
    x = np.asarray(x, float)
    return (np.real(np.exp(-1j * np.outer(x, u)) * cf(u)) * w).sum(1) * (u[1] - u[0]) / np.pi
```
! Build the matrix $e^{-ix_ju_k}$ with `np.outer`, multiply by $\phi(u_k)$, take the real part and add up.
?open fp8 model choice
A desk wants one model for one-week and two-year index options. Discuss whether Merton's jump model is enough, using its cumulants, and what you would add.
* Explains that jumps create steep short-term skews
* Explains that independence makes skew and kurtosis fade quickly with maturity
* Notes that observed long-dated smiles flatten more slowly
* Proposes stochastic volatility with negative correlation for long maturities, or the combination
* Mentions stability of parameters or hedging as a criterion
> With independent increments, skewness fades like $1/\sqrt T$ and excess kurtosis like $1/T$. If jumps are fitted to one week, there is almost no smile left after two years, but the market still shows one. Stochastic volatility has the opposite weakness: it needs time to act and gives too little skew at one week. The combination (Bates' model) uses jumps for the short end and volatility for the long end, at the price of eight parameters. I would calibrate Merton and Heston separately first to show where each fails, then the combination, and judge it by out-of-sample prices and by the stability of parameters from day to day.
?card
Define the characteristic function and state its rule for sums.
> $\phi_X(u)=\E[e^{iuX}]$, and $\phi_{X+Y}=\phi_X\phi_Y$ for independent $X,Y$.
?card
Which value of the characteristic function tests the martingale property?
> $\phi(-i)=\E[S_T/S_0]$ must equal $e^{(r-q)T}$.
?card
Idea of the COS method in one sentence.
> Expand the density in cosines on an interval. The coefficients are values of $\phi$, and the payoff coefficients are known in closed form.
?recall Derive the COS formula
From memory: derive the COS pricing formula and say which part depends on the model and which on the contract.
* Cosine expansion of the density on $[a,b]$
* Replaces the coefficients by the real part of $\phi$ at $k\pi/(b-a)$
* Exchanges sum and integral to get payoff coefficients $V_k$
* States the separation of model and contract, and the two sources of error
> $f(x)=\sum'A_k\cos(k\pi\frac{x-a}{b-a})$ with $A_k\approx\frac2{b-a}\operatorname{Re}\{\phi(\frac{k\pi}{b-a})e^{-ik\pi a/(b-a)}\}$. Then $V=e^{-rT}\sum'\operatorname{Re}\{\cdot\}V_k$ with $V_k=\frac2{b-a}\int_a^bg\cos$. $\phi$ is the model and $V_k$ the contract. Errors come from cutting the range and from cutting the sum.
