"""P17 part 2: one row per liquid Indian metal fund and day: what is known, and what 'sell ETF, buy future' earned later.
Development years only. Saves notebooks/p17_exploration/trade_table.parquet (git-ignored scratch)."""

import sys

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.pricing.panel import _cur
from esw.trading import gold_switch as G
from esw.trading.hedged import _future
from esw.trading.labels import METAL, _costs, _panel, _rate
from esw.trading.spread import load_model, study_spreads

s = get_settings()
END = pd.Timestamp("2023-12-31")
cm = _costs(s)
model = load_model(s)
tick = _cur(s, "instrument").set_index("instrument_id").ticker
out = []
for grp, (sym, und, _) in METAL.items():
    fut = _future(sym, s, END)
    m = G.load_market("gold" if sym == "GOLD" else "silver", s)
    d = m.dates
    near = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
    near = near[near.underlying.eq(und) & near.date.le(END)].set_index("date").reindex(d)
    col = {c: i for i, c in enumerate(m.contracts)}
    k = near.contract_id_1.map(col)
    ok = k.notna().to_numpy()
    r = np.arange(len(d))
    ch = np.full(len(d), np.nan)
    ch[ok] = m.cheap[r[ok], k[ok].astype(int)]
    ch = pd.Series(ch, index=d)  # bps, future cheap against metal (interest included)
    midoff = np.full(len(d), 0.0)
    mo = m.log_mid - m.log_future
    midoff[ok] = mo[r[ok], k[ok].astype(int)]
    midoff = pd.Series(midoff, index=d).fillna(0)
    lf = np.log(fut["index"].ffill())
    lm = lf + midoff.reindex(lf.index).fillna(0)
    lS = pd.Series(m.log_metal, index=d)
    p = _panel(s, "IN", [grp])
    for iid, g in p.groupby("instrument_id"):
        g = g.set_index("date")
        g = g[g.index >= fut.index[0]]
        if len(g) < 100:
            continue
        x = pd.DataFrame(index=g.index)
        traded = g.traded_value.fillna(0).gt(0) & g.lock_class.ne("confirmed_locked")
        le = np.log(g.close.where(traded))
        F = lf.reindex(g.index).ffill()
        FM = lm.reindex(g.index).ffill()
        cash = pd.Series(_rate(s, "in_tbill91", g.index), index=g.index)
        x["dev"] = g.dev_bps
        x["z"] = g.z
        x["prem"] = g.prem_bps
        x["E"] = g.E.eq(True)
        x["dir_conflict"] = g.dir_conflict
        x["cheap1"] = ch.reindex(g.index)
        x["cheap10"] = x.cheap1.rolling(10, min_periods=5).mean()
        x["cheap3"] = x.cheap1.rolling(3, min_periods=2).mean()
        lg = 1e4 * (le - lS.reindex(g.index))
        x["loc"] = lg - lg.rolling(60, min_periods=40).median()
        x["loc3"] = x["loc"].rolling(3, min_periods=1).mean()  # ETF against gold in India, relative to usual
        rf = 1e4 * (le - FM)
        x["rel"] = rf - rf.rolling(60, min_periods=40).median()
        x["rel3"] = x.rel.rolling(3, min_periods=1).mean()
        adv = g.traded_value.fillna(0).rolling(20, min_periods=20).median()
        x["adv"] = adv
        for h in (3, 5, 10, 20):
            for nm, Q in (("s", F), ("m", FM)):
                fr = np.exp(Q.shift(-1 - h) - Q.shift(-1)) - 1
                er = np.exp(le.ffill(limit=3).shift(-1 - h) - le.shift(-1)) - 1
                x[f"g{h}{nm}"] = 1e4 * (fr - er)  # gain of: sell ETF, buy future at t+1, undo h days later
        sp = study_spreads(iid, g.index, model)
        roll = fut["roll"].reindex(g.index).fillna(False).astype(int)
        for size, tag in (("small_1L", "1"), ("central_10L", "10")):
            x["half" + tag] = sp[size] / 2
        x["etf_fee"] = sum(cm.turnover_bps("IN", "etf", "etf_commodity", a, g.index) for a in ("buy", "sell"))
        x["fut_fee"] = sum(
            cm.turnover_bps("IN", "future", "commodity_future", a, g.index) for a in ("buy", "sell")
        )
        for h in (3, 5, 10, 20):
            x[f"rolls{h}"] = (
                roll.cumsum().shift(-h).ffill().to_numpy() - roll.cumsum().shift(-1).ffill().to_numpy()
            )
        x["cash"] = cash
        x["le"] = le
        x["F"] = F
        x["FM"] = FM
        x["roll"] = roll
        out.append(x.assign(iid=iid, t=tick[iid], grp=grp).reset_index())
T = pd.concat(out, ignore_index=True)
w = T[T.adv.ge(1e6)]
pm = w.groupby(["grp", "date"]).prem.transform("median")
T["peer"] = T.prem - pm.reindex(T.index)
T.to_parquet(sys.argv[1])
print(T.shape, T[T.adv.ge(1e6)].groupby(T.date.dt.year).t.nunique().to_dict())
