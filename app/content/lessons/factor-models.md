---
title: CAPM and factor models
mins: 95
sum: Why some risks are paid and others are not. Beta, alpha, the Fama-French factors, and how to test a pricing model.
pre: portfolio-theory, inference
out: Derive the CAPM from the frontier; Estimate and interpret factor regressions with correct errors; Distinguish alpha from factor exposure
read: french ~ The data source, with exact definitions of every factor. | harvey ~ On the number of factors that have been "discovered". | tidyfinance ~ Factor construction and tests with full code.
---
## Problem | A manager beat the market. With what?

A fund returned 3% a year more than the index for twenty years. You pay 1.5% for this skill. Then someone regresses the fund's returns on the market and on two simple rules: small companies minus large, and cheap minus expensive. After that the unexplained part, **alpha**, is 0.2% and not distinguishable from zero. The fund bought small cheap stocks. You could have bought an index of them for a tenth of the fee.

Factor models separate what is common from what is special. They also answer a deeper question: which risks *should* earn a premium?

## Mathematics | Common and specific risk

:::def Linear factor model
$$r_i-r_f=\alpha_i+\sum_{k=1}^K\beta_{ik}f_k+\varepsilon_i,\qquad\Cov(\varepsilon_i,f_k)=0.$$
If the $\varepsilon_i$ are uncorrelated across assets, $\Sigma=B\Sigma_fB^\top+D$ with $D$ diagonal.
:::

For 500 stocks and 5 factors this needs about 3,000 numbers in place of 125,250. A model with fewer parameters is easier to estimate, and always invertible.

:::thm CAPM
If all investors choose mean-variance efficient portfolios with the same information, the market portfolio is the tangency portfolio, and
$$\E[r_i]-r_f=\beta_i\big(\E[r_M]-r_f\big),\qquad\beta_i=\frac{\Cov(r_i,r_M)}{\Var(r_M)}.$$
:::

Only covariance with the market is rewarded. Specific risk can be diversified away, so no one is paid for it.

:::def Arbitrage pricing theory
If returns follow a factor model and there are many assets, portfolios with no factor exposure and almost no specific risk can be built. They must earn $r_f$. So expected excess returns are, approximately, a linear combination of the betas: $\E[r_i]-r_f\approx\sum_k\beta_{ik}\lambda_k$.
:::

The Fama-French factors are returns of long-short portfolios: **SMB** (small minus big), **HML** (high minus low book-to-market), and **momentum** (past winners minus losers).

## Derivation | From optimality to beta

:::derive The CAPM in four lines
-- Start from the tangency condition
At the best portfolio $\mu_i-r_f=c\,(\Sigma w)_i=c\,\Cov(r_i,r_w)$ for every asset, with one constant $c$.
-- In equilibrium the best portfolio is the market
All investors hold the same risky mix, and all assets must be held by someone. So $w$ is the market portfolio $M$.
-- Find the constant
Apply the condition to the market itself: $\mu_M-r_f=c\,\Var(r_M)$.
-- Divide
$$\mu_i-r_f=\frac{\Cov(r_i,r_M)}{\Var(r_M)}(\mu_M-r_f).$$
Nothing about economics was used beyond "the market is efficient". That is why testing the CAPM means testing whether the market portfolio lies on the frontier.
:::

:::derive What does alpha mean?
-- Regress a strategy on factors
$r=\alpha+\beta^\top f+\varepsilon$, all in excess returns.
-- Ask whether it improves a portfolio of the factors
The maximum squared Sharpe ratio with the strategy added is
$$\text{SR}^2_{new}=\text{SR}^2_f+\Big(\frac\alpha{\sigma_\varepsilon}\Big)^2.$$
-- Conclude
Alpha matters relative to the risk that comes with it. $\alpha/\sigma_\varepsilon$ is the **information ratio**. A strategy is useful to someone who already holds the factors if and only if $\alpha\ne0$.
-- Test many at once
For $N$ assets, the Gibbons-Ross-Shanken statistic compares $\hat\alpha^\top\hat\Sigma_\varepsilon^{-1}\hat\alpha$ with $1+\widehat{\text{SR}}^2_f$. It asks whether the factors alone reach the frontier.
:::

