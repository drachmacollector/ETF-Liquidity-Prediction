import pandas as pd, numpy as np
from esw.evaluation import held_out
from esw.value.study import STORE
from esw.config import get_settings
from esw.value.metals import fund_days, event_id

p = fund_days(held_out.settings_for(STORE, get_settings()), "2023-06-01")
x = pd.read_parquet("in_1h_all.parquet")
x["t"] = x.t.dt.tz_convert("Asia/Kolkata")
x["date"] = x.t.dt.tz_localize(None).dt.normalize().astype("datetime64[ns]")
x["hm"] = x.t.dt.strftime("%H:%M")
x = x[x.Volume > 0]
x["mid"] = (x.High + x.Low + x.Close) / 3
ALL = []
days = pd.DatetimeIndex(np.sort(p.date.unique()))
from esw.trading.spread import load_model

M = load_model(held_out.settings_for(STORE, get_settings()))
ids = p.groupby("fund").instrument_id.last()
for lim in (100, 150, 200):
    for m in ("gold", "silver"):
        q = p[p.metal.eq(m)]
        W = lambda c: q.pivot(index="date", columns="fund", values=c)
        nav, cl, vol, prem = W("nav"), W("close"), W("traded_value").fillna(0), W("prem_bps")
        pos = {d: i for i, d in enumerate(cl.index)}
        busy = vol.rolling(20, min_periods=20).median().shift(1) >= 1e7
        usual = prem.rolling(20, min_periods=10).median().shift(1)
        navy = nav.shift(1)
        later = cl.ffill(limit=5)
        y = x[x.metal.eq(m)]
        s = y[y.hm.eq("13:15")].pivot_table(index="date", columns="fund", values="Close")
        b = y[y.hm.eq("14:15")].pivot_table(index="date", columns="fund", values="mid")
        s = s.reindex(columns=cl.columns)
        b = b.reindex(columns=cl.columns)
        scale = s / cl.shift(1).reindex(s.index)
        ok = (scale > 0.7) & (scale < 1.4)  # guards against splits
        s, b = s.where(ok), b.where(ok)
        out = []
        for d in s.index:
            if d not in pos or pos[d] + 21 >= len(cl):
                continue
            i = pos[d]
            r = 1e4 * np.log(s.loc[d] / navy.loc[d])
            r = r.where(
                busy.loc[d] & b.loc[d].notna()
            )  # premium on yesterday's NAV: metal's own move is the same for all funds
            if r.notna().sum() < 4:
                continue
            dev = (r - r.median()) - (usual.loc[d] - usual.loc[d].median())
            a = r.idxmin()
            for f in dev.index[dev >= lim]:
                if f == a or r[f] - r[a] < 150:
                    continue
                now = 1e4 * (later.iloc[i + 20][a] / b.loc[d, a] - later.iloc[i + 20][f] / b.loc[d, f])
                nxt = 1e4 * (
                    later.iloc[i + 21][a] / cl.iloc[i + 1][a] - later.iloc[i + 21][f] / cl.iloc[i + 1][f]
                )
                sp = 1e4 * (
                    (nav.iloc[i + 20][a] / nav.iloc[i - 1][a]) - (nav.iloc[i + 20][f] / nav.iloc[i - 1][f])
                )
                if abs(sp) > 300:
                    continue  # unit split between the dates
                out.append((d, m, f, a, now, nxt))
        o = pd.DataFrame(out, columns=["date", "metal", "f", "a", "now", "nxt"]).dropna()
        if len(o) < 2:
            print(lim, m, len(o))
            continue
        c = lambda z: M.estimate(o[z].map(ids).to_numpy(), o.date.to_numpy(), 1e5)["central"].to_numpy()
        ca, cf = c("a"), c("f")
        o["hold"] = o.now - 2 * ca
        o["now"] -= 2 * (ca - cf)
        o["nxt"] -= 2 * (ca - cf)
        ALL.append(o.assign(lim=lim))
        o["ev"] = event_id(o.date, o.metal, days)
        e = o.groupby("ev")[["now", "nxt"]].mean()
        print(
            f"dearer than the others by {lim / 100}%+ at 2:15 PM, {m:6s}: {len(o):3d} purchases, {len(e):2d} episodes | bought 2:15-3:15 PM: Rs {10 * e.now.mean():5.0f} per lakh, better in {(e.now > 0).sum()} of {len(e)} | next day's close: Rs {10 * e.nxt.mean():5.0f}, {(e.nxt > 0).sum()} of {len(e)} | without the 3 storm months: {(10 * e[[not str(o[o.ev.eq(k)].date.iloc[0])[:7] in ('2025-10', '2026-01', '2026-02') for k in e.index]].mean()).round(0).to_dict()}, {sum(not str(o[o.ev.eq(k)].date.iloc[0])[:7] in ('2025-10', '2026-01', '2026-02') for k in e.index)} ep."
        )

a = pd.concat(ALL, ignore_index=True)
print("after trading costs of a Rs 1 lakh order")
for lim in (100, 150, 200):
    y = a[a.lim.eq(lim)].copy()
    y["ev"] = event_id(y.date, y.metal, days)
    e = y.groupby("ev")[["now", "nxt", "hold"]].mean()
    print(
        lim,
        "both metals: purchases",
        len(y),
        "episodes",
        len(e),
        "| same afternoon",
        round(10 * e.now.mean()),
        (e.now > 0).sum(),
        "| next close",
        round(10 * e.nxt.mean()),
        (e.nxt > 0).sum(),
        "| holder who switches same afternoon",
        round(10 * e.hold.mean()),
        (e.hold > 0).sum(),
        "| worst purchase",
        round(10 * y.now.min()),
        "| since Apr 2026:",
        y[y.date >= "2026-04-01"].ev.nunique(),
        "| by year",
        y.groupby(y.date.dt.year).ev.nunique().to_dict(),
    )
