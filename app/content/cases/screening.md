## Question | Can accounting data be turned into a disciplined shortlist?

An analyst cannot study 500 companies. A **quantitative screen** uses statistics to decide where a human should look first. It does not pick stocks. It allocates attention. This case builds one from the latest annual filings of the S&P 500 companies, and shows how a careless version of the same screen puts nonsense at the top.

## Data | One annual filing per company

Figures from the most recent 10-K of each S&P 500 company, extracted from SEC filings by the open DataHub project. Most are for fiscal years ending in 2025, and 110 companies have already reported a fiscal year ending in 2026. The file contains no prices, so this is a **quality** screen, not a valuation.

```python Load, and look before computing
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import filtration as fl
raw = fl.load("fundamentals").set_index("symbol")
print(len(raw), "companies. Missing values:"); print(raw[["revenue","operating_income","net_income","assets","equity","cfo"]].isna().sum().to_string())
```

Operating income is missing for about a quarter of companies, mostly banks, insurers and others that do not report the line. A screen that drops missing rows would silently delete much of the financial sector. That is a decision, so make it on purpose.

## The naive screen | Sort by return on equity

```python The top of a careless list
d = raw.dropna(subset=["revenue","net_income","assets","equity","cfo"]).copy()
print(f"negative or zero equity: {(d.equity <= 0).sum()} companies")
d["roe"] = d.net_income/d.equity; d["leverage"] = d.assets/d.equity; d["roa"] = d.net_income/d.assets
d.sort_values("roe", ascending=False)[["name","roe","leverage","roa"]].head(8).round(2)
```

Colgate-Palmolive heads the list with a return on equity of about 3,900%. It is a good business, but that number describes its *balance sheet*. Years of buybacks have reduced book equity to almost nothing. The DuPont identity shows it:

$$\underbrace{\frac{\text{NI}}{\text{Equity}}}_{\text{ROE}}=\underbrace{\frac{\text{NI}}{\text{Revenue}}}_{\text{margin}}\times\underbrace{\frac{\text{Revenue}}{\text{Assets}}}_{\text{turnover}}\times\underbrace{\frac{\text{Assets}}{\text{Equity}}}_{\text{leverage}}.$$

And companies with negative equity, among them some very profitable ones, have disappeared or carry a meaningless sign. A ratio whose denominator can approach zero is dangerous in a ranking.

## A better screen | Robust ratios, compared like with like

Choose measures with stable denominators and an economic rationale:

- **Profitability**: net income / assets.
- **Cash profitability**: operating cash flow / assets.
- **Accruals**: (net income − operating cash flow) / assets. Lower is better, because earnings not backed by cash tend to persist less (Sloan, 1996).

Then compare each company with its peers and not with the whole market, and use **ranks**, so that no outlier can dominate.

```python Group, rank and combine
d["cash"] = d.cfo/d.assets; d["accruals"] = (d.net_income - d.cfo)/d.assets
fin = d.industry.str.contains("Bank|Insur|Financ|REIT|Asset Management|Consumer Finance|Mortgage|Real Estate|Reinsurance", regex=True)
print(f"excluded as financial or real estate (these ratios do not mean the same thing there): {fin.sum()}")
c = d[~fin].copy()
size = c.groupby("industry")["name"].transform("count")
c["peer"] = np.where(size >= 6, c.industry, "All other industries")       # tiny groups cannot be ranked against themselves
rank = lambda s: s.groupby(c.peer).rank(pct=True)
c["quality"] = (rank(c.roa) + rank(c.cash) + rank(-c.accruals))/3
print("peer groups:", c.peer.nunique())
c.sort_values("quality", ascending=False)[["name","peer","roa","cash","accruals","quality"]].head(12).round(3)
```

## Results | Is the shortlist robust or an accident of choices?

There is no "true" ranking to test against, so test **stability**. If small, defensible changes in method produce a different list, the ranking is mostly noise.

```python How much does the top 50 change under reasonable alternatives?
base = set(c.quality.nlargest(50).index)
z = lambda s: (s.clip(*s.quantile([.02,.98])) - s.clip(*s.quantile([.02,.98])).mean())/s.clip(*s.quantile([.02,.98])).std()
alt = {
    "no accruals term": (rank(c.roa) + rank(c.cash))/2,
    "ranked across the market, no peers": (c.roa.rank(pct=True) + c.cash.rank(pct=True) + (-c.accruals).rank(pct=True))/3,
    "winsorised z-scores": (z(c.roa) + z(c.cash) + z(-c.accruals))/3,
    "return on equity (the naive screen)": c.roe,
}
for k, s in alt.items(): print(f"{k:38s} overlap with base top 50: {len(base & set(s.nlargest(50).index)):2d} of 50   rank correlation {s.corr(c.quality, method='spearman'):.2f}")
print(f"\nexpected overlap by chance: {50*50/len(c):.0f} of 50")
```

```python The three signals are not three independent opinions
c[["roa","cash","accruals"]].corr(method="spearman").round(2)
```

Cash profitability and return on assets carry much of the same information, so the composite is closer to one and a half signals than to three. Averaging correlated signals adds less than it appears to.

## Interpretation | Where the quant hands over to the analyst

For each name on the shortlist, the next questions belong to **fundamental research**. Is the profitability durable? Does an unusual accrual reflect growth, an acquisition or aggressive accounting? Is the quality already in the price? Conversely, an analyst who starts from a story can use the peer ranks as a check: "is this company unusual, and in which direction?"

The screen supplies breadth and consistency. The analyst supplies depth and context. [[disciplines|This page]] sets out how the fields fit together.

## Limits | What would make this misleading

- **No evidence of return prediction is offered here.** That would require point-in-time fundamentals, prices, and a test that accounts for how many screens were tried.
- **Look-ahead bias.** Using today's index members to test past returns would guarantee flattering results.
- **Extraction errors.** The figures come from automated tags in filings. Check any company you intend to act on against the actual 10-K.
- **Fiscal years differ** by up to a year between companies.

## Your turn | Extensions

1. Add margin and asset turnover, and use the DuPont identity to explain *why* each top-10 company ranks highly.
2. Find the five companies with the most negative accruals and read the cash-flow statement of one. Write down the cause.
3. Design, on paper, the test you would need before claiming that this score predicts returns. List every source of bias you must remove.

:::quiz case-screening
