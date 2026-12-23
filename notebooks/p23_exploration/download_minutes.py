import yfinance as yf, pandas as pd, sys

G = "GOLDCASE GOLDIETF GOLD1 HDFCGOLD SBIGOLD GOLDBEES BSLGOLDETF TATAGOLD GOLDETF GOLDAXIS GOLDADD EGOLD GROWWGOLD LICMFGOLD IVZINGOLD QGOLDHALF".split()
V = "SILVERCASE SILVERIETF SILVER1 HDFCSILVER SBISILVER SILVERBEES SILVER TATSILV SILVERAG SILVERAXIS SILVERADD ESILVER GROWWSLVR MOSILVER".split()
iv, per = sys.argv[1], sys.argv[2]
d = yf.download(
    [t + ".NS" for t in G + V],
    period=per,
    interval=iv,
    progress=False,
    auto_adjust=False,
    threads=4,
    group_by="ticker",
)
out = []
for t in G + V:
    try:
        x = d[t + ".NS"][["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"]).copy()
        x["fund"] = t
        x["metal"] = "gold" if t in G else "silver"
        out.append(x.reset_index(names="t"))
    except KeyError:
        print("missing", t)
o = pd.concat(out)
o.to_parquet(f"in_{iv}.parquet")
print(iv, len(o), o.fund.nunique(), o.t.min(), o.t.max())
