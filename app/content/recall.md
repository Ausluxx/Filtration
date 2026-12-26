Recall tasks for the first ten lessons. Compiled by tools/build_content.py.

=== probability
?recall Prove the best-forecast property
From memory: show that $\E[X\mid\F]$ minimises $\E[(X-Y)^2]$ over all $\F$-measurable forecasts $Y$. Write every step.
* Splits $X-Y$ into $(X-M)+(M-Y)$ with $M=\E[X\mid\F]$
* Expands the square into three terms
* Conditions on $\F$ to show that the cross term is zero, and says why $M-Y$ can be taken out
* Concludes that the remaining term $\E[(M-Y)^2]$ is smallest when $Y=M$
> Let $M=\E[X\mid\F]$. Then $\E(X-Y)^2=\E(X-M)^2+2\E[(X-M)(M-Y)]+\E(M-Y)^2$. Since $M-Y$ is known given $\F$, $\E[(X-M)(M-Y)\mid\F]=(M-Y)\E[X-M\mid\F]=0$, so the middle term vanishes. The first term does not involve $Y$ and the last is non-negative, with equality exactly when $Y=M$.

=== random-variables
?recall Derive the truncated lognormal expectation
From memory: for $\ln X\sim\N(m,s^2)$, derive $\E[(X-K)^+]$.
* Writes $X=e^{m+sZ}$ and finds the exercise region $Z>-d_2$ with $d_2=(m-\ln K)/s$
* Splits the integral into the $X$ part and the $K$ part
* Completes the square to turn $e^{sz}\varphi(z)$ into a shifted density
* States $e^{m+s^2/2}\Phi(d_2+s)-K\Phi(d_2)$
> $X>K$ exactly when $Z>-d_2$, where $d_2=(m-\ln K)/s$. The strike part is $K\,\P(Z>-d_2)=K\Phi(d_2)$. For the other part, $sz-\tfrac12z^2=-\tfrac12(z-s)^2+\tfrac12s^2$, so $\int_{-d_2}^\infty e^{m+sz}\varphi(z)\,\dd z=e^{m+s^2/2}\int_{-d_2}^\infty\varphi(z-s)\,\dd z=e^{m+s^2/2}\Phi(d_2+s)$.

=== brownian-motion
?recall Why the step must be the square root of time
From memory: a walk on $[0,T]$ takes $n=T/\Delta t$ independent steps of $\pm(\Delta t)^a$. Show which $a$ gives a sensible limit, and state the quadratic variation of the limit.
* Computes the variance $n(\Delta t)^{2a}=T(\Delta t)^{2a-1}$
* Says what happens for $a<\tfrac12$ and for $a>\tfrac12$
* Concludes $a=\tfrac12$, so the variance is $T$
* States that the sum of squared increments tends to $T$ and is not random in the limit
> The steps are independent with variance $(\Delta t)^{2a}$, so the end point has variance $T(\Delta t)^{2a-1}$. As $\Delta t\to0$ this explodes for $a<\tfrac12$ and vanishes for $a>\tfrac12$. Only $a=\tfrac12$ leaves a finite, non-zero variance, equal to $T$. For Brownian motion $\sum(\Delta W)^2$ has mean $T$ and variance $2T^2/n\to0$.

=== ito
?recall Derive Itô's lemma
From memory: derive $\dd f(t,X)$ for $\dd X=\mu\,\dd t+\sigma\,\dd W$. Justify every term that you drop.
* Second-order Taylor expansion in both variables
* Expands $(\Delta X)^2$ and orders its three pieces in $\Delta t$
* Drops terms of order $\Delta t^{3/2}$ and above because only $T/\Delta t$ of them are added
* Replaces $(\Delta W)^2$ by $\Delta t$ and says why the error vanishes
* States the final formula with the $\tfrac12\sigma^2f_{xx}$ term in the drift
> $\Delta f=f_t\Delta t+f_x\Delta X+\tfrac12f_{xx}(\Delta X)^2+\dots$ with $(\Delta X)^2=\sigma^2(\Delta W)^2+O(\Delta t^{3/2})$. Summed over $T/\Delta t$ steps, anything smaller than $\Delta t$ disappears. $(\Delta W)^2-\Delta t$ has mean zero and variance $2\Delta t^2$, so its sum tends to zero in mean square. Hence $\dd f=(f_t+\mu f_x+\tfrac12\sigma^2f_{xx})\dd t+\sigma f_x\,\dd W$.

