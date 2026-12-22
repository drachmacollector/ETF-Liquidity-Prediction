"""P17 part 4: what does a buyer save by choosing the cheapest gold ETF today, or by waiting when it is dear? Traded prices."""

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.pricing.panel import _cur
from esw.trading.backtest import mean_ci
from esw.trading.spread import load_model

s = get_settings()
END = pd.Timestamp("2023-12-31")
p = pd.read_parquet(
    s.path("derived") / "pricing" / "pricing_panel.parquet",
    filters=[("group", "==", "IN_GOLD"), ("date", "<=", END)],
)
tk = _cur(s, "instrument").set_index("instrument_id").ticker
p["t"] = p.instrument_id.map(tk)
p = p[p.traded_value.fillna(0).gt(0) & p.lock_class.ne("confirmed_locked")]
p["one"] = load_model(s).estimate(p.instrument_id, p.date, 1e5)["central"].to_numpy()
W = {
    c: p.pivot(index="date", columns="t", values=c)
    for c in ("close", "prem_bps", "dev_bps", "traded_value", "one", "nav")
}
d = W["close"].index
d = d[d >= "2010-01-01"]
adv = W["traded_value"].fillna(0).rolling(20, min_periods=20).median()
px = W["close"].ffill(limit=5)
G = "GOLDBEES"
rows = []
for floor in (1e6, 1e7):
    for how in ("prem", "prem+cost"):
        score = W["prem_bps"] + (2 * W["one"] if how == "prem+cost" else 0)
        score = score.where((adv >= floor) & W["prem_bps"].notna()).loc[d]
        ok = score[G].notna()
        best = score[ok].idxmin(axis=1)
        gap = score[ok][G] - score[ok].min(axis=1)
        for H in (20, 60, 250):
            i = W["close"].index
            pos = i.get_indexer(best.index)
            good = (pos + 1 + H) < len(i)
            e = i[pos[good] + 1]
            x = i[pos[good] + 1 + H]
            b = best[good]
            g = gap[good]

            def ret(names):
                c = px.columns.get_indexer(names)
                return px.to_numpy()[i.get_indexer(x), c] / px.to_numpy()[i.get_indexer(e), c] - 1

            one = W["one"].ffill(limit=20).to_numpy()
            cost = lambda n: one[i.get_indexer(e), px.columns.get_indexer(n)] * 2
            r = 1e4 * (ret(b.to_numpy()) - ret(np.array([G] * len(b))))
            c = cost(b.to_numpy()) - cost(np.array([G] * len(b)))
            q = pd.DataFrame(
                {
                    "date": b.index,
                    "y": b.index.year,
                    "gross": r,
                    "net": r - c,
                    "gap": g.to_numpy(),
                    "other": b.to_numpy() != G,
                }
            ).dropna()
            for thr in (0, 30, 50, 100):
                k = q[q.other & q.gap.ge(thr)]
                if len(k) < 30:
                    continue
                lo, hi = mean_ci(k.net, k.date, 500, 1)
                z = k[k.y >= 2019]
                rows.append(
                    dict(
                        floor_lakh=floor / 1e5,
                        how=how,
                        hold=H,
                        gap=thr,
                        days=len(k),
                        share=len(k) / len(q),
                        gross=k.gross.mean(),
                        net=k.net.mean(),
                        lo=lo,
                        hi=hi,
                        won=100 * (k.net > 0).mean(),
                        from2019=z.net.mean(),
                        n2019=len(z),
                        y21=k[k.y >= 2021].net.mean(),
                        yrs=f"{(k.groupby('y').net.mean() > 0).sum()}/{k.y.nunique()}",
                        all_days=q.assign(v=np.where(q.other & q.gap.ge(thr), q.net, 0)).v.mean(),
                    )
                )
t = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(t.round(1).to_string(index=False))
t.round(2).to_csv("notebooks/p17_exploration/buyer_cheapest.csv", index=False)
# waiting: price against gold in India (MCX spot) so that the gold move is taken out
b = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
S = b[b.underlying.eq("mcx_gold") & b.date.le(END)].set_index("date").S
i = W["close"].index
lS = np.log(S.reindex(i).ffill(limit=5))
out = []
liq = adv >= 1e6
for thr in (50, 100, 150, 200, 300):
    for H in (5, 10, 20):
        a = []
        for f in px.columns:
            le = np.log(W["close"][f])
            m = W["dev_bps"][f].ge(thr) & liq[f] & W["prem_bps"][f].gt(0)
            rel = 1e4 * ((le - lS).shift(-1) - (le.ffill(limit=3) - lS).shift(-1 - H))
            raw = 1e4 * (le.shift(-1) - le.ffill(limit=3).shift(-1 - H))
            k = pd.DataFrame({"date": i, "save": rel, "raw": raw})[m.to_numpy()].dropna()
            a.append(k[k.date >= "2013-07-01"].assign(f=f))
        k = pd.concat(a)
        lo, hi = mean_ci(k.save, k.date, 500, 1)
        out.append(
            dict(
                dear_by=thr,
                wait=H,
                n=len(k),
                months=k.date.dt.to_period("M").nunique(),
                saves=k.save.mean(),
                lo=lo,
                hi=hi,
                won=100 * (k.save > 0).mean(),
                with_gold_move=k.raw.mean(),
                gold_noise=k.raw.std(),
                from21=k[k.date >= "2021"].save.mean(),
                n21=(k.date >= "2021").sum(),
            )
        )
t = pd.DataFrame(out)
print(t.round(0).to_string(index=False))
t.round(2).to_csv("notebooks/p17_exploration/buyer_wait.csv", index=False)
