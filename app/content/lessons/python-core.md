---
title: Python as a language for models
mins: 80
sum: Values, functions, containers and errors, learned by building a loan schedule. Enough Python to read and write everything else in this course.
pre: 
out: Write functions with clear inputs, outputs and checks; Explain names, mutation and scope, the source of most beginner bugs; Turn a formula into a loop and a loop into a test
read: quantecon ~ The programming lectures: functions, objects, and the section on names and namespaces. | scipylec ~ Short chapters for practice.
---
## Problem | A formula is not yet a program

A bank lends you 5,000,000 rupees at 9% a year for twenty years, repaid monthly. The formula for the instalment fits on one line. What you actually want is more: how much of month 60 is interest, what is left if you repay early, what happens if the rate changes in year three.

A formula answers one question. A **program** answers a family of them, and can be checked. This lesson teaches the part of Python that matters for models, using that loan. If you already program, do the exercises first. If they pass, move on.

## Mathematics | Names, values and functions

A program manipulates **values**. A value has a type: `int` (whole number), `float` (decimal number), `str` (text), `bool` (`True` or `False`), `None` (nothing). A **name** is a label attached to a value. `=` attaches a label. It does not state an equation.

:::def Function
A function takes arguments, computes, and returns a value. In a good model function the result depends only on the arguments. It reads no hidden variables, prints nothing, and changes nothing outside itself. Such functions are called **pure**, and they are easy to test.
:::

Containers hold many values.

| Container | Written | Use it for |
|---|---|---|
| list | `[1, 2, 3]` | an ordered sequence that may grow |
| tuple | `(100, 0.05)` | a fixed record |
| dict | `{"AAPL": 0.4}` | looking things up by name |
| set | `{"AAPL", "KO"}` | membership and duplicates |

Lists count from zero. `x[0]` is the first item, `x[-1]` the last, and `x[a:b]` contains `b - a` items, from `a` up to but not including `b`.

:::warn The most expensive beginner bug
`b = a` does not copy a list. Both names point to the *same* object, so changing one changes the other. Copy with `b = a.copy()` or `b = list(a)`. The same trap appears with NumPy arrays, where a slice is a view of the original data.
:::

## Derivation | From the loan formula to an algorithm

:::derive The level instalment
-- Write the balance as a recurrence
With monthly rate $i$, instalment $E$ and balance $B_k$ after payment $k$, $B_k=(1+i)B_{k-1}-E$.
-- Unroll it
$$B_n=(1+i)^nB_0-E\,\frac{(1+i)^n-1}{i}.$$
The fraction is the sum of a geometric series: each instalment, grown at the loan rate.
-- Demand that the loan is repaid
$B_n=0$ gives
$$E=\frac{B_0\,i}{1-(1+i)^{-n}}.$$
-- Notice what a program needs
The recurrence is more useful than the formula. It gives every balance, it allows a rate that changes, and it can be *checked* against the formula. Whenever a model has both a recursive and a closed form, write the first and test it with the second.
:::

## Worked example | Twenty years, by hand

$B_0=5{,}000{,}000$, $i=0.09/12=0.0075$, $n=240$. Then $(1.0075)^{-240}=0.16641$ and
$$E=\frac{37{,}500}{1-0.16641}=44{,}986.$$

The first month's interest is $5{,}000{,}000\times0.0075=37{,}500$, so only 7,486 of the first instalment repays the loan. After five years, a quarter of the instalments, the balance is still 4,435,352: 11% repaid. Total interest over the life is 5,796,711, more than the amount borrowed.

## Experiment | Where each instalment goes

:::fig amortisation

Raise the rate and watch the crossing point, where principal overtakes interest, move to the right.

## Python | Build it, then stretch it

```python Pure functions with checks and defaults
def instalment(principal, annual_rate, months):
    """Level monthly payment on a fully amortising loan."""
    if principal <= 0 or months < 1:
        raise ValueError(f"need a positive principal and at least one month, got {principal}, {months}")
    i = annual_rate / 12
    if i == 0:                                    # the formula divides by zero here
        return principal / months
    return principal * i / (1 - (1 + i) ** -months)

print(round(instalment(5_000_000, 0.09, 240), 2))
print(round(instalment(120_000, 0.0, 12), 2))
try:
    instalment(-5, .09, 12)
except ValueError as e:
    print("refused:", e)
```

