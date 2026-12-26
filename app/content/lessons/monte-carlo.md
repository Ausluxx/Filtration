## Problem | When there is no formula

Change the contract slightly. Pay on the *average* price over the year instead of the final price, or cancel the option if the price ever touches 80. The arithmetic average of lognormals has no simple distribution, and the closed form is gone.

The pricing principle survives: value is a discounted risk-neutral expectation. An expectation can be estimated by drawing samples and averaging. That is Monte Carlo. The idea takes one line. The skill is in knowing **how wrong the answer is**, and in making it less wrong without waiting all night.

## Mathematics | An estimator and its error

We want $\theta=\E[Y]$, where $Y=e^{-rT}\,\text{payoff}$. Draw independent copies $Y_1,\dots,Y_n$ and average:

$$\hat\theta_n=\frac1n\sum_{i=1}^nY_i.$$

An estimator is **unbiased** if $\E[\hat\theta]=\theta$ and **consistent** if it converges to $\theta$. Its **standard error** is its standard deviation. Overall accuracy is summarised by the mean squared error, $\text{MSE}=\text{bias}^2+\text{variance}$. Two different things can go wrong, and more paths repair only one of them.

## Derivation | The error bar, and two ways to shrink it

:::derive The $1/\sqrt n$ law
-- Mean
$\E[\hat\theta_n]=\frac1n\sum\E[Y_i]=\theta$. Unbiased.
-- Variance
Independence removes the covariances:
$$\Var(\hat\theta_n)=\frac1{n^2}\sum_{i=1}^n\Var(Y_i)=\frac{\sigma_Y^2}{n}.$$
-- Confidence interval
By the central limit theorem, with the sample standard deviation $s_Y$ in place of $\sigma_Y$,
$$\hat\theta_n\pm1.96\,\frac{s_Y}{\sqrt n}\quad\text{covers }\theta\text{ about 95\% of the time.}$$
-- Read the price tag
One more decimal digit of accuracy needs **100 times** the work. The rate does not depend on the number of dimensions, which is why Monte Carlo wins for high-dimensional problems and loses to a PDE solver for simple ones.
:::

:::derive Antithetic variates
-- Pair each draw with its mirror image
If $Z\sim\N(0,1)$ then so is $-Z$. Use $\bar Y=\tfrac12\big(Y(Z)+Y(-Z)\big)$. It has the same mean, so there is no bias.
-- Compute its variance
$$\Var(\bar Y)=\tfrac12\sigma_Y^2(1+\rho),\qquad\rho=\operatorname{corr}\big(Y(Z),Y(-Z)\big).$$
-- Compare at equal cost
A pair costs two evaluations. Two independent draws would have variance $\tfrac12\sigma_Y^2$. So antithetics help exactly when $\rho<0$, which holds for any payoff monotone in $Z$, calls and puts included. For a payoff symmetric in $Z$, such as a straddle struck at the centre, $\rho$ is close to 1 and the method nearly doubles the variance.
:::

:::derive Control variates
-- Use something whose mean you know
Under $\Q$, the discounted terminal price $X=e^{-rT}S_T$ has known mean $S_0$. If the simulated average of $X$ came out high, the call average is probably high too. Correct for it:
$$Y^{(b)}=Y-b\,(X-\E X).$$
For fixed $b$ the mean is unchanged.
-- Choose the best $b$
$$\Var(Y^{(b)})=\sigma_Y^2-2b\,\Cov(X,Y)+b^2\sigma_X^2.$$
Differentiate and set to zero: $b^*=\Cov(X,Y)/\sigma_X^2$, the slope of a regression of $Y$ on $X$.
-- Measure the gain
$$\Var(Y^{(b^*)})=\sigma_Y^2(1-\rho_{XY}^2).$$
A correlation of 0.89 cuts the variance by a factor of $1/(1-0.89^2)\approx4.8$. The same accuracy needs about a fifth of the paths.
:::

**Time-stepping bias.** For GBM we can sample $S_T$ exactly. For most models we cannot, and we use the Euler scheme $S_{t+\delta}=S_t(1+r\delta+\sigma\sqrt\delta Z)$. Its expected payoffs are off by an amount of order $\delta$ (weak order 1). More paths give a tighter interval around the *wrong* number. Reduce $\delta$ as well.

## Worked example | How many paths?

Price a one-year call with $S=100$, $K=105$, $r=5\%$, $\sigma=20\%$. The exact value is 8.0214. The discounted payoff has standard deviation 13.20.

- **For an error of one cent at 95% confidence:** $n=(1.96\times13.20/0.01)^2\approx6.7$ million paths.
- **With the stock as a control variate** ($\rho=0.891$): divide by 4.85, giving about 1.4 million.

One seeded run with 100,000 terminal prices gave the following.

| Method | Estimate | Standard error | Error in standard errors |
|---|---|---|---|
| Plain | 7.938 | 0.0416 | −2.01 |
| Antithetic | 7.972 | 0.0330 | −1.48 |
| Control variate | 7.998 | 0.0189 | −1.23 |

The plain estimate lies just outside its 95% interval. That is not a bug. It should happen in one run out of twenty, and I have left this seed in on purpose. To tell bad luck from bad code, look at many seeds, as the validation section does.

## Experiment | Watch the interval, not the estimate

:::fig mc-conv

Change the seed several times with the plain method. The estimate wanders, and the band tells you how much wandering to expect. Then switch to Euler with one time step: the band narrows confidently around the wrong value. The [[lab-monte-carlo|Monte Carlo laboratory]] adds Asian and barrier options.

