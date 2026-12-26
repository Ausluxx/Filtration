---
title: From a question to a defensible result
mins: 90
sum: The craft of a research project. Sharp questions, power before data, replication, a log of everything, and writing that lets others check you.
pre: inference, testing-repro, backtesting
out: Turn an interest into a testable hypothesis with a decision rule; Compute whether your data can answer it at all; Replicate a published result and write an honest report
read: harvey ~ How the profession is trying to repair its standards. | fpp ~ A model of clear applied writing. | french ~ The data for most replication projects. | ioannidis ~ The argument about false findings, free to read.
---
## Problem | Everything is significant and nothing is true

In 2005 John Ioannidis published a paper with the title "Why most published research findings are false". It used five lines of algebra. If few of the ideas that people test are true, if studies are small, and if only positive results are published, then most published positives are false. Finance has all three conditions, and in addition a financial interest in the answer.

You now have the tools to compute almost anything. This lesson is about the harder skill of deciding *what* to compute, *when* to stop, and *how* to report it so that a sceptical reader can follow. The six research projects in this course assume it.

## Mathematics | The arithmetic of belief

:::thm Probability that a significant finding is true
Let $\pi$ be the share of tested ideas that are true, $1-\beta$ the power and $\alpha$ the significance level:
$$\text{PPV}=\frac{\pi(1-\beta)}{\pi(1-\beta)+(1-\pi)\alpha}.$$
:::

With $\pi=10\%$, power 50% and $\alpha=5\%$: $0.05/(0.05+0.045)=53\%$. If power is 20%, 31%. If the researcher tries five versions and reports the best, $\alpha$ becomes about 23%.

:::def Minimum detectable effect
With standard error $s$, a two-sided 5% test and 80% power detect effects of at least about $2.8\,s$.
:::

:::def Decision rule
A statement written *before* the data are examined: "I will conclude X if quantity Q, computed in manner M on sample S, exceeds c. Otherwise I will conclude that these data do not support X."
:::

## Derivation | Three consequences

:::derive Where the 2.8 comes from
-- Reject if the estimate exceeds the critical value
$|\hat\theta|>1.96\,s$.
-- Ask for 80% probability if the truth is $\theta$
$\P(\hat\theta>1.96s)=\Phi\big(\tfrac\theta s-1.96\big)=0.8$, so $\tfrac\theta s-1.96=0.84$.
-- Conclude
$\theta=2.80\,s$. For a mean return with volatility $\sigma$ over $T$ years, $s=\sigma/\sqrt T$. A strategy with 10% volatility and 20 years of data: $s=2.2\%$, so only premia above 6.3% a year are reliably detected. Most real premia are smaller.
:::

:::derive The winner's curse
-- Suppose the true effect is half of what you can detect
$\theta=1.4s$. Power is $\Phi(1.4-1.96)=29\%$.
-- Look only at the significant cases
Then $\hat\theta>1.96s$ by selection, and
$$\E[\hat\theta\mid\hat\theta>1.96s]=\theta+s\frac{\varphi(0.56)}{1-\Phi(0.56)}=1.4s+1.19s=2.6s.$$
-- Read it
The published estimate is on average *1.85 times* the truth. Low power does not only miss effects. It exaggerates those it finds. A replication that finds half of the original effect is what you should expect.
:::

## Worked example | A project proposal on one page

**Question.** Do small US shares earn unusually high returns in January?

**Why it matters.** If yes, prices contain a predictable seasonal pattern, which is hard to explain as risk.

**Source to replicate.** Rozeff and Kinney (1976) for the January effect, Banz (1981) and Keim (1983) for its link to size.

**Hypothesis.** The mean of SMB in January is greater than in other months.

**Data.** Monthly SMB, 1949 to 2017, from Kenneth French's library.

**Method.** Difference of means with Newey-West errors. Split at the end of 1983, when the effect was widely known.

**Decision rule, fixed now.** The effect existed if the difference before 1984 has $t>3$. It persisted if the difference after 1983 exceeds *half* of the earlier one and has $t>2$.

**Power.** SMB has a monthly volatility near 3%. With 33 Januaries after 1983 the standard error is about $3/\sqrt{33}=0.52\%$, so effects above 1.5% are reliably detected.

**What would change my mind.** The effect disappears without the five largest Januaries.

## Experiment | Publish only what is significant

:::fig ppv

Lower the power and watch two things at once: more false findings, and larger exaggeration.