## Worked example | Two funds

Annual figures: market premium 7%, SMB 2%, HML 4%.

| Fund | Excess return | $\beta_M$ | $\beta_{SMB}$ | $\beta_{HML}$ | $\sigma_\varepsilon$ |
|---|---|---|---|---|---|
| A | 10.5% | 1.05 | 0.60 | 0.45 | 3% |
| B | 8.0% | 0.80 | 0.00 | −0.10 | 4% |

- A: expected from exposures $1.05(7)+0.60(2)+0.45(4)=7.35+1.20+1.80=10.35\%$. Alpha 0.15%, information ratio 0.05.
- B: $5.60+0-0.40=5.20\%$. Alpha 2.8%, information ratio 0.70.

Fund A had the higher return. Fund B is the one you would add. But with $\sigma_\varepsilon=4\%$ the standard error of B's alpha after ten years is $4/\sqrt{10}=1.26\%$, so $t=2.2$: promising and not proven.

## Experiment | Turn exposure into alpha

:::fig alpha-beta

Create a fund with no skill and a value tilt. Leave HML out of the regression and watch "alpha" appear. Which factors you include decides what you call skill.

## Python | Test the models on portfolios

```python CAPM and three factors on nine size and value portfolios
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
f = fl.load("french_monthly")["1963-07":]
P = ["S1V1", "S1V3", "S1V5", "S3V1", "S3V3", "S3V5", "S5V1", "S5V3", "S5V5"]; Y = f[P].sub(f.RF, axis=0)      # excess returns: forget this and every alpha is about 5% too high
rows = []
for p in P:
    a, b = fl.ols(Y[p], f[["MktRF"]], lags=6), fl.ols(Y[p], f[["MktRF", "SMB", "HML"]], lags=6)
    rows.append([Y[p].mean()*1200, a["beta"][1], a["beta"][0]*1200, a["t"][0], b["beta"][0]*1200, b["t"][0], a["r2"], b["r2"]])
T = pd.DataFrame(rows, P, ["excess %", "beta", "CAPM alpha", "t", "FF3 alpha", "t ", "R2 CAPM", "R2 FF3"]); print(T.round(2).to_string())
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4)); prem = f.MktRF.mean()*1200
ax[0].plot(T["beta"]*prem, T["excess %"], "o"); ax[0].plot([0, 13], [0, 13], "k--", lw=1); ax[0].set_title("CAPM: predicted against average excess return, %")
pred = [T["excess %"].iloc[i] - T["FF3 alpha"].iloc[i] for i in range(9)]; ax[1].plot(pred, T["excess %"], "o"); ax[1].plot([0, 13], [0, 13], "k--", lw=1); ax[1].set_title("Three factors");
```

The names say size (1 small to 5 large) and value (1 expensive to 5 cheap). Under the CAPM the small cheap portfolio has an alpha of about 6% a year with a beta barely above 1. The three-factor model removes most of the alphas and raises every $R^2$. Small expensive stocks remain a famous failure of both: an alpha near −6%.

```python A joint test of all nine alphas
from scipy.stats import f as Fdist
def grs(Y, X):
    n, k = X.shape; m = Y.shape[1]; Z = np.c_[np.ones(n), X]; B = np.linalg.lstsq(Z, Y, rcond=None)[0]; e = Y - Z@B
    S = e.T@e/(n-k-1); mu = X.mean(0); O = np.cov(X.T, ddof=1).reshape(k, k); a = B[0]
    stat = n*(n-m-k)/(m*(n-k-1))*(a@np.linalg.solve(S, a))/(1 + mu@np.linalg.solve(O, mu)); return stat, Fdist.sf(stat, m, n-m-k)
for name, cols in (("CAPM", ["MktRF"]), ("three factors", ["MktRF", "SMB", "HML"]), ("with momentum", ["MktRF", "SMB", "HML", "Mom"])):
    s, p = grs(Y.values, f[cols].values); print(f"{name:14s} GRS {s:5.2f}  p-value {p:.1e}")
```