An f-string such as `f"{x:.2f}"` formats a number inside text. `raise` stops the program with a message. A clear refusal is better than a silent wrong number.

```python A schedule as a list of records
def schedule(principal, annual_rate, months, extra=None):
    """One dict per month. `extra` maps a month number to an additional repayment."""
    extra = extra or {}
    E, balance, rows = instalment(principal, annual_rate, months), principal, []
    for m in range(1, months + 1):
        interest = balance * annual_rate / 12
        pay = min(E + extra.get(m, 0), balance + interest)
        balance = balance + interest - pay
        rows.append({"month": m, "interest": interest, "principal": pay - interest, "balance": balance})
        if balance < 0.005:
            break
    return rows

base = schedule(5_000_000, .09, 240)
early = schedule(5_000_000, .09, 240, extra={12: 500_000})
total = lambda rows: sum(r["interest"] for r in rows)       # a small unnamed function
print("month 60:", {k: round(v) for k, v in base[59].items()})
print("months to repay after one extra payment:", len(early))
print("interest saved:", round(total(base) - total(early)))
```

One extra payment of 500,000 after a year saves about three and a half times as much in interest. You now have a tool that answers questions the formula cannot.

```python Three habits that prevent most bugs
weights = {"NIFTY": .6, "GOLD": .15, "CASH": .25}
assert abs(sum(weights.values()) - 1) < 1e-12, "weights must sum to 1"

new = weights.copy(); new["GOLD"] += .05; new["CASH"] -= .05     # copy before changing
print(weights["GOLD"], new["GOLD"].__round__(2))

returns = {"NIFTY": .12, "GOLD": .08, "CASH": .065}
port = sum(w * returns[k] for k, w in weights.items())           # a generator expression
print(f"portfolio return {port:.2%}")
print([k for k, w in weights.items() if w > .2])                  # a filtered list
```

## Validation | Test the recursion with the formula

```python Three independent checks
rows = schedule(5_000_000, .09, 240)
E = instalment(5_000_000, .09, 240)
print("ends at zero        :", abs(rows[-1]["balance"]) < 0.01)
print("principal repaid    :", abs(sum(r["principal"] for r in rows) - 5_000_000) < 0.01)
k = 60; i = .0075
closed = 5_000_000*(1+i)**k - E*((1+i)**k - 1)/i
print("balance at month 60 :", abs(rows[k-1]["balance"] - closed) < 0.01)
```

The three checks fail for different reasons. A wrong rate would still repay the principal. A wrong count of months would not end at zero. Good tests are *different* and not merely numerous.

## Interpretation | What good model code looks like

- **One idea per function**, a name that says what it returns, units in the docstring.
- **No magic numbers.** Write `TRADING_DAYS = 252` once.
- **Fail loudly and early.** Check inputs at the door and not in the middle.
- **Read the last line of an error first.** It names the problem. The lines above show the path to it.

## Limits | What plain Python is not for

- **Speed.** A Python loop handles roughly ten million simple steps per second. A simulation with a billion steps needs arrays, which is the next lesson.
- **Money.** Banks round every instalment. For ledgers use the `decimal` module, not floats.
- **Real loans.** Day counts, floating rates, fees and rounding rules live in the contract and not in the formula.

## Assessment

:::quiz python-core