## Python | Carry out the proposal

```python Replication with the rule fixed in advance
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import filtration as fl
f = fl.load("french_monthly"); s = f.SMB*100; jan = (pd.PeriodIndex(s.index, freq="M").month == 1).astype(float); yr = pd.PeriodIndex(s.index, freq="M").year
def test(mask):
    o = fl.ols(s[mask], jan[mask], lags=6); return o["beta"][1], o["se"][1], o["t"][1]
a, b = test(yr <= 1983), test(yr >= 1984)
print("to 1983 : difference %.2f%%, se %.2f, t %.1f" % a); print("from 1984: difference %.2f%%, se %.2f, t %.1f" % b)
print("rule 1, the effect existed:", a[2] > 3, "   rule 2, it persisted:", b[0] > a[0]/2 and b[2] > 2)
m = pd.PeriodIndex(s.index, freq="M").month; plt.bar(np.arange(1, 13)-.2, [s[(m == k) & (yr <= 1983)].mean() for k in range(1, 13)], .4, label="1949 to 1983"); plt.bar(np.arange(1, 13)+.2, [s[(m == k) & (yr >= 1984)].mean() for k in range(1, 13)], .4, label="1984 to 2017"); plt.legend(); plt.xlabel("month"); plt.title("Average return of small minus big, %");
```

```python Robustness that was promised, and nothing else
J = s[jan == 1]; e, l = J[J.index.astype(str) < "1984"], J[J.index.astype(str) >= "1984"]; others = s[(jan == 0) & (yr <= 1983)]
print("early effect without its five largest Januaries: %.2f%% (all: %.2f%%)" % (e.sort_values()[:-5].mean() - others.mean(), a[0]))
print("other months tested by chance: largest |t| among the 11 others, early sample:", max(abs(fl.ols(s[yr <= 1983], (m[yr <= 1983] == k).astype(float), lags=6)["t"][1]) for k in range(2, 13)).round(1))
```

## Validation | Check the arithmetic of belief

```python Simulate a scientific field
rng = np.random.default_rng(0)
def field(pi, theta, tries=1, n=400_000):
    true = rng.random(n) < pi; est = np.max(theta*true[:, None] + rng.standard_normal((n, tries)), 1); sig = est > 1.96
    return true[sig].mean(), est[sig & true].mean()/theta, sig[true].mean()
from scipy.stats import norm
for theta in (1.4, 2.0, 2.8):
    ppv, exag, power = field(.1, theta); print(f"effect {theta} se: power {power:.0%}, true among significant {ppv:.0%} (formula {.1*norm.cdf(theta-1.96)/(.1*norm.cdf(theta-1.96) + .9*norm.sf(1.96)):.0%}), exaggeration {exag:.2f}")
print("best of five versions, effect 1.4: true among significant %.0f%%" % (100*field(.1, 1.4, 5)[0]))
```

(The simulation is one-sided at 2.5%, because only findings in the hoped-for direction are published.)

## Interpretation | A working routine

1. **Read** three papers. Reproduce one table before you change anything.
2. **Write the page** above. Show it to someone who will object.
3. **Build the pipeline on simulated data** in which you know the answer.
4. **Run once.** Log the run, the version and the result.
5. **Attack the result** with the promised robustness checks. Label everything else "exploratory".
6. **Write** the limitations first. If you cannot name three, you have not looked.

:::note In the application
The [[research|research workspace]] has a field for each of these steps, and every notebook keeps a log of its runs.
:::

## Limits | Honest uncertainty

- **Pre-registration in finance is imperfect:** you have already seen history.
- **A failed replication is not proof of error.** It may have low power, too.
- **Null results are results.** "These data cannot distinguish between 0 and 4%" is more useful than a forced conclusion.

## Assessment

:::quiz research-method

