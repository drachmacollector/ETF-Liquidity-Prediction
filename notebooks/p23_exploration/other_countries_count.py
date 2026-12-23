import yfinance as yf, pandas as pd, numpy as np


# other countries: does the ETF stand away from the world price, and how often? Counts only, no outcomes.
def h(t):
    d = yf.download(t, period="730d", interval="1h", progress=False, auto_adjust=False, threads=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    s = d["Close"].dropna()
    s.index = s.index.tz_convert("UTC")
    return s


W = {k: h(k) for k in ("GC=F", "SI=F", "JPY=X", "CNY=X", "KRW=X")}
for t, m, fx, name in (
    ("1540.T", "GC=F", "JPY=X", "Japan gold"),
    ("1542.T", "SI=F", "JPY=X", "Japan silver"),
    ("518880.SS", "GC=F", "CNY=X", "China gold"),
    ("161226.SZ", "SI=F", "CNY=X", "China silver future fund"),
    ("411060.KS", "GC=F", "KRW=X", "Korea gold"),
):
    try:
        e = h(t)
        x = pd.DataFrame({"e": e})
        for n, s in (("m", W[m]), ("fx", W[fx])):
            x = pd.merge_asof(
                x, s.rename(n).to_frame(), left_index=True, right_index=True, tolerance=pd.Timedelta("3h")
            )
        x = x.dropna()
        r = 1e4 * np.log(x.e / (x.m * x.fx))
        d = r.groupby(r.index.date).last()
        g = d - d.rolling(60, min_periods=30).median().shift(1)
        g.index = pd.to_datetime(g.index)
        g = g.dropna()
        dear = g >= 100
        ev = (dear & ~dear.shift(1, fill_value=False).rolling(5, min_periods=1).max().astype(bool)).sum()
        mo = dear.groupby(g.index.to_period("M")).sum()
        top = mo.sort_values(ascending=False).head(4)
        print(
            f"{name:26s}{t:10s} days {len(g)} from {g.index.min().date()} | 1% dear on {dear.sum()} days, about {ev} events, 2% dear {(g >= 200).sum()}, cheap 1% {(g <= -100).sum()} | largest {g.max():.0f} bps on {g.idxmax().date()} | months: {dict((str(k), int(v)) for k, v in top.items())}"
        )
    except Exception as ex:
        print(name, repr(ex)[:150])