Even the better model is rejected. With fifty years of data every simple model is rejected. The useful question is how large the errors are, and whether you could trade them.

## Validation | Does the test work?

```python Size and power of the alpha t-test, by simulation
rng = np.random.default_rng(0); F = f[["MktRF", "SMB", "HML"]].values; n = 240
def reject(alpha, sims=2000):
    k = 0
    for _ in range(sims):
        X = F[rng.integers(0, len(F), n)]; y = alpha/12 + X@[1, .4, .3] + rng.normal(0, .02, n); k += abs(fl.ols(y, X)["t"][0]) > 1.96
    return k/sims
print("no alpha: false alarms", reject(0), "   alpha of 2% a year, 20 years: detected", reject(.02), "   4%:", reject(.04))
b = fl.ols(Y["S1V5"], F); print("residuals uncorrelated with factors:", np.abs(F.T@b["resid"]).max() < 1e-12)
B = np.array([fl.ols(Y[p], F)["beta"][1:] for p in P]); D = np.diag([fl.ols(Y[p], F)["resid"].var() for p in P])
S1, S0 = B@np.cov(F.T)@B.T + D, Y.cov().values; print("factor covariance against sample, average relative error", (np.abs(S1-S0)/S0).mean().round(3))
```

## Interpretation | Using the model

- **For evaluation:** pay for alpha, not for exposures that an index fund offers.
- **For risk:** a factor report says what a list of names does not. "Long 40 stocks" may be one bet on cheap banks.
- **Why are factors paid?** Three explanations compete: compensation for risk, mispricing by investors, and data mining. For value and momentum there is evidence for each.

## Limits | Open questions

- **The market is not observable** (Roll, 1977). An index is a proxy, so a rejection may blame the proxy.
- **Betas move.** Use rolling windows and expect noise.
- **Premia fade** after publication, and value nearly vanished in the United States after 1990. See [[case-factors|the factor case study]].

## Assessment

:::quiz factor-models

