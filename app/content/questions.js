/* The assessment bank. lv: 1 concept, 2 mathematics, 3 implementation, 4 validation, 5 independent application.
   Types: mc (options, first is correct, shuffled on screen), num (a: value, tol), expr (vars, ref; graded by evaluation at random points),
   code (starter, tests, solution; graded by running tests), open (rubric and model answer; self-marked). */
import * as Q from '../js/quant.js';
export const LEVELS = ['', 'Concept', 'Mathematics', 'Implementation', 'Validation', 'Application'];
const mc = (id, lv, tag, q, o, why) => ({ id, lv, tag, t: 'mc', q, o, why }), num = (id, tag, q, a, tol, why, unit = '') => ({ id, lv: 2, tag, t: 'num', q, a, tol, why, unit }), ex = (id, tag, q, vars, ref, show, why) => ({ id, lv: 2, tag, t: 'expr', q, vars, ref, show, why }), open = (id, tag, q, rubric, sol, lv = 5) => ({ id, lv, tag, t: 'open', q, rubric, sol }), code = (id, lv, tag, title, q, starter, tests, sol, hint) => ({ id, lv, tag, t: 'code', title, q, starter, tests, sol, hint });

const FIRST = {
probability: [
 mc('pr1', 1, 'conditional expectation', 'Before time $t$, what kind of object is $\\E[X\\mid\\F_t]$?', ['A random variable, because it depends on what will be learned by time $t$', 'A fixed number, because expectations are always numbers', 'A probability, because it is conditional', 'The realised value of $X$, because conditioning removes uncertainty'], '$\\E[X\\mid\\F_t]$ takes one value for each thing you might have learned by $t$. Only once $t$ arrives do you know which value it is. $\\E[X]$, with no conditioning, is a fixed number.'),
 mc('pr2', 1, 'filtration', 'A stock moves up or down on each of two days. After day one, which event is **not** in $\\F_1$?', ['The stock goes up on both days', 'The stock went up on day one', 'The stock went down on day one', 'The certain event $\\Omega$'], '$\\F_1$ contains only events whose occurrence is settled by day-one information. "Up on both days" still depends on day two.'),
 mc('pr3', 1, 'tower property', 'An analyst says: "My forecast for year-end is 100, but I expect to raise it next month." Under the tower property this is', ['inconsistent, because the expected future forecast must equal the current one', 'consistent, because new information arrives next month', 'consistent only if the stock is risky', 'inconsistent only if the analyst is risk averse'], '$\\E[\\E[X\\mid\\F_1]]=\\E[X]$. Information can move the forecast either way, but the *expected* revision is zero. If you expect an increase, your current forecast is too low.'),
 num('pr4', "Bayes' rule", 'A fraud model flags 95% of fraudulent accounts and 4% of honest ones. 1% of accounts are fraudulent. What is the probability that a flagged account is fraudulent? Answer as a decimal.', .95 * .01 / (.95 * .01 + .04 * .99), .003, '$\\dfrac{0.95(0.01)}{0.95(0.01)+0.04(0.99)}=\\dfrac{0.0095}{0.0491}=0.193$. Most flags are false alarms because honest accounts are 99 times more common.'),
 num('pr5', 'conditional expectation', 'A stock at 50 moves by a factor 1.2 with probability 0.6 or 0.8 with probability 0.4, independently each day, for three days. What is $\\E[S_3\\mid\\F_1]$ if day one was down?', 40 * 1.04 ** 2, .01, 'After a down day $S_1=40$. Each remaining day multiplies the expectation by $0.6(1.2)+0.4(0.8)=1.04$. So $40\\times1.04^2=43.26$.'),
 ex('pr6', 'martingales', 'A stock moves by a factor $u$ with probability $p$ or $d$ otherwise. For which $p$, in terms of $u$ and $d$, is the price itself a martingale?', ['u', 'd'], v => (1 - v.d) / (v.u - v.d), '(1-d)/(u-d)', 'Set $pu+(1-p)d=1$ and solve: $p=\\dfrac{1-d}{u-d}$. With $1$ replaced by $e^{rT}$ this becomes the risk-neutral probability of the lesson on no-arbitrage.'),
 code('pr7', 3, 'conditional expectation', 'Conditional expectation on a tree', 'Write `cond_exp(u, d, p, n, t, k, payoff)`: the expectation of `payoff(S_n)` given that $S_0=100$ and exactly `k` of the first `t` moves were up. Use the binomial distribution for the remaining moves. Do not simulate.', `from math import comb

def cond_exp(u, d, p, n, t, k, payoff):
    """E[payoff(S_n) | k up-moves in the first t], with S_0 = 100."""
    # your code here
    ...
`, `def test_full_information():
    "At t = n nothing is uncertain"
    got = cond_exp(1.1, .9, .5, 3, 3, 2, lambda s: s); assert got is not None, "the function returned None"
    assert abs(got - 100*1.1**2*.9) < 1e-9, f"expected {100*1.1**2*.9:.4f}, got {got}"
def test_mean():
    "With t = 0 and payoff s, the answer is 100(pu+(1-p)d)^n"
    got = cond_exp(1.2, .8, .6, 5, 0, 0, lambda s: s); assert abs(got - 100*1.04**5) < 1e-9, f"got {got}"
def test_tower():
    "Averaging the time-2 answers gives the time-0 answer"
    from math import comb
    f = lambda s: max(s-100, 0); a = (1.1, .92, .55, 6)
    lhs = sum(comb(2,k)*.55**k*.45**(2-k)*cond_exp(*a, 2, k, f) for k in range(3)); assert abs(lhs - cond_exp(*a, 0, 0, f)) < 1e-9, "the tower property fails"
`, `from math import comb

def cond_exp(u, d, p, n, t, k, payoff):
    s = 100 * u**k * d**(t - k)
    m = n - t
    return sum(comb(m, j) * p**j * (1 - p)**(m - j) * payoff(s * u**j * d**(m - j)) for j in range(m + 1))
`, 'The price now is $100u^kd^{t-k}$. There are $m=n-t$ moves left, and $j$ of them are up with probability $\\binom mj p^j(1-p)^{m-j}$.'),
 code('pr8', 4, "Bayes' rule", 'Debug: a posterior that is never wrong', 'This function should update the probability of default after a sequence of signals (1 = warning, 0 = no warning). It runs and returns values between 0 and 1, but the answers are wrong. Find and fix the error.', `def update_pd(prior, signals, p_warn_default=0.7, p_warn_ok=0.1):
    p = prior
    for s in signals:
        like_d = p_warn_default if s else 1 - p_warn_default
        like_ok = p_warn_ok if s else 1 - p_warn_ok
        p = like_d * p / (like_d * p + like_ok)
    return p
`, `def test_one_warning():
    "One warning from a 5% prior"
    assert abs(update_pd(.05, [1]) - .035/(.035+.095)) < 1e-12, f"got {update_pd(.05,[1]):.4f}, expected 0.2692"
def test_no_signal_value():
    "An uninformative signal must not move the probability"
    assert abs(update_pd(.3, [1,0,1], .4, .4) - .3) < 1e-12, "equal likelihoods should leave the prior unchanged"
def test_order():
    "The order of signals must not matter"
    assert abs(update_pd(.1, [1,0,0]) - update_pd(.1, [0,0,1])) < 1e-12
`, `def update_pd(prior, signals, p_warn_default=0.7, p_warn_ok=0.1):
    p = prior
    for s in signals:
        like_d = p_warn_default if s else 1 - p_warn_default
        like_ok = p_warn_ok if s else 1 - p_warn_ok
        p = like_d * p / (like_d * p + like_ok * (1 - p))   # the (1 - p) weight was missing
    return p
`, 'Write the law of total probability for the denominator, then compare it with the code term by term.'),
 open('pr9', 'model scope', 'A credit desk holds ten loans, each with a 2% one-year default probability. The model reports the probability that five or more default as about $7\\times10^{-7}$. Explain why this number should not be used for a capital decision, describe what you would model instead, and say how you would test your alternative.', ['Identifies independence as the hidden assumption', 'Explains the mechanism: common factors make defaults cluster', 'Notes that each 2% is itself an uncertain estimate', 'Proposes a specific alternative, such as mixing over good and bad states', 'Describes a test against data or a known limiting case'], 'The figure comes from the binomial formula, $\\binom{10}{5}0.02^5(0.98)^5+\\dots$, which assumes independence. Real defaults share drivers such as recessions, interest rates and industry shocks. Condition on the economy: suppose 90% of years are normal with PD 1% and 10% are bad with PD 11%. The average PD is still 2%, but given a bad year five or more defaults have a probability of about 0.25%, so the unconditional probability is about 0.025%, over 300 times the original. Test it by checking (a) that it collapses to the binomial when both states have the same PD, (b) that it reproduces the average PD, and (c) that the implied year-to-year variation in default rates matches historical data.')],

'random-variables': [
 mc('rv1', 1, 'densities', 'A density takes the value 3.2 at some point. This means', ['nothing is wrong: a density is probability per unit and may exceed 1', 'there is an error, since probabilities cannot exceed 1', 'the event has probability 3.2%', 'the distribution has not been normalised'], 'Only the area under the density is a probability. A normal density with $\\sigma=0.1$ peaks at about 4.'),
 mc('rv2', 1, "Jensen's inequality", 'The expected one-year share price equals the strike. The expected payoff of a call is', ['positive, because the payoff is convex in the price', 'zero, because the option is at the money on average', 'negative, once discounting is included', 'impossible to sign without knowing the drift'], "Jensen's inequality: $\\E[\\max(S-K,0)]\\ge\\max(\\E S-K,0)=0$, strictly so whenever $S$ can land on both sides of $K$."),
 mc('rv3', 1, 'central limit theorem', 'Which statement about the central limit theorem and daily returns is accurate?', ['It supports near-normality of sums over long horizons, but says little about extreme quantiles at short ones', 'It proves that daily returns are normal', 'It requires daily returns to be normal in the first place', 'It guarantees that sample kurtosis converges quickly'], 'The theorem concerns the limit of standardised sums, under independence and finite variance. Convergence is slowest in the tails, and volatility clustering slows it further.'),
 num('rv4', 'lognormal', '$\\ln X\\sim\\N(0.02,\\ 0.3^2)$. Find $\\E[X]$ to four decimals.', Math.exp(.02 + .045), .0006, '$e^{m+s^2/2}=e^{0.02+0.045}=e^{0.065}=1.0672$. Forgetting $s^2/2$ gives the median, 1.0202.'),
 num('rv5', 'truncated expectation', 'For $\\ln X\\sim\\N(\\ln 50,\\ 0.25^2)$ and $K=55$, find $\\P(X>K)$ to three decimals.', Q.Phi((Math.log(50) - Math.log(55)) / .25), .0015, '$d_2=\\ln(50/55)/0.25=-0.3812$ and $\\Phi(-0.3812)=0.352$.'),
 ex('rv6', 'portfolio variance', 'Two assets have volatilities $a$ and $b$ and correlation $c$. Write the **variance** of a portfolio with weight $w$ in the first and $1-w$ in the second.', ['w', 'a', 'b', 'c'], v => v.w ** 2 * v.a ** 2 + (1 - v.w) ** 2 * v.b ** 2 + 2 * v.w * (1 - v.w) * v.c * v.a * v.b, 'w^2*a^2 + (1-w)^2*b^2 + 2*w*(1-w)*c*a*b', 'The covariance is $\\rho\\sigma_1\\sigma_2=c\\,a\\,b$, and it enters twice.'),
 code('rv7', 3, 'truncated expectation', 'Expected payoff of a put on a lognormal', 'Write `lognormal_put(m, s, K)` returning $\\E[(K-X)^+]$ for $\\ln X\\sim\\N(m,s^2)$. It must accept a NumPy array for `K`. Derive it by splitting the payoff as in the lesson. Do not call the call formula.', `import numpy as np
from scipy.stats import norm

def lognormal_put(m, s, K):
    ...
`, `import numpy as np
from scipy.integrate import quad
from scipy.stats import norm as _n
def test_against_integral():
    "Matches numerical integration"
    for K in (60, 100, 150):
        f = lambda x: (K-x)*_n.pdf((np.log(x)-4.6)/.3)/(x*.3); got = lognormal_put(4.6, .3, K); assert got is not None, "the function returned None"
        assert abs(quad(f, 1e-9, K, epsabs=1e-12)[0] - got) < 1e-6, f"K={K}: got {got}"
def test_parity():
    "Call minus put equals E[X] - K"
    c = np.exp(4.6+.045)*_n.cdf((4.6-np.log(110))/.3+.3) - 110*_n.cdf((4.6-np.log(110))/.3); assert abs(c - lognormal_put(4.6,.3,110) - (np.exp(4.645)-110)) < 1e-9
def test_vectorised():
    "Accepts an array of strikes"
    out = lognormal_put(4.6, .3, np.array([80., 100., 120.])); assert np.shape(out) == (3,), "return an array of the same shape as K"; assert np.all(np.diff(out) > 0), "a put is worth more at higher strikes"
`, `import numpy as np
from scipy.stats import norm

def lognormal_put(m, s, K):
    d2 = (m - np.log(K)) / s
    d1 = d2 + s
    return K * norm.cdf(-d2) - np.exp(m + s**2 / 2) * norm.cdf(-d1)
`, 'Write $(K-X)^+=K\\mathbf 1_{\\{X<K\\}}-X\\mathbf 1_{\\{X<K\\}}$ and take each expectation separately.'),
 code('rv8', 4, 'portfolio variance', 'Debug: a risk report that understates risk', 'This function should return the annualised volatility of a portfolio from a table of daily returns (one column per asset). The number looks reasonable, but it is too low for correlated assets and there is a second, smaller mistake. Fix both.', `import numpy as np

def portfolio_vol(returns, w):
    """returns: array (days, assets) of daily returns; w: weights"""
    returns, w = np.asarray(returns), np.asarray(w)
    var = np.sum(w**2 * returns.var(axis=0))
    return np.sqrt(var) * np.sqrt(365)
`, `import numpy as np
_g = np.random.default_rng(0); _f = _g.normal(0, .01, (4000, 1)); _R = .8*_f + _g.normal(0, .006, (4000, 3))
def test_matches_direct():
    "Equals the volatility of the portfolio's own return series"
    w = np.array([.5, .3, .2]); true = (_R@w).std(ddof=1)*np.sqrt(252); got = portfolio_vol(_R, w); assert abs(got/true-1) < 1e-3, f"got {got:.4f}, the portfolio series gives {true:.4f}"
def test_single_asset():
    "One asset reduces to its own annualised volatility"
    got = portfolio_vol(_R, [1,0,0]); assert abs(got/(_R[:,0].std(ddof=1)*np.sqrt(252))-1) < 1e-3, "check the annualisation: these are trading-day returns"
def test_perfect_hedge():
    "Long and short the same asset has no risk"
    X = np.column_stack([_f[:,0], _f[:,0]]); assert portfolio_vol(X, [1,-1]) < 1e-6
`, `import numpy as np

def portfolio_vol(returns, w):
    returns, w = np.asarray(returns), np.asarray(w)
    cov = np.cov(returns.T)                 # covariances were ignored
    return np.sqrt(w @ cov @ w * 252)       # daily returns exist for trading days only
`, 'Test it on two identical assets held long and short. What should the answer be, and what does the code give?'),
 open('rv9', 'tail risk', 'A fund reports: "Our worst expected day is 2.33 standard deviations, about 2.3%." Using the S&P 500 evidence in this lesson, write a short critique (up to 200 words) and propose a better statement that uses only the data the fund has.', ['Separates a quantile (exceeded 1 day in 100) from a worst case', 'Uses evidence of fat tails with a number', 'Mentions that volatility changes through time', 'Proposes an empirical quantile, expected shortfall or a stress scenario', 'States uncertainty in the proposed number'], 'A move of 2.33 standard deviations is the 1% quantile of a normal distribution. It is passed on about 2.5 days a year even if the model is right, so it is not a worst day. The model is also not right: from 2007 to 2026 the S&P 500 had 37 daily moves beyond four standard deviations, where a normal predicts about 0.3. And the "standard deviation" is an average over calm and turbulent periods. A better statement: "Over the past ten years our daily loss exceeded X% on 1% of days. On those days the average loss was Y%. The largest was Z%. If March 2020 repeated with today\'s positions we would lose about W%. The 1% figure rests on roughly 25 observations and is uncertain by perhaps a quarter of its value."')],

'brownian-motion': [
 mc('bm1', 1, 'scaling', 'Why must the step size scale as $\\sqrt{\\Delta t}$ in the limit of a random walk?', ['Because variances add, any other exponent makes the total variance vanish or explode', 'Because prices are observed at discrete times', 'Because the central limit theorem needs normal steps', 'Because the drift would otherwise dominate'], 'With step $(\\Delta t)^a$ the variance after time $t$ is $t(\\Delta t)^{2a-1}$. Only $a=\\tfrac12$ has a finite, non-zero limit.'),
 mc('bm2', 1, 'Markov and martingale', 'Brownian motion with drift, $X_t=0.1t+W_t$, is', ['Markov but not a martingale', 'a martingale but not Markov', 'both Markov and a martingale', 'neither Markov nor a martingale'], 'The future depends on the past only through the current value (Markov), but $\\E[X_t\\mid\\F_s]=X_s+0.1(t-s)\\neq X_s$.'),
 mc('bm3', 1, 'quadratic variation', 'You sample one Brownian path on $[0,1]$ ever more finely and sum the squared increments. The sum', ['converges to 1, for this particular path', 'converges to 0, as it would for a smooth function', 'diverges, because the path has infinite length', 'converges to a random number that depends on the path'], 'The mean is 1 and the variance is $2/n\\to0$. It is the sum of *absolute* increments that diverges.'),
 num('bm4', 'scaling', 'A portfolio has a one-day 99% VaR of 2.0 million with independent, identically distributed zero-mean normal returns. What is the 10-day 99% VaR, in millions?', 2 * Math.sqrt(10), .02, '$2.0\\times\\sqrt{10}=6.32$ million.'),
 num('bm5', 'covariance', 'For standard Brownian motion, find $\\operatorname{corr}(W_1, W_4)$.', .5, .002, '$\\Cov=\\min(1,4)=1$, and the standard deviations are 1 and 2. So the correlation is $1/2$.'),
 num('bm6', 'reflection principle', 'A stock has annual volatility 25% and zero drift. Treat its log price as Brownian motion. What is the probability that it touches a level 20% lower **in log terms** ($-0.20$) at some time within a year?', 2 * Q.Phi(-.8), .004, '$2\\,\\Phi(-0.20/0.25)=2\\,\\Phi(-0.8)=0.424$. Finishing beyond the level has half that probability.'),
 code('bm7', 3, 'simulation', 'Correlated Brownian motions', 'Write `correlated_bm(n_paths, n_steps, T, rho, seed)` returning two arrays of shape `(n_paths, n_steps+1)`, both starting at 0, whose increments have correlation `rho`. Use no loops.', `import numpy as np

def correlated_bm(n_paths, n_steps, T, rho, seed=0):
    rng = np.random.default_rng(seed)
    ...
    return W1, W2
`, `import numpy as np
_a, _b = correlated_bm(20000, 20, 2.0, -.6, 1)
def test_shape():
    "Shapes and starting values"
    assert _a.shape == _b.shape == (20000, 21), f"got {_a.shape} and {_b.shape}"; assert np.all(_a[:,0]==0) and np.all(_b[:,0]==0), "both must start at 0"
def test_variance():
    "Each has variance t"
    for W in (_a, _b): assert abs(W[:,-1].var()-2) < .1 and abs(W[:,10].var()-1) < .05, "the variance does not grow like t"
def test_correlation():
    "The increments have correlation rho"
    c = np.corrcoef(np.diff(_a).ravel(), np.diff(_b).ravel())[0,1]; assert abs(c+.6) < .01, f"correlation {c:.3f}, expected -0.6"
def test_independent_increments():
    "Increments are independent through time"
    d = np.diff(_a); assert abs(np.corrcoef(d[:,3], d[:,4])[0,1]) < .04
`, `import numpy as np

def correlated_bm(n_paths, n_steps, T, rho, seed=0):
    rng = np.random.default_rng(seed)
    z1, z2 = rng.standard_normal((2, n_paths, n_steps)) * np.sqrt(T / n_steps)
    d1, d2 = z1, rho*z1 + np.sqrt(1 - rho**2)*z2
    start = np.zeros((n_paths, 1))
    W1 = np.hstack([start, d1.cumsum(axis=1)])
    W2 = np.hstack([start, d2.cumsum(axis=1)])
    return W1, W2
`, 'If $Z_1,Z_2$ are independent, then $\\rho Z_1+\\sqrt{1-\\rho^2}\\,Z_2$ has variance 1 and correlation $\\rho$ with $Z_1$.'),
 code('bm8', 4, 'simulation', 'Debug: paths that are too calm', 'The simulated paths look like Brownian motion but the terminal variance is wrong, and it changes when the number of steps changes. Find both errors.', `import numpy as np

def brownian(n_paths, n_steps, T, seed=0):
    rng = np.random.default_rng(seed)
    dt = T / n_steps
    dW = rng.standard_normal((n_paths, n_steps)) * dt
    return np.hstack([np.zeros((n_paths, 1)), np.cumsum(dW, axis=0)])
`, `import numpy as np
def test_variance():
    "Var(W_T) = T for any number of steps"
    for n in (4, 64, 256): v = brownian(8000, n, 2.0, n)[:,-1].var(); assert abs(v-2) < .2, f"with {n} steps the variance is {v:.4g}, expected 2"
def test_paths_independent():
    "Different paths are independent"
    W = brownian(300, 400, 1.0); c = np.corrcoef(np.diff(W)[:-1].ravel(), np.diff(W)[1:].ravel())[0,1]; assert abs(c) < .02, f"neighbouring paths have correlated increments ({c:.2f})"
def test_growth():
    "Variance is linear in time"
    W = brownian(8000, 100, 1.0, 3); assert abs(W[:,25].var()/W[:,100].var()-.25) < .03
`, `import numpy as np

def brownian(n_paths, n_steps, T, seed=0):
    rng = np.random.default_rng(seed)
    dt = T / n_steps
    dW = rng.standard_normal((n_paths, n_steps)) * np.sqrt(dt)         # standard deviation is sqrt(dt), not dt
    return np.hstack([np.zeros((n_paths, 1)), np.cumsum(dW, axis=1)])  # accumulate along time, not across paths
`, 'Check the terminal variance for 10 and for 1000 steps. What does the pattern say about the scaling?'),
 open('bm9', 'model scope', 'A colleague annualises the volatility of **one-minute** returns by multiplying by $\\sqrt{252\\times390}$ and gets 34%. Daily closes over the same month give 21%. List the possible causes, and design a small experiment that would tell them apart.', ['Names bid-ask bounce or microstructure noise', 'Notes that close-to-close includes overnight moves while one-minute does not', 'Recognises sampling error in a one-month daily estimate', 'Proposes varying the sampling interval (a volatility signature plot)', 'States what each hypothesis predicts for that plot'], 'Candidates: (1) bid-ask bounce adds a fixed variance per observation, so the estimate rises as the interval shrinks. (2) With about 21 daily returns the daily estimate has a relative standard error of about $1/\\sqrt{42}\\approx15\\%$, so 21% could easily be 24% or 18%, though not 34%. (3) Overnight moves are in the daily figure and not in the minute figure, which works in the *opposite* direction. (4) True mean reversion within the day. Experiment: compute annualised volatility with 1, 2, 5, 10, 30 and 60-minute returns. If the estimate falls and then flattens at around 5 to 15 minutes, noise is the cause. A flat curve at 34% would point to sampling error in the daily figure. Then repeat with mid-quotes in place of trade prices: bounce should largely vanish.')],

ito: [
 mc('it1', 1, "Itô's lemma", "Itô's lemma contains a second-order term and the ordinary chain rule does not, because", ['$(\\dd W)^2$ is of order $\\dd t$, so it does not vanish in the limit', 'option payoffs are not differentiable', 'the drift of a stock is unknown', 'Brownian motion is normally distributed'], 'Quadratic variation of a Brownian path is $t$, so second-order terms accumulate to something finite.'),
 mc('it2', 1, 'Itô integral', 'A backtest decides the position for day $t$ using the return of day $t$. In the language of this lesson, it computes', ['a right-endpoint sum, which is biased upward by the quadratic variation', 'an Itô integral with a different step size', 'a martingale, so its expected profit is zero', 'a left-endpoint sum with a delay'], 'Using information from the interval in which the profit is earned replaces the left endpoint by the right one. The gap equals the accumulated squared moves.'),
 mc('it3', 1, 'gamma and theta', 'You are long an option and delta-hedged. The stock ends the day unchanged. You most likely', ['lost a little, because time decay was not offset by movement', 'made a little, because the hedge gained', 'broke even, because the delta was hedged', 'cannot say without knowing the direction of the next move'], '$\\Delta\\Pi\\approx\\Theta\\Delta t+\\tfrac12\\Gamma(\\Delta S)^2$. With $\\Delta S=0$ only theta remains.'),
 ex('it4', "Itô's lemma", 'Let $\\dd S=mS\\,\\dd t+sS\\,\\dd W$. Write the **drift coefficient** of $S^2$, as a function of $S$, $m$ and $s$.', ['S', 'm', 's'], v => 2 * v.m * v.S ** 2 + v.s ** 2 * v.S ** 2, '(2*m + s^2)*S^2', '$f=S^2$: $f_S\\,mS+\\tfrac12f_{SS}\\,s^2S^2=2mS^2+s^2S^2$.'),
 ex('it5', "Itô's lemma", 'For $\\dd S=mS\\,\\dd t+sS\\,\\dd W$, write the drift coefficient of $1/S$. (This is the exchange rate seen from the other side.)', ['S', 'm', 's'], v => (v.s ** 2 - v.m) / v.S, '(s^2 - m)/S', '$f=1/S$, $f_S=-1/S^2$, $f_{SS}=2/S^3$. The drift is $-m/S+s^2/S$. If both rates have zero drift in logs, both can still have a positive drift in levels. This is known as Siegel’s paradox.'),
 num('it6', 'Itô isometry', 'Find the **variance** of $\\int_0^3 t\\,\\dd W_t$.', 9, .01, 'By the isometry, $\\int_0^3t^2\\,\\dd t=27/3=9$.'),
 code('it7', 3, 'Euler scheme', 'Strong convergence of the Euler scheme', 'Write `euler_gbm(S0, mu, sigma, T, dW)` which takes an array of Brownian increments of shape `(paths, steps)` and returns the Euler approximation of $S_T$ for each path. Then write `strong_error(n, paths, seed)`: the mean of $|S_T^{\\text{Euler}}-S_T^{\\text{exact}}|$ with $S_0=1,\\mu=0.1,\\sigma=0.4,T=1$, using the **same** Brownian path for both.', `import numpy as np

def euler_gbm(S0, mu, sigma, T, dW):
    ...

def strong_error(n, paths=20000, seed=0):
    ...
`, `import numpy as np
def test_one_step():
    "One step by hand"
    got = euler_gbm(100, .1, .2, 1, np.array([[.5]])); assert abs(np.ravel(got)[0] - 120) < 1e-9, f"100(1 + 0.1 + 0.2 x 0.5) = 120, got {got}"
def test_deterministic():
    "Without noise it is a discrete compound rate"
    got = euler_gbm(1, .1, .3, 1, np.zeros((1, 10))); assert abs(np.ravel(got)[0] - 1.01**10) < 1e-12
def test_order():
    "Strong error falls at order one half"
    n = np.array([8, 32, 128]); e = [strong_error(k) for k in n]; p = np.polyfit(np.log(n), np.log(e), 1)[0]; assert -.65 < p < -.38, f"measured order {-p:.2f}; expected about 0.5. Are both solutions using the same Brownian path?"
`, `import numpy as np

def euler_gbm(S0, mu, sigma, T, dW):
    dt = T / dW.shape[1]
    return S0 * np.prod(1 + mu*dt + sigma*dW, axis=1)

def strong_error(n, paths=20000, seed=0):
    dW = np.random.default_rng(seed).standard_normal((paths, n)) * np.sqrt(1/n)
    exact = np.exp(0.1 - 0.08 + 0.4*dW.sum(axis=1))
    return np.abs(euler_gbm(1.0, 0.1, 0.4, 1.0, dW) - exact).mean()
`, 'The exact solution needs only $W_T$, which is the sum of the increments you already have.'),
 code('it8', 4, 'Itô integral', 'Debug: the strategy that cannot lose', 'This backtest of a momentum rule on a **driftless** random walk reports a strong profit. By the zero-mean property of the Itô integral that is impossible. Fix the bug without changing the rule itself ("hold +1 after an up day, −1 after a down day").', `import numpy as np

def backtest(prices):
    """Total profit of: hold sign(last price change) units."""
    dS = np.diff(prices)
    position = np.sign(dS)
    return np.sum(position * dS)
`, `import numpy as np
def test_no_free_lunch():
    "Average profit on driftless walks is zero within error"
    g = np.random.default_rng(0); p = [backtest(100 + np.cumsum(g.normal(size=250))) for _ in range(2000)]; z = np.mean(p)/(np.std(p)/np.sqrt(2000)); assert abs(z) < 4, f"average profit {np.mean(p):.1f} per year, {z:.0f} standard errors from zero"
def test_trend():
    "It should profit from a steady trend"
    assert backtest(np.arange(100, 110.)) == 8, f"rising by 1 for 9 days: the first position starts on day two, so the profit is 8; got {backtest(np.arange(100,110.))}"
def test_reversal():
    "It should lose on alternating moves"
    assert backtest(np.array([100, 101, 100, 101, 100.])) == -3
`, `import numpy as np

def backtest(prices):
    dS = np.diff(prices)
    position = np.sign(dS[:-1])          # known at the end of yesterday
    return np.sum(position * dS[1:])     # earned today
`, 'On which day is `dS[t]` known, and on which day is the profit `position[t]*dS[t]` earned?'),
 open('it9', 'gamma and theta', 'A trader is long a one-month at-the-money straddle, hedged daily. Realised volatility over the month exactly equals the implied volatility paid, and yet the trader lost money. Explain at least two ways this can happen, using $\\Theta\\,\\Delta t+\\tfrac12\\Gamma(\\Delta S)^2$.', ['Uses the gamma-theta identity correctly', 'Explains path dependence: gamma differs along the path', 'Says when large moves occurred relative to high gamma', 'Mentions discrete hedging noise or costs', 'Proposes a way to check, such as a daily P&L attribution'], 'Total profit is $\\sum\\tfrac12\\Gamma_tS_t^2(r_t^2-\\sigma_{imp}^2\\Delta t)$. Realised volatility weights every day equally, while the P&L weights each day by dollar gamma $\\Gamma S^2$. (1) If the big moves came when the stock was far from the strike, gamma was small and they earned little, while quiet days near the strike cost full theta. The *average* squared return matches and the *gamma-weighted* average does not. (2) Hedging once a day makes the result random, with a standard deviation of order (vega × volatility)/$\\sqrt n$. (3) Transaction costs. To check, compute $\\Gamma_tS_t^2$, $r_t^2$ and theta for each day, list the daily contributions, and see whether they add up to the reported loss.')],

gbm: [
 mc('gb1', 1, 'volatility drag', 'Under GBM with $\\mu=6\\%$ and $\\sigma=40\\%$, after 30 years', ['the mean has grown while the median is below the starting price', 'both the mean and the median have grown', 'both have fallen', 'the median has grown while the mean has fallen'], 'The median grows at $0.06-0.08=-2\\%$ a year and the mean at $+6\\%$. A few enormous paths hold up the mean.'),
 mc('gb2', 1, 'estimation', 'To estimate the drift of a stock more precisely, the best option is to', ['observe it over a longer calendar period', 'sample prices every second in place of daily', 'use log returns in place of simple returns', 'remove outliers before averaging'], 'The drift estimator depends only on the first and last prices, with standard error $\\sigma/\\sqrt T$. Finer sampling improves volatility, not drift.'),
 mc('gb3', 1, 'returns', 'Which pair of statements is correct?', ['Log returns add over time, and simple returns add across a portfolio', 'Log returns add across a portfolio, and simple returns add over time', 'Both add over time but not across a portfolio', 'Neither adds in any sense'], '$\\ln(S_2/S_0)=\\ln(S_2/S_1)+\\ln(S_1/S_0)$. A portfolio’s simple return is the weighted average of simple returns.'),
 num('gb4', 'lognormal prices', 'With $\\mu=10\\%$ and $\\sigma=30\\%$, what is the probability that a stock is below its starting price after 4 years?', Q.Phi(-(.1 - .045) * 2 / .3), .003, 'The log drift is $0.10-0.045=0.055$. $\\Phi(-0.055\\times4/(0.3\\times2))=\\Phi(-0.3667)=0.357$.'),
 num('gb5', 'estimation', 'A stock has volatility 25%. How many **years** of data give a standard error of 2 percentage points for its mean log return?', (.25 / .02) ** 2, 1, '$\\sigma/\\sqrt T=0.02\\Rightarrow T=(0.25/0.02)^2=156$ years.'),
 ex('gb6', 'volatility drag', 'A leveraged fund holds $L$ times a stock with drift $m$ and volatility $s$, financed at rate $r$ and rebalanced continuously. Write the growth rate of its **median** value.', ['L', 'm', 's', 'r'], v => v.L * v.m + (1 - v.L) * v.r - .5 * v.L ** 2 * v.s ** 2, 'L*m + (1-L)*r - 0.5*L^2*s^2', 'The fund has drift $Lm+(1-L)r$ and volatility $Ls$. Subtract half its variance. Maximising over $L$ gives $L^*=(m-r)/s^2$, the Kelly criterion.'),
 code('gb7', 3, 'estimation', 'Maximum likelihood for GBM', 'Write `fit_gbm(prices, dt)` returning `(mu, sigma, se_mu)`, where `mu` is the drift in $\\dd S=\\mu S\\dd t+\\sigma S\\dd W$ (**not** the log drift) and `se_mu` is $\\sigma/\\sqrt T$. Use the sample standard deviation with `ddof=1`.', `import numpy as np

def fit_gbm(prices, dt=1/252):
    ...
`, `import numpy as np
def test_recovers():
    "Recovers the parameters of a long simulated series"
    g = np.random.default_rng(1); n = 252*400; p = 100*np.exp(np.r_[0, np.cumsum((.08-.02)/252 + .2/np.sqrt(252)*g.normal(size=n))]); m, s, se = fit_gbm(p); assert abs(s-.2) < .002, f"sigma {s:.4f}"; assert abs(m-.08) < 4*.01, f"mu {m:.4f}: did you add back half the variance?"; assert abs(se-.01) < 5e-4, f"se {se:.4f}, expected 0.0100"
def test_constant_growth():
    "A price growing at exactly 5% has no volatility"
    p = 100*np.exp(.05*np.arange(253)/252); m, s, se = fit_gbm(p); assert abs(m-.05) < 1e-9 and s < 1e-9
def test_scaling():
    "Works for weekly data too"
    g = np.random.default_rng(2); p = np.exp(np.cumsum(.3*np.sqrt(1/52)*g.normal(size=20000))); assert abs(fit_gbm(p, 1/52)[1]-.3) < .006
`, `import numpy as np

def fit_gbm(prices, dt=1/252):
    r = np.diff(np.log(prices))
    sigma = r.std(ddof=1) / np.sqrt(dt)
    mu = r.mean() / dt + 0.5 * sigma**2
    return mu, sigma, sigma / np.sqrt(len(r) * dt)
`, 'The mean log return per unit time estimates $\\mu-\\tfrac12\\sigma^2$.'),
 code('gb8', 4, 'martingales', 'Debug: a simulator that fails quietly', 'The chart from this function looks right. The martingale test does not pass. Find the error in the drift and the error in the time grid.', `import numpy as np

def gbm_paths(S0, mu, sigma, T, n_steps, n_paths, seed=0):
    rng = np.random.default_rng(seed)
    dt = T / (n_steps + 1)
    z = rng.standard_normal((n_paths, n_steps))
    steps = mu*dt + sigma*np.sqrt(dt)*z
    return S0*np.exp(np.hstack([np.zeros((n_paths, 1)), steps.cumsum(axis=1)]))
`, `import numpy as np
def test_martingale():
    "Discounted prices have constant mean"
    S = gbm_paths(100, .05, .4, 1, 4, 200000, 1)[:,-1]*np.exp(-.05); z = (S.mean()-100)/(S.std()/np.sqrt(len(S))); assert abs(z) < 4, f"mean {S.mean():.2f}, {z:.0f} standard errors from 100"
def test_variance():
    "The log variance at T is sigma^2 T"
    v = np.log(gbm_paths(100, .05, .4, 1, 4, 200000, 1)[:,-1]).var(); assert abs(v-.16) < .003, f"log variance {v:.4f}, expected 0.16"
def test_shape():
    "n_steps+1 columns"
    assert gbm_paths(1,0,.1,1,7,3).shape == (3, 8)
`, `import numpy as np

def gbm_paths(S0, mu, sigma, T, n_steps, n_paths, seed=0):
    rng = np.random.default_rng(seed)
    dt = T / n_steps                                               # n_steps intervals make n_steps + 1 dates
    z = rng.standard_normal((n_paths, n_steps))
    steps = (mu - 0.5*sigma**2)*dt + sigma*np.sqrt(dt)*z           # Ito correction
    return S0*np.exp(np.hstack([np.zeros((n_paths, 1)), steps.cumsum(axis=1)]))
`, 'Test the mean and the variance of the terminal log price separately. Each points to a different line.'),
 open('gb9', 'model scope', 'A wealth manager shows a client one line: "At 8% a year your 10 lakh becomes 46.6 lakh in 20 years." Rewrite this statement using what you know about GBM, with $\\sigma=18\\%$, in language the client will understand.', ['Distinguishes mean from median', 'Gives a range with a stated probability', 'States the probability of a poor outcome', 'Says that the 8% itself is uncertain', 'Avoids jargon'], 'The mean at $\\mu=8\\%$ is $10e^{1.6}=49.5$ lakh with continuous compounding (46.6 with annual compounding). The median is $10e^{(0.08-0.0162)\\times20}=10e^{1.276}=35.8$ lakh. The standard deviation of the log is $0.18\\sqrt{20}=0.805$, so 80% of outcomes lie between $35.8e^{-1.032}=12.8$ and $35.8e^{1.032}=100.5$ lakh. For the client: "If the average return really is 8%, you are as likely to end below 36 lakh as above it. Eight times out of ten you would finish between about 13 and 100 lakh, and there is about a 6% chance of having less than you started with. Nobody knows the true average return: from 20 years of history it could easily be 4 points higher or lower. We should plan so that your essential goals work at the low end."')],

'no-arbitrage': [
 mc('na1', 1, 'risk-neutral pricing', 'Risk-neutral pricing assumes that', ['the payoff can be replicated; it makes no claim about investors’ attitudes to risk', 'investors do not care about risk', 'the stock will grow at the risk-free rate', 'real-world probabilities are known'], 'The $q$ weights are an algebraic rearrangement of the replication cost. Risk aversion is already in the stock price.'),
 mc('na2', 1, 'replication', 'You learn that the real probability of an up-move is 80% and not 50%. With $S$, $u$, $d$ and $r$ unchanged, the price of a call', ['does not change', 'rises, because the payoff is more likely', 'falls, because the stock is less risky', 'changes only if the option is American'], 'The replicating portfolio works in both states, so its cost does not depend on how likely they are.'),
 mc('na3', 1, 'put-call parity', 'Put-call parity for European options requires', ['no arbitrage, and nothing about the distribution of the stock', 'lognormal prices', 'constant volatility', 'continuous hedging'], 'It compares two portfolios that are equal in every state at expiry.'),
 num('na4', 'replication', '$S=80$, $u=1.25$, $d=0.8$, one period with $R=e^{rT}=1.05$, call with $K=85$. Find the call price.', ((1.05 - .8) / .45) * 15 / 1.05, .01, '$q=(1.05-0.8)/0.45=0.5556$. The call pays $100-85=15$ or 0. $C=0.5556(15)/1.05=7.94$.'),
 num('na5', 'put-call parity', 'A 6-month European call with $K=50$ costs 4.20. The stock is at 48 and pays no dividends, and $r=6\\%$ continuous. What is the put worth?', 4.2 - 48 + 50 * Math.exp(-.03), .01, '$P=C-S+Ke^{-rT}=4.20-48+48.52=4.72$.'),
 ex('na6', 'replication', 'In the one-step model, a **digital** pays 1 if the stock goes up and 0 otherwise. Write its replicating number of shares in terms of $S$, $u$, $d$.', ['S', 'u', 'd'], v => 1 / (v.S * (v.u - v.d)), '1/(S*(u-d))', '$\\Delta=(V_u-V_d)/((u-d)S)$ with $V_u=1$, $V_d=0$. As the step shrinks this explodes, which is why digitals are hard to hedge near expiry.'),
 code('na7', 3, 'binomial trees', 'Price an American put and find the exercise boundary', 'Write `american_put(S, K, T, r, sigma, n)` returning `(price, boundary)`. `boundary` is a list of length `n+1`: for each step $i$, the highest stock price in the tree at which immediate exercise is optimal (`payoff > continuation` and `payoff > 0`), or `nan` if there is none. At expiry use the highest in-the-money node.', `import numpy as np

def american_put(S, K, T, r, sigma, n):
    dt = T/n
    u = np.exp(sigma*np.sqrt(dt)); d = 1/u
    q = (np.exp(r*dt) - d)/(u - d); disc = np.exp(-r*dt)
    ...
    return price, boundary
`, `import numpy as np, filtration as fl
_p, _b = american_put(100, 100, 1, .05, .25, 200)
def test_price():
    "Matches the reference tree"
    assert abs(_p - fl.crr_price(100,100,1,.05,.25,200,"put",True)) < 1e-9, f"got {_p}"
def test_boundary_shape():
    "One boundary value per time step"
    assert len(_b) == 201, f"length {len(_b)}"
def test_boundary_rises():
    "The boundary lies below the strike and rises towards expiry"
    b = np.array(_b, float); assert np.nanmax(b) < 100, "exercise above the strike is never optimal"; assert np.nanmean(b[150:200]) > np.nanmean(b[60:110]), "the boundary should rise with time"
def test_zero_rate():
    "With r = 0 early exercise is worth nothing"
    p, b = american_put(100, 110, 1, 0.0, .3, 100); assert abs(p - fl.crr_price(100,110,1,0,.3,100,"put")) < 1e-9
`, `import numpy as np

def american_put(S, K, T, r, sigma, n):
    dt = T/n
    u = np.exp(sigma*np.sqrt(dt)); d = 1/u
    q = (np.exp(r*dt) - d)/(u - d); disc = np.exp(-r*dt)
    boundary = [np.nan]*(n + 1)
    s = S*u**np.arange(n, -n - 1, -2.0)
    v = np.maximum(K - s, 0)
    if (v > 0).any(): boundary[n] = s[v > 0].max()
    for i in range(n - 1, -1, -1):
        s = S*u**np.arange(i, -i - 1, -2.0)
        cont = disc*(q*v[:-1] + (1 - q)*v[1:])
        pay = K - s
        ex = (pay > cont) & (pay > 0)
        if ex.any(): boundary[i] = s[ex].max()
        v = np.where(ex, pay, cont)
    return v[0], boundary
`, 'Start from the European loop. At each step compare continuation with $K-s$ and record the largest $s$ for which exercise wins.'),
 code('na8', 4, 'binomial trees', 'Debug: a tree with an arbitrage inside', 'This European pricer runs without errors, but it breaks put-call parity. Use that as your diagnostic to find the mistake.', `import numpy as np

def tree_price(S, K, T, r, sigma, n, kind="call"):
    dt = T/n
    u = np.exp(sigma*np.sqrt(dt)); d = 1/u
    q = (np.exp(r*T) - d)/(u - d)
    j = np.arange(n + 1)
    s = S*u**(n - 2.0*j)
    v = np.maximum(s - K, 0) if kind == "call" else np.maximum(K - s, 0)
    for _ in range(n):
        v = np.exp(-r*dt)*(q*v[:-1] + (1 - q)*v[1:])
    return v[0]
`, `import numpy as np, filtration as fl
def test_parity():
    "C - P = S - K exp(-rT)"
    e = tree_price(100,95,1,.05,.3,50) - tree_price(100,95,1,.05,.3,50,"put") - (100-95*np.exp(-.05)); assert abs(e) < 1e-9, f"parity error {e:.3g}"
def test_price():
    "Agrees with the reference tree"
    assert abs(tree_price(100,95,1,.05,.3,50) - fl.crr_price(100,95,1,.05,.3,50)) < 1e-9
def test_probability():
    "Works with many steps"
    assert abs(tree_price(100,100,2,.08,.2,400) - fl.bs_price(100,100,2,.08,.2)) < .01
`, `import numpy as np

def tree_price(S, K, T, r, sigma, n, kind="call"):
    dt = T/n
    u = np.exp(sigma*np.sqrt(dt)); d = 1/u
    q = (np.exp(r*dt) - d)/(u - d)              # growth over ONE step, not the whole life
    j = np.arange(n + 1)
    s = S*u**(n - 2.0*j)
    v = np.maximum(s - K, 0) if kind == "call" else np.maximum(K - s, 0)
    for _ in range(n):
        v = np.exp(-r*dt)*(q*v[:-1] + (1 - q)*v[1:])
    return v[0]
`, 'Parity fails when the discounted stock is not a martingale. Compute $q$ for $n=50$. Is it a probability?'),
 open('na9', 'incomplete markets', 'A stock at 100 will be 120, 100 or 80 next period, and cash earns nothing. Find the full range of arbitrage-free prices for a call struck at 100. Explain what additional information would pin down one price, and what this means for real options.', ['Writes the martingale condition for three probabilities', 'Finds the one-parameter family of measures', 'States the range correctly as (0, 10)', 'Says that another traded option would complete the market', 'Connects to jumps or stochastic volatility and calibration'], 'We need $q_u+q_m+q_d=1$ and $120q_u+100q_m+80q_d=100$. The second gives $q_u=q_d$. So $q_u=q_d=a$ and $q_m=1-2a$ with $0<a<\\tfrac12$. The call pays 20 in the up state, so its price is $20a\\in(0,10)$. Every price strictly inside is arbitrage-free. Adding one more traded asset, for example a put struck at 90 with a known price, fixes $a$. Real markets with jumps or random volatility are incomplete in the same way: no-arbitrage alone does not determine a price, and a model’s parameters are chosen by **calibrating** to liquid options. Such prices are therefore relative to those options and not derived from the stock alone.')],

'black-scholes': [
 mc('bs1', 1, 'Black-Scholes', 'Why does the expected return $\\mu$ not appear in the Black-Scholes price?', ['The hedge removes the only term through which $\\mu$ enters', 'Because investors are assumed to be risk-neutral', 'Because $\\mu$ is assumed to equal $r$', 'Because $\\mu$ is too hard to estimate, so it is dropped'], 'Both the $\\dd W$ term and the $\\mu$ term are multiplied by $V_S-\\Delta$. Choosing $\\Delta=V_S$ removes both.'),
 mc('bs2', 1, 'Greeks', 'Gamma of an at-the-money option just before expiry is', ['very large, because delta switches quickly between 0 and 1', 'close to zero, because little time remains', 'negative for a call and positive for a put', 'equal to vega'], '$\\Gamma=\\varphi(d_1)/(S\\sigma\\sqrt T)$ grows like $1/\\sqrt T$ at the money.'),
 mc('bs3', 1, 'hedging', 'You sell an option at 20% implied volatility and delta-hedge daily. Realised volatility turns out to be 30%. You expect to', ['lose about vega × 10 volatility points', 'break even, because you are hedged', 'gain, because hedging earns the spread', 'lose only if the stock falls'], 'A hedged short option is short realised variance. Hedging removes direction, not volatility.'),
 num('bs4', 'Black-Scholes', '$S=50$, $K=50$, $T=1$, $r=3\\%$, $\\sigma=30\\%$, no dividends. Compute the **call** price to two decimals.', Q.bs(50, 50, 1, .03, .3).price, .015, '$d_1=(0+0.03+0.045)/0.3=0.25$ and $d_2=-0.05$. $C=50(0.5987)-48.52(0.4801)=6.64$.'),
 num('bs5', 'Greeks', 'For the same option ($S=K=50$, $T=1$, $r=3\\%$, $\\sigma=30\\%$), by how much does the price change if volatility rises by **one percentage point**? Use vega.', Q.bs(50, 50, 1, .03, .3).vega / 100, .003, 'Vega $=50\\,\\varphi(0.25)\\sqrt1=50(0.3867)=19.33$ per 1.00 of volatility, or 0.193 per point.'),
 ex('bs6', 'Black-Scholes', 'A **cash-or-nothing** call pays 1 if $S_T>K$. Write its price using `N(x)` for $\\Phi$, with variables `d2`, `r`, `T`.', ['d2', 'r', 'T'], v => Math.exp(-v.r * v.T) * Q.Phi(v.d2), 'exp(-r*T)*N(d2)', 'It is $e^{-rT}\\Q(S_T>K)=e^{-rT}\\Phi(d_2)$. This is also $-\\partial C/\\partial K$.'),
 code('bs7', 3, 'hedging', 'Simulate a delta hedge', 'Write `hedge_pnl(S0, K, T, r, sig_imp, sig_real, n, paths, seed)`. Sell one call at the Black-Scholes price with `sig_imp`. Simulate the stock with drift `r` and volatility `sig_real`. Rebalance to the `sig_imp` delta at each of `n` equal steps (including time 0, not at expiry), financing at `r`. Return the array of terminal profits.', `import numpy as np
import filtration as fl

def hedge_pnl(S0, K, T, r, sig_imp, sig_real, n, paths=10000, seed=0):
    rng = np.random.default_rng(seed)
    dt = T/n
    S = np.full(paths, float(S0))
    cash = ...
    ...
`, `import numpy as np, filtration as fl
def test_centred():
    "With equal volatilities the mean is zero within error"
    x = hedge_pnl(100,100,.5,.03,.2,.2,60,8000,1); assert x is not None, "the function returned None"; z = x.mean()/(x.std()/np.sqrt(len(x))); assert abs(z) < 4.5, f"mean {x.mean():.3f}, {z:.0f} standard errors from zero"
def test_frequency():
    "Four times as many hedges halves the spread"
    q = hedge_pnl(100,100,.5,.03,.2,.2,20,8000,1).std()/hedge_pnl(100,100,.5,.03,.2,.2,80,8000,2).std(); assert 1.75 < q < 2.25, f"ratio {q:.2f}, expected about 2"
def test_vol_gap():
    "Selling at 20 and realising 30 loses about the price difference"
    x = hedge_pnl(100,100,.5,.03,.2,.3,120,8000,3).mean(); e = fl.bs_price(100,100,.5,.03,.2)-fl.bs_price(100,100,.5,.03,.3); assert abs(x/np.exp(.015)-e) < .15, f"mean {x:.2f}, expected about {e:.2f}"
`, `import numpy as np
import filtration as fl

def hedge_pnl(S0, K, T, r, sig_imp, sig_real, n, paths=10000, seed=0):
    rng = np.random.default_rng(seed)
    dt = T/n
    S = np.full(paths, float(S0))
    delta = fl.bs_greeks(S, K, T, r, sig_imp)["delta"]
    cash = fl.bs_price(S0, K, T, r, sig_imp) - delta*S
    for i in range(1, n + 1):
        S = S*np.exp((r - .5*sig_real**2)*dt + sig_real*np.sqrt(dt)*rng.standard_normal(paths))
        cash = cash*np.exp(r*dt)
        if i < n:
            new = fl.bs_greeks(S, K, T - i*dt, r, sig_imp)["delta"]
            cash -= (new - delta)*S
            delta = new
    return cash + delta*S - np.maximum(S - K, 0)
`, 'Keep two accounts: shares and cash. Cash starts at the premium minus the cost of the first delta, grows at $r$, and pays for every change in delta.'),
 code('bs8', 4, 'Greeks', 'Debug: Greeks that fail the PDE', 'One of these Greeks has a wrong sign inside it and another has the wrong scaling. Prices are fine. Use $\\Theta+\\tfrac12\\sigma^2S^2\\Gamma+rS\\Delta-rV=0$ and finite differences to find them.', `import numpy as np
from scipy.stats import norm

def put_greeks(S, K, T, r, s):
    d1 = (np.log(S/K) + (r + s*s/2)*T)/(s*np.sqrt(T)); d2 = d1 - s*np.sqrt(T)
    return {
        "price": K*np.exp(-r*T)*norm.cdf(-d2) - S*norm.cdf(-d1),
        "delta": norm.cdf(d1) - 1,
        "gamma": norm.pdf(d1)/(S*s*np.sqrt(T)),
        "vega": S*norm.pdf(d1)*T,
        "theta": -S*norm.pdf(d1)*s/(2*np.sqrt(T)) - r*K*np.exp(-r*T)*norm.cdf(-d2),
    }
`, `import numpy as np
_a = (105., 100., .7, .04, .25); _g = put_greeks(*_a); _h = 1e-4
_p = lambda *x: put_greeks(*x)["price"]
def _d(i):
    u, v = list(_a), list(_a); u[i] += _h; v[i] -= _h; return (_p(*u)-_p(*v))/(2*_h)
def test_delta():
    "Delta matches a finite difference"
    assert abs(_g["delta"]-_d(0)) < 1e-6
def test_vega():
    "Vega matches a finite difference"
    assert abs(_g["vega"]-_d(4)) < 1e-4, f"formula {_g['vega']:.3f}, finite difference {_d(4):.3f}"
def test_theta():
    "Theta matches minus dV/dT"
    assert abs(_g["theta"]+_d(2)) < 1e-4, f"formula {_g['theta']:.3f}, finite difference {-_d(2):.3f}"
def test_pde():
    "The Black-Scholes equation holds"
    S,K,T,r,s = _a; assert abs(_g["theta"]+.5*s*s*S*S*_g["gamma"]+r*S*_g["delta"]-r*_g["price"]) < 1e-9
`, `import numpy as np
from scipy.stats import norm

def put_greeks(S, K, T, r, s):
    d1 = (np.log(S/K) + (r + s*s/2)*T)/(s*np.sqrt(T)); d2 = d1 - s*np.sqrt(T)
    return {
        "price": K*np.exp(-r*T)*norm.cdf(-d2) - S*norm.cdf(-d1),
        "delta": norm.cdf(d1) - 1,
        "gamma": norm.pdf(d1)/(S*s*np.sqrt(T)),
        "vega": S*norm.pdf(d1)*np.sqrt(T),                                                          # sqrt(T), not T
        "theta": -S*norm.pdf(d1)*s/(2*np.sqrt(T)) + r*K*np.exp(-r*T)*norm.cdf(-d2),                 # plus for a put
    }
`, 'The PDE test involves theta, gamma and delta. Which Greek does it leave out?'),
 open('bs9', 'model use', 'A client wants to buy a two-year European call on a stock that has never had listed options. The desk uses Black-Scholes with one-year historical volatility of 24%. Write a one-page note (up to 250 words) on how you would set the volatility, what could go wrong, and what you would charge for it.', ['Explains that future and not past volatility matters', 'Uses comparable companies or an index-relative estimate', 'Quantifies the effect of a volatility error through vega', 'Discusses hedging without listed options, including jumps, gaps and dividends', 'Proposes a bid-offer or reserve linked to the uncertainty', 'Avoids false precision'], 'Volatility must be a view of the next two years. Start from several estimates: this stock over 1, 3 and 5 years, listed peers’ implied volatility at the longest available expiry, and the ratio of this stock’s historical volatility to theirs. Suppose they span 22% to 32%. For an at-the-money two-year call on a stock at 100, vega is about 53 per 1.00, so each volatility point is worth about 0.53 and the range is worth about 5.3 on a price near 17: the uncertainty is a third of the price. With no listed options we cannot hedge vega. We can only delta-hedge and earn or lose the difference between sold and realised volatility. We are exposed to earnings gaps, a takeover (which can end volatility overnight) and dividend changes. I would centre on about 27%, offer near 31%, cap the size by the loss at 40% realised volatility, and hold a reserve that is released as volatility is realised. I would tell the client that the price reflects hedging uncertainty and is not a forecast.')],

'monte-carlo': [
 mc('mc1', 1, 'standard error', 'You want one more correct decimal digit from a plain Monte Carlo price. You need about', ['100 times as many paths', '10 times as many paths', 'twice as many paths', '100 times as many time steps'], 'The error falls like $1/\\sqrt n$, so a factor of 10 in error costs a factor of $10^2$ in work.'),
 mc('mc2', 1, 'bias and variance', 'Euler time-stepping with 4 steps and 10 million paths gives 7.21 ± 0.004. The exact value is 7.30. The remedy is', ['more time steps, because the error is bias', 'more paths, because the interval is too wide', 'a different seed, because this one was unlucky', 'antithetic variates, because they remove bias'], 'The gap is 22 half-widths. No amount of sampling fixes a biased scheme.'),
 mc('mc3', 1, 'variance reduction', 'Antithetic variates would be *harmful* for', ['a straddle struck at the forward', 'a call', 'a put', 'a forward contract'], 'A payoff that is symmetric in $Z$ gives nearly identical values at $Z$ and $-Z$. The pair carries little more information than one draw but costs two.'),
 num('mc4', 'standard error', 'A pilot run of 10,000 paths gives a standard error of 0.12. How many paths are needed for a 95% half-width of 0.05? Answer in thousands.', 10 * (1.96 * .12 / .05) ** 2, 3, 'The needed standard error is $0.05/1.96=0.02551$. $n=10{,}000\\,(0.12/0.02551)^2\\approx221{,}000$.'),
 num('mc5', 'variance reduction', 'A control variate has correlation 0.95 with the payoff. By what factor does the optimal control reduce the variance?', 1 / (1 - .95 ** 2), .1, '$1/(1-0.95^2)=1/0.0975=10.3$.'),
 ex('mc6', 'variance reduction', 'Write the optimal control-variate coefficient $b^*$ in terms of the correlation `c`, the payoff standard deviation `a` and the control’s standard deviation `b`.', ['c', 'a', 'b'], v => v.c * v.a / v.b, 'c*a/b', '$b^*=\\Cov(X,Y)/\\Var(X)=\\rho\\sigma_Y\\sigma_X/\\sigma_X^2=\\rho\\sigma_Y/\\sigma_X$.'),
 code('mc7', 3, 'Monte Carlo', 'Down-and-out call with an honest error', 'Write `down_out_call(S, K, B, T, r, sigma, steps, n, seed)` for a call that is cancelled if the price is at or below `B` at **any monitoring date** (each of the `steps` dates after time 0). Simulate exactly in logs. Return `(price, stderr)`.', `import numpy as np

def down_out_call(S, K, B, T, r, sigma, steps, n, seed=0):
    ...
    return price, stderr
`, `import numpy as np, filtration as fl
def test_no_barrier():
    "A barrier near zero gives the plain call"
    p, e = down_out_call(100,100,1e-6,1,.05,.2,12,100000,1); assert abs(p-fl.bs_price(100,100,1,.05,.2)) < 4*e, f"{p:.3f} +/- {e:.3f}"
def test_reference():
    "Matches an independent high-precision estimate"
    g = np.random.default_rng(99); x = np.cumsum((.05-.03125)/12+.25*np.sqrt(1/12)*g.standard_normal((400000,12)),axis=1); y = np.exp(-.05)*np.maximum(100*np.exp(x[:,-1])-100,0)*(100*np.exp(x.min(1))>90); p, e = down_out_call(100,100,90,1,.05,.25,12,100000,1); assert abs(p-y.mean()) < 4*np.hypot(e, y.std()/np.sqrt(4e5)), f"got {p:.3f}, reference {y.mean():.3f}"
def test_monotone():
    "More frequent monitoring lowers the price"
    assert down_out_call(100,100,92,1,.05,.25,250,30000,1)[0] < down_out_call(100,100,92,1,.05,.25,4,30000,1)[0]
def test_stderr():
    "The standard error shrinks like the square root of n"
    r = down_out_call(100,100,90,1,.05,.25,12,10000,1)[1]/down_out_call(100,100,90,1,.05,.25,12,160000,2)[1]; assert 3.6 < r < 4.4, f"ratio {r:.2f}, expected 4"
`, `import numpy as np

def down_out_call(S, K, B, T, r, sigma, steps, n, seed=0):
    rng = np.random.default_rng(seed); dt = T/steps
    x = np.cumsum((r - .5*sigma**2)*dt + sigma*np.sqrt(dt)*rng.standard_normal((n, steps)), axis=1)
    path = S*np.exp(x)
    alive = (path > B).all(axis=1)
    y = np.exp(-r*T)*np.maximum(path[:, -1] - K, 0)*alive
    return y.mean(), y.std(ddof=1)/np.sqrt(n)
`, 'Build all the paths, then a Boolean array `alive` with one entry per path.'),
 code('mc8', 4, 'standard error', 'Debug: an error bar that lies', 'The price is right. The reported standard error is wrong, and users trust it. Fix the standard error (the estimator itself must not change).', `import numpy as np

def mc_antithetic(S, K, T, r, sigma, n, seed=0):
    z = np.random.default_rng(seed).standard_normal(n//2)
    z = np.concatenate([z, -z])
    pay = np.exp(-r*T)*np.maximum(S*np.exp((r-.5*sigma**2)*T + sigma*np.sqrt(T)*z) - K, 0)
    return pay.mean(), pay.std(ddof=1)/np.sqrt(n)
`, `import numpy as np, filtration as fl
def test_price_unchanged():
    "The estimate is still the antithetic mean"
    z = np.random.default_rng(3).standard_normal(500); f = lambda z: np.exp(-.05)*np.maximum(100*np.exp(.03+.2*z)-105,0); assert abs(mc_antithetic(100,105,1,.05,.2,1000,3)[0]-.5*(f(z)+f(-z)).mean()) < 1e-10
def test_honest():
    "The reported error matches the spread across 400 independent runs"
    r = np.array([mc_antithetic(100,90,1,.05,.2,2000,s) for s in range(400)]); q = r[:,1].mean()/r[:,0].std(); assert .9 < q < 1.1, f"reported error is {q:.2f} times the true one"
`, `import numpy as np

def mc_antithetic(S, K, T, r, sigma, n, seed=0):
    z = np.random.default_rng(seed).standard_normal(n//2)
    f = lambda z: np.exp(-r*T)*np.maximum(S*np.exp((r-.5*sigma**2)*T + sigma*np.sqrt(T)*z) - K, 0)
    pair = 0.5*(f(z) + f(-z))                         # each pair is one independent observation
    return pair.mean(), pair.std(ddof=1)/np.sqrt(len(pair))
`, 'Which numbers in `pay` are independent of each other?'),
 open('mc9', 'model use', 'You are asked to price a one-year autocallable note on a single stock: it redeems early at 104 if the stock is above its starting level on any quarterly date. Otherwise at maturity it pays 100, unless the stock has fallen more than 40%, in which case the investor bears the loss. Describe your Monte Carlo design and your validation plan **before** writing code.', ['States the simulation dates and shows that four exact steps suffice under GBM', 'Discounts each path from its own payment date', 'Chooses a sensible control variate or variance reduction', 'Lists limiting cases with known answers', 'Discusses model risk: skew, credit risk of the issuer, dividends', 'Sets a target error in relation to the margin on the note'], 'Observation dates are quarterly, so under GBM or a deterministic term structure four exact lognormal steps per path are enough, with no time-stepping bias. For each path, find the first date with $S\\ge S_0$ and pay 104 discounted from that date. Otherwise pay 100, or $100\\,S_T/S_0$ if $S_T<60$. Report the mean, the standard error, and the distribution of redemption dates. Controls: the discounted stock price, and a 60-strike put plus digital on the final date, both with closed forms. Limiting cases: a redemption trigger of zero gives certain redemption at the first date, so the price is $104e^{-r/4}$. An infinite trigger with no loss barrier gives a zero-coupon bond. With only the final date it becomes a digital minus a put structure with a Black-Scholes price. Zero volatility is deterministic. Model risk: the short put is 40% out of the money, so a flat volatility misprices it. Use the implied volatility at that strike or a local volatility model and report the difference. Add the issuer’s credit spread and dividends. Target a standard error of about a tenth of the issue margin.')],

validation: [
 mc('va1', 1, 'verification', 'Your pricer matches Black-Scholes to 12 decimals, but the desk loses money hedging with it. This is a failure of', ['validation: the model does not suit the purpose', 'verification: the code does not solve the model', 'convergence: the grid is too coarse', 'precision: 12 decimals are not enough'], 'The code solves its equations. The equations do not describe the market well enough for this use.'),
 mc('va2', 1, 'choice of tests', 'A Black-Scholes implementation omits $\\tfrac12\\sigma^2$ in $d_1$ for calls and puts alike. Which test will **not** detect it?', ['Put-call parity', 'The published Hull example', 'The PDE residual', 'Comparison with a converged binomial tree'], 'Parity needs only $\\Phi(x)+\\Phi(-x)=1$, so call and put errors cancel.'),
 mc('va3', 1, 'convergence', 'Errors at step sizes $h$, $h/2$ and $h/4$ are 0.080, 0.0201 and 0.0050. The method has order', ['2', '1', '0.5', '4'], 'Each halving divides the error by 4, and $\\log_2 4=2$.'),
 num('va4', 'Richardson extrapolation', 'A second-order method gives 10.40 at step $h$ and 10.10 at $h/2$. What is the Richardson-extrapolated value?', (4 * 10.1 - 10.4) / 3, .002, '$(4\\times10.10-10.40)/3=10.00$.'),
 num('va5', 'convergence', 'A binomial tree with 200 steps takes 4 milliseconds, with work proportional to $n^2$. Its error is 0.010, falling like $1/n$. Estimate the time in **milliseconds** for an error of 0.001.', 400, 5, 'You need 10 times the steps, which is 100 times the work: 400 ms.'),
 ex('va6', 'Richardson extrapolation', 'Two runs of an order-$p$ method give `a` at step $h$ and `b` at step $h/2$. Write the extrapolated value.', ['a', 'b', 'p'], v => (2 ** v.p * v.b - v.a) / (2 ** v.p - 1), '(2^p*b - a)/(2^p - 1)', 'Eliminate $C$ from $a=V+Ch^p$ and $b=V+Ch^p/2^p$.'),
 code('va7', 3, 'choice of tests', 'Write tests that catch the bugs', 'This time **you** write the tests. Complete `check(price)`, which receives a function `price(S, K, T, r, sigma, kind)` and must return `True` if it is a correct Black-Scholes pricer and `False` otherwise. The grader runs it on one correct and six faulty pricers.', `import numpy as np

def check(price):
    """True only if price(S, K, T, r, sigma, kind) is Black-Scholes. kind is 'call' or 'put'."""
    # do not call a library pricer: use published values, parity, limits, the PDE...
    return True
`, `import numpy as np
from scipy.stats import norm as _n
def _mk(bug=None):
    def f(S,K,T,r,s,kind="call"):
        w = 1 if kind=="call" else -1; T_ = T*365/252 if bug=="time" else T; D = np.exp(-r*T_)
        d1 = (np.log(S/K)+(r+(-.5 if bug=="sign" else .5)*s*s)*T_)/(s*np.sqrt(T_)); d2 = d1-s*np.sqrt(T_)
        if bug=="rate" : D = 1/(1+r*T_)
        if bug=="put" and w<0: return max(K*D*_n.cdf(-d2)-S*_n.cdf(-d1), K-S)
        if bug=="log10": d1 = d1+(np.log10(S/K)-np.log(S/K))/(s*np.sqrt(T_)); d2 = d1-s*np.sqrt(T_)
        if bug=="deep": d1 = min(max(d1,-2),2); d2 = min(max(d2,-2),2)
        return w*(S*_n.cdf(w*d1)-K*D*_n.cdf(w*d2))
    return f
def _run(b):
    try: return bool(check(_mk(b)))
    except AssertionError: return False
def test_accepts_correct():
    "Accepts a correct pricer"
    assert _run(None), "your check rejects a correct implementation: loosen a tolerance?"
def test_sign():
    "Rejects a wrong sign on half the variance"
    assert not _run("sign")
def test_time():
    "Rejects a wrong day count"
    assert not _run("time")
def test_rate():
    "Rejects simple in place of continuous discounting"
    assert not _run("rate")
def test_put():
    "Rejects a put floored at intrinsic value"
    assert not _run("put")
def test_log():
    "Rejects log base 10"
    assert not _run("log10")
def test_deep():
    "Rejects a pricer that is only right near the money"
    assert not _run("deep")
`, `import numpy as np

def check(price):
    if round(price(42, 40, .5, .10, .20, "call"), 2) != 4.76 or round(price(42, 40, .5, .10, .20, "put"), 2) != 0.81:
        return False
    # a deep in-the-money call is worth S - K exp(-rT). S and K exp(-rT) each solve the PDE, so parity and the PDE cannot test this
    if abs(price(100, 20, 1.5, .06, .25, "call") - (100 - 20*np.exp(-.09))) > 1e-6:
        return False
    for S, K in ((100, 60), (100, 100), (100, 170)):
        T, r, s = 1.5, .06, .25
        if abs(price(S, K, T, r, s, "call") - price(S, K, T, r, s, "put") - S + K*np.exp(-r*T)) > 1e-8:
            return False
        for kind in ("call", "put"):
            h, k = 1e-2*S, 1e-4
            v = lambda S, T: price(S, K, T, r, s, kind)
            f = lambda h: (v(S+h, T) - 2*v(S, T) + v(S-h, T))/h**2*.5*s*s*S*S + r*S*(v(S+h, T) - v(S-h, T))/(2*h)
            pde = -(v(S, T+k) - v(S, T-k))/(2*k) + (4*f(h/2) - f(h))/3 - r*v(S, T)
            if abs(pde) > 1e-3:
                return False
    return True
`, 'Which bugs change the call and the put consistently? Which appear only far from the money, where a limit is known exactly? Combine tests that fail for different reasons.'),
 code('va8', 4, 'convergence', 'Debug: a solver of the wrong order', 'This explicit finite-difference pricer converges, but its error falls at first order in the space step where theory says second. The interior scheme is fine. Find what limits the accuracy.', `import numpy as np

def fd_call(S0, K, T, r, sigma, m):
    """Explicit scheme in log-price with m space intervals."""
    x = np.linspace(np.log(S0) - 1.5, np.log(S0) + 1.5, m + 1)
    dx = x[1] - x[0]
    n = int(np.ceil(T*sigma**2/(0.4*dx**2))); dt = T/n
    s = np.exp(x); v = np.maximum(s - K, 0)
    a = .5*sigma**2/dx**2; b = (r - .5*sigma**2)/(2*dx)
    for j in range(n):
        new = v.copy()
        new[1:-1] = v[1:-1] + dt*((a - b)*v[:-2] - (2*a + r)*v[1:-1] + (a + b)*v[2:])
        new[-1] = s[-1] - K*np.exp(-r*(j + 1)*dt)
        v = new
    return v[int((np.log(S0) + 0.004 - x[0])/dx)]
`, `import numpy as np, filtration as fl
_e = lambda m: abs(fd_call(100,100,.5,.04,.25,m) - fl.bs_price(100,100,.5,.04,.25))
def test_accuracy():
    "Error below 0.01 with 151 intervals"
    assert _e(151) < .01, f"error {_e(151):.4f}"
def test_order():
    "Order close to 2 on grids where S0 falls between nodes"
    m = np.array([51, 101, 201]); p = -np.polyfit(np.log(m), np.log([_e(k) for k in m]), 1)[0]; assert 1.6 < p < 2.5, f"measured order {p:.2f}"
`, `import numpy as np

def fd_call(S0, K, T, r, sigma, m):
    x = np.linspace(np.log(S0) - 1.5, np.log(S0) + 1.5, m + 1)
    dx = x[1] - x[0]
    n = int(np.ceil(T*sigma**2/(0.4*dx**2))); dt = T/n
    s = np.exp(x); v = np.maximum(s - K, 0)
    a = .5*sigma**2/dx**2; b = (r - .5*sigma**2)/(2*dx)
    for j in range(n):
        new = v.copy()
        new[1:-1] = v[1:-1] + dt*((a - b)*v[:-2] - (2*a + r)*v[1:-1] + (a + b)*v[2:])
        new[-1] = s[-1] - K*np.exp(-r*(j + 1)*dt)
        v = new
    from scipy.interpolate import CubicSpline
    return float(CubicSpline(x, v)(np.log(S0)))       # taking the nearest node costs a whole order; interpolate instead
`, 'The solution on the grid can be excellent while the number you *read off* it is not. Where is $S_0$ relative to the nodes?'),
 open('va9', 'validation report', 'Write a one-page validation summary for the Monte Carlo pricer from the lesson on Monte Carlo, as if for an independent reviewer. Use the six headings from this lesson. Include real numbers from code you have run.', ['Covers purpose and scope, including exclusions', 'Lists assumptions with evidence', 'Reports benchmark, coverage and convergence results with numbers', 'Identifies the inputs to which the price is most sensitive', 'States limitations and withdrawal criteria', 'Every number can be reproduced: seed, sample size and code reference'], 'A strong answer reads like this. **Purpose:** European and Asian options on a non-dividend index. Not for American exercise or barriers with continuous monitoring. **Assumptions:** GBM with constant volatility (evidence against: excess kurtosis 12, volatility clustering). **Verification:** price 8.0203 ± 0.0262 against 8.0214 exact (200,000 terminal prices, seed 11). Coverage of the 95% interval 93.0% over 400 seeds, within its own error of ±2.1 points. Convergence order −0.49 against −0.5. **Sensitivity:** vega 0.40 per point, so an error of two volatility points outweighs the sampling error by a factor of about 60. **Performance:** compared with SPY quotes, a single volatility cannot match strikes 250 and 350 at the same time (35% against 18.5%). **Limitations:** withdraw if used with a flat volatility for strikes more than one standard deviation from the forward.')],

'implied-volatility': [
 mc('iv1', 1, 'implied volatility', 'Implied volatility is best described as', ['the volatility that makes Black-Scholes match the market price: a way of quoting it', 'the market’s forecast of realised volatility', 'the historical volatility of the option price', 'the volatility under the real-world measure'], 'It is defined by inversion. It *contains* a forecast along with risk premia, and depends on the model used for inversion.'),
 mc('iv2', 1, 'smile', 'Put and call implied volatilities at the same strike differ by 3 points across all strikes. The first thing to check is', ['the forward price: rate, dividends and spot timing', 'whether puts are in greater demand', 'the root-finding tolerance', 'whether the smile is steep that day'], 'Parity forces them to agree when the forward is right (for European options). A consistent gap points to a wrong dividend yield, a wrong rate or a stale spot.'),
 mc('iv3', 1, 'risk-neutral density', 'Quoted call prices at strikes 95, 100 and 105 are 8.0, 5.5 and 2.5 (executable, no costs). This implies', ['an arbitrage: the butterfly has a negative price', 'a very skewed but valid distribution', 'zero volatility', 'nothing, because only three strikes are given'], '$8.0-2(5.5)+2.5=-0.5<0$. You are paid to take a position that never loses. Prices must be convex in strike.'),
 num('iv4', 'implied volatility', 'A six-month at-the-money-forward call costs 6.0 on a forward of 100 with negligible interest. Estimate its implied volatility in **percent** with the rule $\\sigma\\approx2.5\\,C/(F\\sqrt T)$.', 2.5 * 6 / (100 * Math.sqrt(.5)) * 100, .5, '$2.5\\times6/(100\\times0.7071)=21.2\\%$. The exact answer is 21.3%.'),
 num('iv5', 'risk-neutral density', 'With $r=0$, calls at strikes 98, 100, 102 cost 6.10, 5.00, 4.02. Estimate the risk-neutral **density** at 100.', (6.1 - 10 + 4.02) / 4, .0006, '$(6.10-2(5.00)+4.02)/2^2=0.12/4=0.030$ per unit of price.'),
 ex('iv6', 'risk-neutral density', 'Write the risk-neutral probability $\\Q(S_T>K)$ from two call prices `a` at strike $K-h$ and `b` at strike $K+h$, with rate `r` and expiry `T`.', ['a', 'b', 'h', 'r', 'T'], v => Math.exp(v.r * v.T) * (v.a - v.b) / (2 * v.h), 'exp(r*T)*(a-b)/(2*h)', '$\\Q(S_T>K)=-e^{rT}\\,\\partial C/\\partial K$, estimated by a central difference.'),
 code('iv7', 3, 'implied volatility', 'A robust implied-volatility solver', 'Write `implied_vol(price, S, K, T, r, kind)`. Try Newton from a sensible start. If a step leaves $[10^{-4},5]$ or vega is tiny, fall back to bisection. Return `nan` for prices outside the no-arbitrage bounds. You may use `fl.bs_price` and `fl.bs_greeks`, but not `fl.implied_vol`.', `import numpy as np
import filtration as fl

def implied_vol(price, S, K, T, r, kind="call", tol=1e-10):
    ...
`, `import numpy as np, filtration as fl
def test_no_shortcut():
    "Does not call the library solver"
    assert "fl.implied_vol" not in SOURCE
def test_round_trip():
    "Recovers volatility over a wide grid"
    for s in (.05, .2, .9):
        for K in (70, 100, 140):
            for T in (.1, 2):
                for k in ("call","put"):
                    p = fl.bs_price(100,K,T,.03,s,k); w = 1 if k=="call" else -1; intr = max(w*(100-K*np.exp(-.03*T)),0)
                    if p-intr > 1e-5: g = implied_vol(p,100,K,T,.03,k); assert g is not None and abs(g-s) < 1e-5, f"K={K} T={T} {k}: got {g}, true {s}"
def test_rejects():
    "Returns nan for impossible prices"
    assert np.isnan(implied_vol(5,100,80,1,.03)) and np.isnan(implied_vol(120,100,80,1,.03))
`, `import numpy as np
import filtration as fl

def implied_vol(price, S, K, T, r, kind="call", tol=1e-10):
    w = 1 if kind == "call" else -1
    D = K*np.exp(-r*T)
    lower, upper = max(w*(S - D), 0), (S if w == 1 else D)
    if not lower < price < upper:
        return np.nan
    lo, hi = 1e-4, 5.0
    s = min(max(2.5*price/(S*np.sqrt(T)), 0.05), 1.0)
    for _ in range(200):
        diff = fl.bs_price(S, K, T, r, s, kind) - price
        if abs(diff) < tol: return s
        if diff > 0: hi = s
        else: lo = s
        vega = fl.bs_greeks(S, K, T, r, s, kind)["vega"]
        new = s - diff/vega if vega > 1e-8 else -1.0
        s = new if lo < new < hi else 0.5*(lo + hi)       # Newton inside the bracket, bisection otherwise
        if hi - lo < 1e-13: return s
    return s
`, 'Keep a bracket at all times. After each evaluation you know on which side of the root you are, so update one end. Accept the Newton step only if it stays inside.'),
 code('iv8', 4, 'data cleaning', 'Debug: a smile built on bad quotes', 'This function should return a clean out-of-the-money smile. Three decisions are wrong: how it treats dead quotes, which side it uses at each strike, and the time unit. Fix them. `df` has columns `strike, bid, ask, type`.', `import numpy as np, pandas as pd
import filtration as fl

def smile(df, F, days, r=0.0):
    """Series of implied volatility by strike, using out-of-the-money options with live quotes.
    F is the forward; price with S = F*exp(-r*T)."""
    T = days/252                                  # calendar days to expiry are given
    S = F*np.exp(-r*T)
    out = {}
    for _, q in df.iterrows():
        mid = (q.bid + q.ask)/2
        if (q.type == "call") == (q.strike < F):
            out[q.strike] = fl.implied_vol(mid, S, q.strike, T, r, q.type)
    return pd.Series(out).sort_index()
`, `import numpy as np, pandas as pd, filtration as fl
def _chain():
    F, T = 100., 90/365; K = np.arange(70., 131., 5); v = lambda k: .2 - .4*np.log(k/F); rows = []
    for k in K:
        for t in ("call","put"):
            m = fl.bs_price(F,k,T,0,v(k),t); rows.append((k, max(m-.01,0.), m+.01, t))
    rows += [(60.,0.,.5,"put"), (145.,0.,.4,"call")]; return pd.DataFrame(rows, columns=["strike","bid","ask","type"]), v
def test_recovers():
    "Recovers the true smile"
    d, v = _chain(); s = smile(d,100.,90); k = [x for x in s.index if 75 <= x <= 125]; e = max(abs(s[x]-v(x)) for x in k); assert e < .004, f"largest error {e*100:.1f} volatility points"
def test_dead():
    "Drops quotes with a zero bid"
    s = smile(_chain()[0],100.,90); assert 60. not in s.index and 145. not in s.index, "a zero bid means there is no market"
def test_side():
    "Uses out-of-the-money options"
    d, _ = _chain(); d.loc[(d.type=="call")&(d.strike<100),["bid","ask"]] += 3; e = smile(d,100.,90); assert abs(e[80.]-(.2-.4*np.log(.8))) < .01, "in-the-money calls are leaking in below the forward"
`, `import numpy as np, pandas as pd
import filtration as fl

def smile(df, F, days, r=0.0):
    T = days/365                                                # calendar days over a calendar year
    S = F*np.exp(-r*T)
    out = {}
    for _, q in df[df.bid > 0].iterrows():                      # no bid, no market
        if (q.type == "call") == (q.strike >= F):               # calls above the forward, puts below
            out[q.strike] = fl.implied_vol((q.bid + q.ask)/2, S, q.strike, T, r, q.type)
    return pd.Series(out).sort_index()
`, 'Check each decision separately: print which strikes and types survive, then compare the at-the-money level with 20%.'),
 open('iv9', 'options research', 'An article claims: "Options imply a 12% chance that SPY falls below 250 by January, so the market expects a crash one time in eight." The implied density in this lesson gives a similar number. Write a rebuttal or defence in up to 250 words.', ['Distinguishes risk-neutral from real-world probability', 'Explains why the bias goes in a particular direction', 'Puts 250 in context: −20% over 6.5 months at the prevailing volatility', 'Notes the estimation uncertainty from smoothing and the forward', 'Suggests how to estimate the real-world probability'], 'The calculation is reasonable and the sentence drawn from it is not. The implied density gives about 12% for a finish below 250, a fall of 20% from 312. But that is a probability under the pricing measure. It equals the price of a claim paying 1 below 250, and investors overpay for such claims relative to their frequency, because money is worth more to them in a crash. So 12% is best read as "the cost of insuring one dollar in that state is about 12 cents". The physical probability is probably lower. A check: with at-the-money volatility of 25%, a fall of 20% in 0.54 years is about 1.2 standard deviations, so even a plain lognormal gives 14%. That says the number mostly reflects a **high level of volatility** in July 2020 and not a special belief in a crash. It is also a statement about finishing below 250, not touching it. To estimate the real-world probability, use the historical frequency of 6-month falls of 20% conditional on a VIX near 28, or apply a pricing kernel estimated from past option returns, and report the range. Finally, the 12% depends on how the smile was smoothed. I would quote 11 to 14%.')],
};
export const CASE_QS = {
 'case-options': [open('co1', 'options research', 'Post your comparison of the two smiles: state your prediction, the result, and one conclusion that would change on a trading-day clock.', ['The prediction was written before running the code', 'Reports slopes for both expiries', 'Explains the similarity in standard-deviation units', 'Recomputes the short volatility on the 5/252 clock', 'Separates jump risk from slow volatility changes'], 'Slopes near the money are about −1.4 volatility per unit of log-strike at 8 days and −0.56 at 197 days. In units of standard deviations, the ratio of the −2 sd volatility to the at-the-money volatility is 1.46 and 1.57, much closer. On a trading-day clock the 8-day at-the-money volatility rises from 18.9% to about 19.9%, so any claim about the *level* gap between the expiries changes, while the slope comparison barely moves. Continuous stochastic volatility generates a skew that fades at short horizons. A persistent short-dated skew needs jumps, or volatility that moves very fast.')],
 'case-equity-returns': [open('ce1', 'stylised facts', 'Report your results for extension 1 or 2, with a table and an interpretation of at most 150 words.', ['Non-overlapping periods or a correct simulation null', 'The table includes sample sizes', 'Discusses the sampling error of kurtosis or correlation', 'The conclusion is proportionate to the evidence'], 'Annualised weekly volatility is within three points of the daily figure for all eight stocks. Excess kurtosis falls for seven of them (AAPL 5.9 to 1.1, NVDA 6.7 to 1.0) but stays at 8.3 for WMT. With 260 weeks, the standard error of kurtosis under normality is $\\sqrt{24/260}=0.30$ and much larger under fat tails. For the rolling correlation, simulate under constant correlation, record the range of the average in each simulation and compare 0.00 to 0.48 with that distribution. If the observed range exceeds nearly all of the simulated ranges, constancy is rejected.')],
 'case-factors': [open('cf1', 'factor models', 'Answer extension 2: how many industry alphas are significant, how many would you expect by chance, and what do you conclude?', ['Runs twelve regressions with robust standard errors', 'States the expected number under the null (0.6 of 12)', 'Mentions that the tests are correlated', 'Suggests a joint test', 'Avoids a trading recommendation'], 'At 5% you expect $12\\times0.05=0.6$ false positives if all alphas are zero. With Newey-West errors (6 lags) five of the twelve exceed 1.96 in absolute value: Other (−4.5), Health (+3.9), Durables (−2.2), Non-durables (+2.0) and Business equipment (+2.0). Three of those are borderline. The three-factor model does not price industries fully, a known weakness. Because industry residuals are correlated, the individual tests are not independent. The right tool is a joint test that all alphas are zero (Gibbons, Ross and Shanken, 1989). Even a rejection does not provide a strategy: alphas estimated in sample over 68 years shrink out of sample.')],
 'case-portfolio': [open('cp1', 'portfolio optimisation', 'Answer extension 1. Report the Sharpe ratio, turnover and largest weight of the shrunk maximum-Sharpe portfolio, and explain the change.', ['Shrinks means towards the cross-sectional average', 'Uses only past data at each date', 'Reports all three statistics next to the originals', 'Explains the link to estimation error', 'Comments on statistical uncertainty in the difference'], 'Replacing $m$ by $0.5m+0.5\\bar m$ pulls the weights towards those of the minimum-variance portfolio, because with equal means the tangency and minimum-variance portfolios coincide. With the code from this case, 50% shrinkage raises the Sharpe ratio from 0.16 to 0.24, cuts turnover from 21.9 to 7.8 a year and the largest weight from 32 to 16. That is a clear improvement and still far below equal weights (0.47). The interpretation: raw average returns contain so little information that ignoring half of it helps. Do not tune the shrinkage on this table: 80% gives 0.43 and 95% gives 0.23, and with a standard error of about 0.13 on each Sharpe ratio such a jagged pattern is mostly noise.')],
 'case-volatility': [open('cv1', 'volatility', 'Answer extension 1. Implement GJR-GARCH, report QLIKE against GARCH(1,1) with a t-statistic, and say whether you would switch.', ['Correct recursion, with the indicator on lagged negative returns', 'Constraint on persistence: alpha + beta + gamma/2 < 1', 'Out-of-sample comparison on identical days', 'Uses an autocorrelation-robust t-statistic', 'The decision refers to the purpose and not only to the loss'], 'The recursion is $h_t=\\omega+(\\alpha+\\gamma\\mathbf 1_{\\{r_{t-1}<0\\}})r_{t-1}^2+\\beta h_{t-1}$ with persistence $\\alpha+\\beta+\\gamma/2$ under symmetric shocks. On this sample $\\gamma\\approx0.2$ and $\\alpha$ falls to nearly zero: only down days raise the forecast. Re-estimating every 1,000 days, QLIKE improves from −8.500 to −8.533 with a t-statistic of about 2.2, a real but modest gain. Whether to switch depends on the use: for a tail limit the gain is worthwhile, because risk responds to the right kind of day. For a volatility-targeted fund, compare turnover first.')],
 'case-screening': [open('cs1', 'screening', 'Answer extension 3: design the test needed before claiming that the quality score predicts returns.', ['Point-in-time data: uses filing dates, not fiscal year-ends', 'Includes delisted companies', 'Defines portfolio formation, holding period and weighting before looking', 'Controls for known factors and industry', 'Accounts for costs and for the number of variants tried', 'Specifies a pass or fail rule in advance'], 'Use a database that includes every company in the investable universe **at each past date**, delisted ones included, with fundamentals dated by filing. Each June, compute the score from filings already public, form value-weighted quintiles within peer groups, hold for a year, and include delisting returns. The primary outcome is the alpha of the top-minus-bottom portfolio after the market, size, value and profitability factors, net of costs, with Newey-West standard errors. Declare before running: one score definition, one holding period, one success criterion (for example $t>3$ over the full sample and a positive alpha in each half). List every variant tried. Keep the last five years untouched for one final test. Biases to remove: survivorship, look-ahead from restated data, index-membership selection, multiple testing and small illiquid stocks.')],
};
import { BANK } from './bank.js';
export const QUESTIONS = { ...FIRST, ...BANK };
export const ALL = Object.entries({ ...QUESTIONS, ...CASE_QS }).flatMap(([lesson, qs]) => qs.map(q => ({ ...q, lesson })));
export const byId = Object.fromEntries(ALL.map(q => [q.id, q]));
