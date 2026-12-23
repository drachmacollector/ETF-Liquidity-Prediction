# The same Sprott test net of costs, all settings side by side, plus "bought dear side only" for someone who already owns the trust. Years to 2019 only.
import yfinance as yf, pandas as pd, numpy as np, itertools


def px(t):
    d = yf.download(t, start="2010-01-01", end="2020-01-01", progress=False, auto_adjust=False, threads=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    return d["Close"]


P = {k: px(k) for k in ("PSLV", "SLV", "PHYS", "GLD")}
res = []
for (a, b), win, lim, hold in itertools.product(
    (("PSLV", "SLV"), ("PHYS", "GLD")), (60, 120, 250), (100, 150, 200), (5, 10, 20)
):
    x = pd.DataFrame({"a": P[a], "b": P[b]}).dropna()
    r = 1e4 * np.log(x.a / x.b)
    D = (r - r.rolling(win, min_periods=win // 2).median().shift(1)).to_numpy()
    R = r.to_numpy()
    n = len(R)
    i = 0
    o = []
    while i < n - 1:
        if np.isfinite(D[i]) and abs(D[i]) >= lim:
            e = i + 1
            j = min(e + hold, n - 1)
            s = np.sign(D[i])
            o.append((x.index[i].year, s, -s * (R[j] - R[e]) - 20 - hold * 0.5))
            i = j
        else:
            i += 1
    o = pd.DataFrame(o, columns=["y", "s", "g"])
    res.append(
        (
            a,
            win,
            lim,
            hold,
            len(o),
            o.g.mean(),
            o.g.mean() / o.g.std() * len(o) ** 0.5,
            (o.g > 0).mean(),
            o.g[o.y <= 2014].mean(),
            o.g[o.y >= 2015].mean(),
            (o.y >= 2015).sum(),
        )
    )
t = pd.DataFrame(res, columns="fund win lim hold n net t right early late n_late".split())
for f, y in t.groupby("fund"):
    print(
        f,
        "27 settings, net of 20 bps costs and 0.5 bps a day for borrowing: middle %.0f bps, lowest %.0f, share above 0 %.0f%%, middle t %.1f | 2010-14 middle %.0f | 2015-19 middle %.0f, above 0 in %.0f%%, trades middle %d (late %d)"
        % (
            y.net.median(),
            y.net.min(),
            100 * (y.net > 0).mean(),
            y.t.median(),
            y.early.median(),
            y.late.median(),
            100 * (y.late > 0).mean(),
            y.n.median(),
            y.n_late.median(),
        ),
    )
print(t[t.hold.eq(20) & t.win.eq(120)].round(1).to_string())