=== questions
?mc pc1 1 names and mutation
After `a = [1, 2]; b = a; b.append(3)`, what is `a`?
* `[1, 2, 3]`, because both names refer to one list
- `[1, 2]`, because `b` is a copy
- `[1, 2]`, because `append` returns a new list
- An error, because `a` is used twice
> `=` attaches a second label to the same object. Use `b = a.copy()` for an independent list.
?mc pc2 1 slicing
`x` has 10 items. How many items does `x[2:7]` contain, and what is its first index?
* 5 items, starting at index 2
- 6 items, starting at index 2
- 5 items, starting at index 3
- 7 items, starting at index 2
> A slice includes the start, excludes the end, and has `7 - 2 = 5` items.
?mc pc3 1 pure functions
Why is a function that reads its interest rate from a global variable hard to trust?
* The same call can give different results, depending on hidden state
- Global variables are stored with fewer digits
- Python does not allow it inside a function
- It cannot be called twice
> Someone may change the variable in another cell. Pass everything a model needs as arguments.
?num pc4 loans | 1000000*0.01/(1-1.01**-60) | 1
A loan of 1,000,000 at 12% a year is repaid in 60 equal monthly instalments. What is the instalment?
> $i=0.01$ and $E=\dfrac{10{,}000}{1-1.01^{-60}}=22{,}244$.
?expr pc5 recurrences | B,i,E | B*(1+i)^2 - E*(1+i) - E
A balance follows $B_{k}=(1+i)B_{k-1}-E$. Write the balance after two payments in terms of the initial balance $B$.
> $(1+i)\big[(1+i)B-E\big]-E$.
?code pc6 3 functions and loops | A loan with a changing rate
Write `balances(principal, rates, months)`. `rates` is a list with one annual rate per year. At the start of each year the instalment is recalculated so that the loan still ends on time. Return the list of balances after each month.
```starter
def balances(principal, rates, months):
    out = []
    # your code here
    return out
```
```tests
def test_length_and_end():
    "One balance per month, and the last is zero"
    b = balances(1000, [.06, .08, .10], 36); assert len(b) == 36, f"{len(b)} balances"; assert abs(b[-1]) < 1e-6, f"ends at {b[-1]}"
def test_constant():
    "A constant rate matches the closed form"
    i = .09/12; E = 5e6*i/(1-(1+i)**-240); b = balances(5e6, [.09]*20, 240); k = 60; assert abs(b[k-1] - (5e6*(1+i)**k - E*((1+i)**k-1)/i)) < 1e-3
def test_zero_rate():
    "A zero rate repays in equal parts"
    b = balances(1200, [0], 12); assert abs(b[5] - 600) < 1e-9
def test_input():
    "The list of rates is not modified"
    r = [.05, .06]; balances(100, r, 24); assert r == [.05, .06]
```
```sol
def balances(principal, rates, months):
    out, balance = [], principal
    for m in range(months):
        i = rates[m // 12] / 12
        if m % 12 == 0:                              # a new year: recalculate the instalment
            left = months - m
            E = balance / left if i == 0 else balance * i / (1 - (1 + i) ** -left)
        balance = balance * (1 + i) - E
        out.append(balance)
    return out
```
! Month `m` (from 0) belongs to year `m // 12`, and `m % 12 == 0` marks its first month.
?code pc7 4 debugging | Debug: the portfolio that changes by itself
`rebalance` should return new weights after applying a dictionary of changes, and leave the original untouched. A colleague reports that yesterday's weights change whenever today's are computed, and that some totals are not 1. Fix both problems. Raise a `ValueError` if the result does not sum to 1.
```starter
def rebalance(weights, changes):
    new = weights
    for k, dw in changes.items():
        new[k] = new.get(k, 0) + dw
    return new
```
```tests
def test_new_weights():
    "Applies the changes, including a new asset"
    w = rebalance({"A": .6, "B": .4}, {"A": -.2, "C": .2}); assert abs(w["A"]-.4) < 1e-12 and abs(w["C"]-.2) < 1e-12
def test_original_untouched():
    "Leaves the original dictionary alone"
    w = {"A": .6, "B": .4}; rebalance(w, {"A": -.1, "B": .1}); assert w == {"A": .6, "B": .4}, f"original became {w}"
def test_refuses():
    "Refuses weights that do not sum to one"
    try: rebalance({"A": 1.0}, {"A": .1})
    except ValueError: return
    assert False, "no ValueError was raised"
```
```sol
def rebalance(weights, changes):
    new = weights.copy()
    for k, dw in changes.items():
        new[k] = new.get(k, 0) + dw
    if abs(sum(new.values()) - 1) > 1e-9:
        raise ValueError(f"weights sum to {sum(new.values()):.4f}")
    return new
```
! What does `new = weights` do?
?card
What does `b = a` do when `a` is a list or an array?
> It gives the same object a second name. A change through one name is visible through the other. Use `.copy()`.
?card
Derive the level loan instalment.
> $B_n=(1+i)^nB_0-E\frac{(1+i)^n-1}{i}=0$, so $E=B_0i/(1-(1+i)^{-n})$.