=== questions
?mc rm1 1 hypotheses
Which statement is a testable hypothesis with a decision rule?
* Value has earned less than 2% a year since 2000, and I will reject this if the lower 95% bound exceeds 2%
- Value investing still works
- I will examine value from many angles
- Value and growth are different
> It names a quantity, a sample and the evidence that would refute it.
?mc rm2 1 replication
You replicate a published strategy with new data and find 45% of the original effect. The most reasonable first reading is that
* this is typical, because published estimates are exaggerated by selection
- the original authors made an error
- your code is wrong
- the effect has disappeared
> The winner's curse: significant estimates from low-powered studies overstate the truth.
?mc rm3 1 robustness
Which use of robustness checks is misleading?
* Reporting the three of ten variants that agree with the main result
- Listing all variants with their results
- Fixing the variants before the main analysis
- Reporting a variant that contradicts the main result
> Selective robustness is selection a second time.
?num rm4 believing a finding | 0.05*0.6/(0.05*0.6+0.95*0.05) | 0.005
5% of tested ideas are true, the power is 60% and the level 5%. What share of significant findings is true?
> $0.03/(0.03+0.0475)=0.387$.
?num rm5 power | 2.8*0.12/sqrt(30) | 0.001
A strategy has a volatility of 12% a year, and there are 30 years of data. What is the smallest annual premium detected with 80% power?
> $2.8\times0.12/\sqrt{30}=6.1\%$.
?expr rm6 multiple attempts | a,n | 1-(1-a)^n
A researcher tries $n$ independent versions of a test at level $a$ and reports success if any is significant. What is the actual false-positive rate?
> One minus the probability that none is significant.
?code rm7 3 false discovery control | Benjamini-Hochberg
Write `benjamini_hochberg(p, q)`: a boolean array that marks which hypotheses are rejected if the false discovery rate is to be at most `q`. Sort the p-values, find the largest $k$ with $p_{(k)}\le\frac knq$, and reject the $k$ smallest.
```starter
import numpy as np

def benjamini_hochberg(p, q):
    # your code here
    ...
```
```tests
import numpy as np
def test_example():
    "A small example in mixed order"
    p = [.60, .001, .035, .012, .031]; got = benjamini_hochberg(p, .05); assert got is not None and list(got) == [False, True, True, True, True], got
def test_step_up():
    "A p-value above its own line is rejected if a later one passes"
    assert benjamini_hochberg([.04, .045, .05], .05).all()
def test_none():
    "Nothing to reject"
    assert not benjamini_hochberg([.2, .5, .9], .05).any()
def test_rate():
    "Controls the false discovery rate"
    from scipy.stats import norm
    rng = np.random.default_rng(0); r = []
    for _ in range(300): z = rng.normal(size=200); z[:40] += 3; k = benjamini_hochberg(2*norm.sf(abs(z)), .1); r.append(k[40:].sum()/max(k.sum(), 1))
    assert .05 < np.mean(r) < .105, np.mean(r)
```
```sol
import numpy as np

def benjamini_hochberg(p, q):
    p = np.asarray(p, float); n = len(p)
    o = np.argsort(p)
    ok = np.where(p[o] <= q * np.arange(1, n + 1) / n)[0]
    out = np.zeros(n, bool)
    if len(ok):
        out[o[:ok[-1] + 1]] = True
    return out
```
! Take the *last* sorted p-value that lies under its line, and reject everything before it as well.
?open rm8 design
Write the one-page proposal for a project of your own, with question, hypothesis, data, method, decision rule, power and the result that would change your mind.
* The question is narrow and the answer could be no
* The hypothesis names a quantity, a sample and a direction
* The decision rule is stated with numbers before the analysis
* Power or the minimum detectable effect is computed
* Names possible leaks or biases in the data and one result that would refute the idea
> There is no single right answer. Compare yours with the example in the text. The usual weaknesses are a question that is too broad ("does momentum work?"), a missing number in the decision rule, and no power calculation. If the minimum detectable effect is larger than any plausible effect, change the question before you download data.
?card
Probability that a significant finding is true.
> $\dfrac{\pi(1-\beta)}{\pi(1-\beta)+(1-\pi)\alpha}$.
?card
Minimum detectable effect with 80% power at 5%.
> About 2.8 standard errors.
?card
What is the winner's curse in research?
> Among significant results of low-powered studies, estimates exceed the truth on average.
?recall Why published effects shrink
From memory: explain, with a calculation, why effects from low-powered studies are exaggerated and what to expect of a replication.
* Selection: only estimates beyond the critical value are published
* Computes power for a small effect
* Conditional expectation above the threshold exceeds the truth
* Concludes that a smaller effect in replication is normal
> If the truth is 1.4 standard errors, an estimate must exceed 1.96 to be published, which happens 29% of the time. The average of the published estimates is about 2.6 standard errors, 1.85 times the truth. A replication without selection has expected value 1.4 and will often be insignificant. That is not evidence of fraud. It is what the filter does.