=== gbm
?recall Solve the GBM equation
From memory: solve $\dd S=\mu S\,\dd t+\sigma S\,\dd W$, then give the mean and the median of $S_T$ and explain the gap between them.
* Applies Itô's lemma to $\ln S$
* Obtains the drift $\mu-\tfrac12\sigma^2$
* Integrates to the closed form
* Mean $S_0e^{\mu T}$, median $S_0e^{(\mu-\sigma^2/2)T}$, and links the gap to convexity
> $\dd\ln S=(\mu-\tfrac12\sigma^2)\dd t+\sigma\,\dd W$, so $S_T=S_0\exp((\mu-\tfrac12\sigma^2)T+\sigma W_T)$. The median sets $W_T=0$. The mean is larger by the factor $e^{\sigma^2T/2}$, because the exponential is convex: a few very good paths pull the average above the typical outcome.

=== no-arbitrage
?recall Replicate and price a one-period claim
From memory: a stock at $S$ goes to $Su$ or $Sd$. Derive the price of a claim paying $V_u$ or $V_d$, and show where the risk-neutral probability appears.
* Sets up two equations for shares $\Delta$ and cash $B$
* Solves $\Delta=(V_u-V_d)/(S(u-d))$
* Writes the cost and rearranges it as a discounted average with $q=(e^{rT}-d)/(u-d)$
* States that the real probability never entered, and why $d<e^{rT}<u$ is needed
> Solve $\Delta Su+Be^{rT}=V_u$ and $\Delta Sd+Be^{rT}=V_d$. Then $\Delta=\frac{V_u-V_d}{S(u-d)}$ and the cost $\Delta S+B$ rearranges to $e^{-rT}(qV_u+(1-q)V_d)$ with $q=\frac{e^{rT}-d}{u-d}$. The probability of an up move was never used, because the portfolio matches the claim in both states. If $e^{rT}$ lay outside $(d,u)$, borrowing to buy the stock (or the reverse) would be an arbitrage.

=== black-scholes
?recall Derive the Black-Scholes equation
From memory: derive the PDE by hedging, starting from $\dd S=\mu S\,\dd t+\sigma S\,\dd W$.
* Applies Itô's lemma to $V(t,S)$
* Forms $\Pi=V-\Delta S$ and chooses $\Delta=V_S$ to remove $\dd W$
* Notices that $\mu$ disappears together with $\dd W$
* Equates the riskless return to $r\Pi\,\dd t$
* Writes $V_t+\tfrac12\sigma^2S^2V_{SS}+rSV_S-rV=0$
> $\dd V=(V_t+\mu SV_S+\tfrac12\sigma^2S^2V_{SS})\dd t+\sigma SV_S\,\dd W$. With $\Delta=V_S$, $\dd\Pi=(V_t+\tfrac12\sigma^2S^2V_{SS})\dd t$ has no risk, so it must equal $r(V-SV_S)\dd t$. Rearranging gives the equation. The drift $\mu$ cancels because the shares carry the same drift as the option's delta exposure.

