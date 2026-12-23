import yfinance as yf, pandas as pd, sys
from concurrent.futures import ThreadPoolExecutor

have = pd.read_parquet("in_1h.parquet")
old = set(have.fund)
G = "GOLDCASE GOLDIETF GOLD1 HDFCGOLD SBIGOLD GOLDBEES BSLGOLDETF TATAGOLD GOLDETF GOLDAXIS GOLDADD EGOLD GROWWGOLD LICMFGOLD IVZINGOLD QGOLDHALF".split()
V = "SILVERCASE SILVERIETF SILVER1 HDFCSILVER SBISILVER SILVERBEES SILVER TATSILV SILVERAG SILVERAXIS SILVERADD ESILVER GROWWSLVR MOSILVER".split()


def f(t):
    for st in ("2024-01-20", "2024-04-01", "2024-08-01", "2025-01-06"):
        try:
            d = yf.Ticker(t + ".NS").history(start=st, interval="1h", auto_adjust=False)
            if len(d):
                return d.assign(fund=t, metal="gold" if t in G else "silver").reset_index(names="t")[
                    ["t", "Open", "High", "Low", "Close", "Volume", "fund", "metal"]
                ]
        except Exception as e:
            pass
    return None


todo = [t for t in G + V if t not in old]
with ThreadPoolExecutor(4) as ex:
    r = [x for x in ex.map(f, todo) if x is not None]
have["t"] = pd.to_datetime(have["t"], utc=True)
for x in r:
    x["t"] = pd.to_datetime(x["t"], utc=True)
o = pd.concat([have[["t", "Open", "High", "Low", "Close", "Volume", "fund", "metal"]], *r])
o.to_parquet("in_1h_all.parquet")
print(todo, o.groupby("fund").t.min().dt.date.to_dict())