## Python | A pricer that reports its own error

```python Three estimators at equal cost
import numpy as np
import filtration as fl

def mc_call(S, K, T, r, sigma, n, method="plain", rng=None):
    rng = rng or np.random.default_rng()
    disc = np.exp(-r*T)
    terminal = lambda z: S*np.exp((r - .5*sigma**2)*T + sigma*np.sqrt(T)*z)
    payoff = lambda s: disc*np.maximum(s - K, 0)
    if method == "antithetic":
        z = rng.standard_normal(n//2)
        y = 0.5*(payoff(terminal(z)) + payoff(terminal(-z)))   # each pair is ONE observation
    else:
        s = terminal(rng.standard_normal(n))
        y = payoff(s)
        if method == "control":
            x = disc*s
            b = np.cov(x, y)[0, 1]/x.var(ddof=1)
            y = y - b*(x - S)
    return y.mean(), y.std(ddof=1)/np.sqrt(len(y))

exact = fl.bs_price(100, 105, 1, .05, .2)
for m in ("plain", "antithetic", "control"):
    est, se = mc_call(100, 105, 1, .05, .2, 200_000, m, np.random.default_rng(11))
    print(f"{m:10s} {est:.4f} +/- {1.96*se:.4f}   exact {exact:.4f}")
```

In the antithetic branch the two halves of a pair are dependent. The standard error must be computed from the pair averages. Treating all $n$ payoffs as independent reports an error that is too large and hides the improvement.

```python A path-dependent payoff: the arithmetic Asian call
def asian_call(S, K, T, r, sigma, steps, n, rng):
    dt = T/steps
    z = rng.standard_normal((n, steps))
    logS = np.log(S) + np.cumsum((r - .5*sigma**2)*dt + sigma*np.sqrt(dt)*z, axis=1)
    arith = np.exp(-r*T)*np.maximum(np.exp(logS).mean(axis=1) - K, 0)
    geom = np.exp(-r*T)*np.maximum(np.exp(logS.mean(axis=1)) - K, 0)     # this one has a closed form
    mu = np.log(S) + (r - .5*sigma**2)*T*(steps + 1)/(2*steps)
    sd = sigma*np.sqrt(T*(steps + 1)*(2*steps + 1)/(6*steps**2))
    d2 = (mu - np.log(K))/sd
    from scipy.stats import norm
    geom_exact = np.exp(-r*T)*(np.exp(mu + sd**2/2)*norm.cdf(d2 + sd) - K*norm.cdf(d2))
    b = np.cov(geom, arith)[0, 1]/geom.var(ddof=1)
    y = arith - b*(geom - geom_exact)
    return arith, y

a, y = asian_call(100, 100, 1, .05, .2, 52, 50_000, np.random.default_rng(5))
for name, x in (("plain", a), ("geometric control", y)):
    print(f"{name:18s} {x.mean():.5f} +/- {1.96*x.std(ddof=1)/np.sqrt(len(x)):.5f}")
print(f"variance reduced {a.var()/y.var():.0f} times")
```

The geometric average of lognormals is lognormal, so its option has an exact price, and it is almost perfectly correlated with the arithmetic one. This is the classic example of using a solvable problem to help with an unsolvable neighbour.

## Validation | Is the error bar telling the truth?

```python Coverage, bias and convergence rate over many seeds
z = []
for seed in range(400):
    est, se = mc_call(100, 105, 1, .05, .2, 5000, "control", np.random.default_rng(seed))
    z.append((est - exact)/se)
z = np.array(z)
print(f"mean of z {z.mean():+.3f} (0)   sd of z {z.std():.3f} (1)   coverage {np.mean(np.abs(z) < 1.96):.3f} (0.95)")

ns = np.array([500, 2000, 8000, 32000])
rmse = [np.sqrt(np.mean([(mc_call(100,105,1,.05,.2,n,"plain",np.random.default_rng(s))[0] - exact)**2 for s in range(200)])) for n in ns]
print("convergence order", np.polyfit(np.log(ns), np.log(rmse), 1)[0].round(3), " (theory -0.5)")
```

A non-zero mean of $z$ reveals bias. A standard deviation above 1 reveals an error bar that is too small, which is the most dangerous Monte Carlo bug, because the output looks *better* than it should.

## Interpretation | Using simulated prices responsibly

- **Never report a Monte Carlo number without its standard error.** 7.94 means nothing. 7.94 ± 0.08 is a result.
- **Fix the seed for reproducibility, vary it for validation.** Choosing the seed you like best is a form of data mining.
- **Use common random numbers for Greeks.** Revalue the bumped and the base case with the same draws. The noise cancels in the difference. With independent draws, a delta from a small bump is almost entirely noise.
- **Compare cost against tolerance.** If the bid-ask spread is 10 cents, a one-cent standard error is already more than the decision needs.

## Limits | What simulation cannot fix

- **Model error is invisible.** The interval measures sampling error *given the model*. A narrow interval around a price from the wrong model is precise and wrong.
- **Rare events.** With 10,000 paths, a payoff that occurs with probability 1 in 20,000 is usually never seen, and the estimate and its standard error are both zero. Use importance sampling.
- **Early exercise.** The optimal exercise decision needs a conditional expectation at each date. Regression methods such as Longstaff and Schwartz (2001) estimate it and introduce a bias of their own.
- **Infinite variance.** Without a finite $\Var(Y)$ the $1/\sqrt n$ law fails, and the reported error bar has no meaning.

## Assessment

:::quiz monte-carlo