=== monte-carlo
?recall Control variates
From memory: define the control-variate estimator, derive the best coefficient, and give the variance reduction in terms of the correlation.
* Writes $Y-\beta(C-\E C)$ and says why it is unbiased
* Computes its variance as a quadratic in $\beta$
* Minimises it at $\beta=\Cov(Y,C)/\Var(C)$
* States that the variance is multiplied by $1-\rho^2$
> $\Var(Y-\beta C)=\Var Y-2\beta\Cov(Y,C)+\beta^2\Var C$ is smallest at $\beta^*=\Cov(Y,C)/\Var C$, where it equals $(1-\rho^2)\Var Y$. The estimator is unbiased for a fixed $\beta$ because $C-\E C$ has mean zero. With $\rho=0.95$, one tenth of the paths give the same precision.

=== validation
?recall Measure an order of convergence
From memory: explain how to measure the order $p$ of a numerical method and how Richardson extrapolation uses it.
* Error model $A(h)=A+ch^p+\dots$
* Ratio of errors at $h$ and $h/2$ is $2^p$, or a log-log slope
* Three-grid version when the exact answer is unknown
* Extrapolated value $A(h/2)+\frac{A(h/2)-A(h)}{2^p-1}$ and the condition under which it is valid
> If $A(h)=A+ch^p$, then $\frac{A(h)-A(h/2)}{A(h/2)-A(h/4)}=2^p$, which needs no exact answer. Eliminating $c$ gives $A\approx A(h/2)+\frac{A(h/2)-A(h)}{2^p-1}$. This is valid only where the measured order is stable. An oscillating error, as in a binomial tree, breaks it.

=== implied-volatility
?recall From option prices to a density
From memory: derive the Breeden-Litzenberger formula and list what must be cleaned before you use it on quotes.
* Writes the call as a discounted integral of $(s-K)$ against the density
* Differentiates once to get minus the discounted tail probability
* Differentiates twice to get the discounted density
* Mentions convexity, crossed or stale quotes, and the forward from parity
* Says that the result is a risk-neutral density and not a forecast
> $C(K)=e^{-rT}\int_K^\infty(s-K)q(s)\,\dd s$, so $C'(K)=-e^{-rT}\Q(S_T>K)$ and $C''(K)=e^{-rT}q(K)$. A second derivative magnifies noise, so use mid quotes with positive bids, imply the forward from put-call parity, smooth in implied volatility and not in price, and check that the density is positive and integrates to one.

=== python-core
?recall A loan schedule from memory
On an empty page, write a Python function that returns the schedule of an amortising loan (interest, principal, balance for each month) and derive the formula for the instalment. No reference, no editor help.
* Derives the instalment from "present value of payments equals the loan" with a geometric sum
* Writes a loop that computes interest on the opening balance and subtracts principal
* Returns a clear structure, such as a list of tuples or dictionaries, and does not print inside the function
* States a check: the last balance is zero up to rounding
> With monthly rate $i$ and $n$ payments, $B=P\sum_{k=1}^n(1+i)^{-k}=P\frac{1-(1+i)^{-n}}i$, so $P=\frac{Bi}{1-(1+i)^{-n}}$. In code: `def schedule(B, i, n): P = B*i/(1-(1+i)**-n); out = []` and then `for k in range(1, n+1): interest = B*i; principal = P - interest; B -= principal; out.append((k, interest, principal, B))`, followed by `return out`. The test is `abs(out[-1][3]) < 1e-6`. With a zero rate the formula divides by zero, so that case needs its own line.

=== numpy
?recall Broadcasting rules and a simulation without loops
From memory: state the broadcasting rules, give the shapes in an example with 1,000 paths and 252 steps, and write a simulation of GBM paths without a Python loop.
* Shapes are aligned from the right, and an axis of length 1 is stretched
* States when an error occurs, and when a wrong result is silent
* Uses `cumsum` along the time axis with the correct axis number
* Subtracts half the variance in the exponent
> Compare shapes from the right. Two lengths are compatible if they are equal or one of them is 1, and missing axes count as 1. (1000, 252) with (252,) works per step, with (1000, 1) per path, with (1000,) it fails. If there were 252 paths and 252 steps, a vector meant for paths would silently be applied to steps. Simulation: `z = rng.standard_normal((1000, 252))`, `x = np.cumsum((mu - s**2/2)*dt + s*dt**.5*z, axis=1)`, `S = S0*np.exp(x)`. Row by row is one path, so time is axis 1.

