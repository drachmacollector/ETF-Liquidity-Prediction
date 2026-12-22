"""P13 exploration (development data only): is "ETF price against local gold" a better trade signal than the premium to NAV?

local gap = ETF price / MCX 15:30 spot, against its own trailing median (60 days before). Same trade engine, costs,
one position at a time, entry next close, exit one close after the target or at HOLD_MAX as `esw study hedged`.
Exploratory: several settings are tried. Model estimate for internal research. Not investment advice.
"""

import sys

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.pricing.band import baseline_scale, empirical_band
from esw.pricing.panel import _cur
from esw.trading.costs import CostModel
from esw.trading.hedged import _future, summarise
from esw.trading.spread import load_model, study_spreads
from esw.trading.trades import Leg, TradeData, trade_outcomes

pd.set_option("display.width", 230)
st = get_settings()
v2 = st.params_v2
p = st.params
group, symbol = sys.argv[1:3] if len(sys.argv) > 2 else ("IN_GOLD", "GOLD")
end = dev_end("IN", st)
w = pd.read_parquet("data/derived/waterfall/waterfall_daily.parquet")
w = w[w["group"].eq(group) & w["date"].le(end)]
assert_no_lockbox(w, st)
pan = pd.read_parquet(
    "data/derived/pricing/pricing_panel.parquet",
    columns=[
        "instrument_id",
        "date",
        "prem_bps",
        "b_bps",
        "s_bps",
        "z",
        "dev_bps",
        "excess_bps",
        "lock_class",
    ],
)
w = w.merge(pan, on=["instrument_id", "date"])
costs = CostModel.from_settings(pd.read_csv("reference/cost_schedule.csv", dtype=str), st)
model, fut = load_model(st), _future(symbol, st, end)
r = _cur(st, "series_daily")
r = r[r["series_id"].eq("in_tbill91")].set_index("date")["value"].sort_index() / 100
res = {"nav_premium": [], "local_gap": [], "both_agree": []}
for iid, g in w.groupby("instrument_id"):
    g = g[g["date"] >= fut.index[0]].sort_values("date").set_index("date")
    if len(g) < 60:
        continue
    lg = 1e4 * np.log(g["close"] / g["domestic_spot_inr"])
    lg = lg - lg.median()  # a constant; removed again by the baseline
    ok = g["traded_value"].fillna(0).gt(0) & g["lock_class"].ne("confirmed_locked")
    val = ok & lg.notna()
    L = pd.concat(
        [
            baseline_scale(lg, val, p.BASE_WIN, p.BASE_MIN, p.SCALE_WIN, p.SCALE_MIN, p.SCALE_FLOOR_BPS),
            empirical_band(lg, val, p.SCALE_WIN, p.SCALE_MIN),
        ],
        axis=1,
    )
    adv = g["traded_value"].fillna(0).rolling(20, min_periods=20).median()
    x = fut.reindex(g.index)
    roll = x["roll"].fillna(False).astype(bool).to_numpy()
    rate = r.reindex(r.index.union(g.index)).ffill().reindex(g.index).to_numpy()
    e_nav = (
        g["z"].abs().ge(2)
        & g["excess_bps"].fillna(0).ne(0)
        & g["dev_bps"].abs().ge(30)
        & np.sign(g["prem_bps"]).eq(np.sign(g["dev_bps"]))
    )
    e_loc = L["z"].abs().ge(2) & L["excess_bps"].fillna(0).ne(0) & L["dev_bps"].abs().ge(30)
    sig = {
        "nav_premium": (g["prem_bps"], g["b_bps"], g["dev_bps"], e_nav),
        "local_gap": (lg, L["b_bps"], L["dev_bps"], e_loc),
        "both_agree": (
            lg,
            L["b_bps"],
            L["dev_bps"],
            e_loc & g["dev_bps"].mul(L["dev_bps"]).gt(0) & g["dev_bps"].abs().ge(30),
        ),
    }
    for case, spread in study_spreads(iid, g.index, model).items():
        etf = Leg("etf", "etf", "etf_commodity", g["close"].where(ok).to_numpy(), spread, g["traded_value"])
        fl = Leg("fut", "future", "commodity_future", x["index"].to_numpy(), roll=roll)
        for name, (gap, base, dev, el) in sig.items():
            for trade, side in (("T-RICH", 1), ("T-CHEAP", -1)):
                td = TradeData(iid, "IN", trade, g.index, gap, base, (etf, fl), rate)
                for h in (5, 10, 20):
                    o = trade_outcomes(
                        td, el & adv.ge(1e6) & np.sign(dev).eq(side), costs, h, 1, v2.REV_FRAC, v2.CAP_FRAC, 1
                    )
                    o["dev_bps"] = dev.to_numpy()[o["signal_pos"]]
                    res[name].append(o[o["status"].eq("ok")].assign(spread_case=case))
cols = [
    "trade",
    "hold",
    "spread",
    "min_gap",
    "n",
    "months",
    "gross",
    "conv",
    "cost",
    "net",
    "net_lo",
    "net_hi",
    "hit",
]
for name, fr in res.items():
    s = summarise(pd.concat(fr, ignore_index=True), st, min_dev=(30, 60, 100, 200), n_rep=500)
    print("==", name, group)
    print(s[s["spread"].ne("stress_10L")][cols].round(1).to_string(index=False))