=== questions
?mc fm1 1 CAPM
A stock has very high volatility and zero correlation with the market. According to the CAPM its expected return is
* the riskless rate
- high, because it is risky
- equal to the market's
- below the riskless rate
> Only covariance with the market is priced. All of this stock's risk can be diversified away.
?mc fm2 1 alpha
A fund's CAPM alpha is 3% ($t=2.8$) and its three-factor alpha 0.1% ($t=0.1$). The natural conclusion is that
* its extra return came from size and value exposure
- it has skill that the CAPM reveals
- the three-factor model is wrong
- its market beta was estimated badly
> The extra return is real. It is available through cheap factor funds.
?mc fm3 1 estimation
Why use a factor model for the covariance matrix of 1,000 stocks with 500 observations?
* The sample covariance matrix is singular and cannot be inverted
- Factor models remove all correlation
- Sample covariances are biased upwards
- Factor models need no data
> With fewer observations than assets, some portfolio appears to have zero variance.
?num fm4 factor exposures | 9.0-(1.1*6+0.5*3) | 0.02
A strategy earned 9% excess return with market beta 1.1 and HML beta 0.5. The premia were 6% and 3%. What is its alpha in percent?
> $9-6.6-1.5=0.9$.
?num fm5 information ratio | (0.5**2+0.6**2)**0.5 | 0.002
The factors reach a Sharpe ratio of 0.5. A strategy has alpha 3% and residual volatility 5%. What is the best Sharpe ratio of the combination?
> $\sqrt{0.25+0.36}=0.78$.
?expr fm6 CAPM | r,b,p | r+b*p
Give the CAPM expected return with riskless rate $r$, beta $b$ and market premium $p$.
> $\E[r_i]=r_f+\beta_i(\E[r_M]-r_f)$.
?code fm7 3 factor regressions | Rolling beta without looking ahead
Write `rolling_beta(y, x, window)`: an array `b` of the same length in which `b[t]` is the OLS slope (with intercept) of `y` on `x` using only observations `t-window` to `t-1`. Fill the first `window` entries with `nan`.
```starter
import numpy as np

def rolling_beta(y, x, window):
    # your code here
    ...
```
```tests
import numpy as np
rng = np.random.default_rng(0); x = rng.normal(size=120); y = .5 + np.where(np.arange(120) < 60, 1., 2.)*x + .1*rng.normal(size=120)
def test_value():
    "Equals a direct regression"
    b = rolling_beta(y, x, 36); assert np.isnan(b[:36]).all() and not np.isnan(b[36:]).any(); assert abs(b[50] - np.polyfit(x[14:50], y[14:50], 1)[0]) < 1e-10
def test_no_peek():
    "Changing today's data does not change today's beta"
    z = y.copy(); z[80:] += 100; assert np.allclose(rolling_beta(y, x, 36)[36:81], rolling_beta(z, x, 36)[36:81]), "b[t] uses information from t or later"
def test_adapts():
    "Finds the change of regime"
    b = rolling_beta(y, x, 36); assert abs(b[59]-1) < .1 and abs(b[119]-2) < .1
```
```sol
import numpy as np

def rolling_beta(y, x, window):
    y, x = np.asarray(y, float), np.asarray(x, float)
    b = np.full(len(y), np.nan)
    for t in range(window, len(y)):
        u, v = x[t - window:t], y[t - window:t]          # the slice excludes t
        b[t] = ((u - u.mean()) * (v - v.mean())).sum() / ((u - u.mean())**2).sum()
    return b
```
! The slice `[t-window:t]` ends at `t-1`.
?open fm8 factor zoo
An analyst presents a new factor with $t=2.5$, average return 4% a year, 1990 to 2020, US stocks. Design the examination that it must pass before you believe it.
* Asks about the number of attempts and applies a higher threshold, such as 3
* Regresses it on known factors and examines alpha
* Tests other periods, countries or asset classes that were not used
* Examines costs, turnover, small stocks and short-selling
* Asks for an economic reason and why it should persist
> (1) How many signals were tested, by the analyst and by the literature? With hundreds of published factors, $t=2.5$ is weak evidence. (2) Alpha against market, size, value, profitability and momentum. (3) Out of sample: before 1990, after 2020, Europe, Japan. (4) Results by size group, with value weights, after realistic costs and borrowing fees. If the profit sits in the smallest stocks it cannot be traded. (5) A reason why someone accepts the other side of the trade. (6) Exact definition with point-in-time data so that someone else can rebuild it. I would write down the pass criterion before I look at (3).
?card
Derive the CAPM's constant of proportionality.
> $\mu_i-r_f=c\Cov(r_i,r_M)$ for all $i$. Applied to the market, $c=(\mu_M-r_f)/\Var(r_M)$.
?card
When does a strategy improve a portfolio of known factors?
> When its alpha against them is not zero. The gain in squared Sharpe ratio is $(\alpha/\sigma_\varepsilon)^2$.
?card
Covariance matrix implied by a factor model.
> $\Sigma=B\Sigma_fB^\top+D$ with diagonal $D$.
?recall Derive the CAPM
From memory: derive the CAPM from the optimality condition of the tangency portfolio and say what assumption turns mathematics into economics.
* States the condition $\mu_i-r_f=c\,\Cov(r_i,r_w)$
* Uses equilibrium: everybody holds the same mix, so it is the market
* Finds $c$ from the market itself
* States that testing the CAPM is testing the efficiency of the market portfolio
> At the tangency portfolio excess returns are proportional to covariances with it. If all investors agree on inputs, all hold that portfolio, and supply must equal demand, so it is the market. Applying the relation to the market gives the constant, and dividing gives $\mu_i-r_f=\beta_i(\mu_M-r_f)$. The first part is algebra. The economic claim is that the market is mean-variance efficient.