=== pandas-data
?recall Returns, alignment and look-ahead
From memory: define simple and log returns with their adding-up properties, and explain with three lines of pandas how a signal must be aligned with returns.
* Both definitions, and which adds across time and which across assets
* Uses `shift(1)` on the signal and says why
* Explains that pandas aligns on labels, not positions
* Names one further source of look-ahead, such as revised data or full-sample scaling
> Simple return $R_t=P_t/P_{t-1}-1$ adds across assets with portfolio weights. Log return $r_t=\ln(P_t/P_{t-1})$ adds across time. In pandas: `r = px.pct_change()`, `signal = (px > px.rolling(50).mean()).astype(float)`, `pnl = signal.shift(1)*r`. The signal of day $t$ uses the close of day $t$, so the first return it can earn is that of $t+1$. Multiplication matches dates, which protects against different calendars but not against a wrong shift. Scaling a signal with the mean and standard deviation of the whole sample is another leak.

=== scipy-visual
?recall Reading a residual plot
From memory: sketch four residual plots (healthy, curved, spreading, autocorrelated), and for each give the consequence for the estimate and for its standard error, and the repair.
* Healthy: no pattern, constant spread
* Curved: the model is biased, and needs another functional form
* Spreading: the estimate is unbiased but the usual standard error is wrong; robust errors or weights
* Autocorrelated: too few independent observations; Newey-West errors or differences
* Mentions that all four can have the same $R^2$
> A curve in the residuals means that the line is the wrong shape: coefficients depend on the sample range and extrapolation fails. Use a transformation or a further term. A funnel leaves the slope unbiased but makes the classical standard error wrong. Use heteroskedasticity-robust errors, weights or logs. Long runs of the same sign mean that errors depend on each other: the information in $n$ points is that of far fewer. Use Newey-West errors, model the dynamics, or difference the data. $R^2$ measures none of this.

=== testing-repro
?recall A test plan for a pricing function
From memory: write a test plan for a new option pricer. Give five kinds of test, for each a fault that it catches and one that it misses.
* A known value, with its source
* An identity such as parity
* A limit such as zero volatility or zero time
* A property on random inputs such as monotonicity or bounds
* An independent method or library
* For at least three tests, names a fault that passes unnoticed
> Known value: catches most formula errors, but misses faults that vanish at that point, such as $T$ in place of $\sqrt T$ when $T=1$. Parity: catches sign errors between call and put, and misses any error common to both, such as a missing $\frac12\sigma^2$. Limits: at zero volatility the price is discounted intrinsic value, which catches discounting errors and misses errors in the volatility term. Properties on random inputs: catch crashes and strange regions, and miss small biases. An independent method: catches almost everything except a shared misunderstanding of the contract. Fix seeds, state tolerances with a reason, and plant faults to test the tests.

=== time-value
?recall Annuities and the internal rate of return
From memory: derive the annuity formula, relate annual, monthly and continuous rates, and give a cash flow with two internal rates of return.
* Geometric sum for the annuity
* $(1+y)=(1+m/12)^{12}=e^r$
* Growing annuity or perpetuity as a limit
* Example with two changes of sign, and the advice to use present value
> $PV=C\sum_{k=1}^nv^k=C\frac{1-(1+i)^{-n}}i$, and for $n\to\infty$ $C/i$. With growth $g$, $\frac C{i-g}\big(1-(\frac{1+g}{1+i})^n\big)$. Equivalent rates give the same value after a year: $1+y=(1+\frac{m}{12})^{12}=e^r$. The flow $-100,\,230,\,-132$ has present value zero at 10% and at 20%, because $-100x^2+230x-132=0$ for $x=1.1$ and $x=1.2$. With several changes of sign, choose by the present value at the cost of capital.
