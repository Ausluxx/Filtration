"""Builds app/data/*.csv from the raw sources..

The market series came from the Financial Modeling Prep connector (JSON dumps passed in as a folder),
the rest from open packages and repositories. Run:  python tools/build_data.py <fmp_dump_dir> <fmnm_repo_dir>
"""
import glob, io, json, sys, urllib.request
import pandas as pd
import linearmodels.datasets.french as french

dumps, fmnm = sys.argv[1], sys.argv[2]
out = "app/data/"
frames = {}
for f in glob.glob(dumps + "/*.txt"):
    try: d = json.load(open(f))
    except Exception: continue
    if not (isinstance(d, list) and d and "symbol" in d[0]): continue
    frames[d[0]["symbol"]] = pd.DataFrame(d).set_index("date").sort_index()
idx = pd.DataFrame({"spx": frames["^GSPC"]["price"], "vix": frames["^VIX"]["price"]}).dropna()
idx.to_csv(out + "spx_vix.csv")
eq = pd.DataFrame({s: frames[s]["adjClose"] for s in ["AAPL", "MSFT", "NVDA", "JPM", "JNJ", "XOM", "WMT", "KO"]}).dropna()
eq.to_csv(out + "equities.csv")

f = french.load()
f["dates"] = pd.to_datetime(f["dates"]).dt.strftime("%Y-%m")
keep = ["dates", "MktRF", "SMB", "HML", "Mom", "RF", "NoDur", "Durbl", "Manuf", "Enrgy", "Chems", "BusEq", "Telcm", "Utils",
        "Shops", "Hlth", "Money", "Other", "S1V1", "S1V3", "S1V5", "S3V1", "S3V3", "S3V5", "S5V1", "S5V3", "S5V5"]
f[keep].rename(columns={"dates": "month"}).round(5).to_csv(out + "french_monthly.csv", index=False)

raw = "https://raw.githubusercontent.com/datasets/"
get = lambda u: pd.read_csv(io.BytesIO(urllib.request.urlopen(raw + u, timeout=60).read()))
fu = get("s-and-p-500-companies-financials/main/data/constituents-financials.csv")
fu = fu[["Symbol", "Name", "Sector", "Fiscal Year End", "Revenue", "Operating Income", "Net Income", "EPS Diluted", "Total Assets",
         "Stockholders Equity", "Operating Cash Flow", "Diluted Shares", "10-K Filed"]]
fu.columns = ["symbol", "name", "industry", "fy_end", "revenue", "operating_income", "net_income", "eps", "assets", "equity", "cfo", "shares", "filed"]
fu.to_csv(out + "fundamentals.csv", index=False)
sh = get("s-and-p-500/main/data/data.csv")
sh.columns = ["month", "price", "dividend", "earnings", "cpi", "long_rate", "real_price", "real_dividend", "real_earnings", "cape"]
sh["month"] = sh["month"].str[:7]
sh.to_csv(out + "shiller.csv", index=False)

cols = ["Strike", "Bid", "Midpoint", "Ask", "IV", "Volume", "Open Int", "Type"]
parts = []
for name, exp in [("spy-options-exp-2020-07-10-weekly-show-all-stacked-07-05-2020.csv", "2020-07-10"),
                  ("spy-options-exp-2021-01-15-weekly-show-all-stacked-07-05-2020.csv", "2021-01-15")]:
    o = pd.read_csv(f"{fmnm}/data/{name}", thousands=",").dropna(subset=["Type"])[cols]
    o.columns = ["strike", "bid", "mid", "ask", "vendor_iv", "volume", "open_interest", "type"]
    o["vendor_iv"] = o["vendor_iv"].str.rstrip("%").str.replace(",", "").astype(float) / 100
    o["type"] = o["type"].str.lower(); o.insert(0, "expiry", exp); parts.append(o)
pd.concat(parts).to_csv(out + "spy_options.csv", index=False)

ten = [1/12, 2/12, .25, .5, 1, 2, 3, 5, 7, 10, 20, 30]
curves = {"2020-07-02": [.13,.14,.14,.16,.16,.16,.19,.29,.5,.68,1.2,1.43], "2020-08-04": [.09,.09,.09,.11,.14,.11,.1,.19,.36,.52,.96,1.19],
          "2023-07-03": [5.27,5.4,5.44,5.53,5.43,4.94,4.56,4.19,4.03,3.86,4.08,3.87], "2025-12-31": [3.74,3.67,3.67,3.59,3.48,3.47,3.55,3.73,3.94,4.18,4.79,4.84],
          "2026-12-24": [4.35,4.48,4.46,4.66,4.77,4.85,4.85,4.86,4.93,5.04,5.46,5.43]}
pd.DataFrame(curves, index=pd.Index([round(t, 4) for t in ten], name="tenor_years")).to_csv(out + "treasury_par.csv")
for n in ["spx_vix", "equities", "french_monthly", "fundamentals", "shiller", "spy_options", "treasury_par"]:
    d = pd.read_csv(out + n + ".csv"); print(n, d.shape, "NaN", int(d.isna().sum().sum())); print(d.iloc[[0, -1]].to_string()[:420])
