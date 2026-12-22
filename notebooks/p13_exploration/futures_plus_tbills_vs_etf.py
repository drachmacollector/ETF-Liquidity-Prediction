"""P13 exploration (development data only): two ways to own Indian gold or silver, in traded prices after costs.

A. Buy the ETF and hold it.   B. Buy the near MCX future, keep the cash in 91-day T-bills, roll before expiry.
Also the reverse for silver: own the ETF and sell the future (cash and carry).
Futures pay charges and half-spread at every roll; the margin share of cash earns nothing. Before tax.
Model estimate for internal research. Not investment advice.
"""

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.evaluation.dataset import dev_end
from esw.pricing.panel import _cur
from esw.trading.costs import CostModel
from esw.trading.hedged import _future

pd.set_option("display.width", 220)
st = get_settings()
end = dev_end("IN", st)
costs = CostModel.from_settings(pd.read_csv("reference/cost_schedule.csv", dtype=str), st)
s = _cur(st, "series_daily")
r = s[s["series_id"].eq("in_tbill91")].set_index("date")["value"].sort_index() / 100
px = pd.read_parquet(
    "data/derived/pricing/pricing_panel.parquet",
    columns=["instrument_id", "date", "group", "close", "nav", "traded_value"],
)
px = px[px["date"].le(end)]
tick = _cur(st, "instrument").set_index("instrument_id")["ticker"]
for sym, grp, start in (("GOLD", "IN_GOLD", "2013-07-11"), ("SILVER", "IN_SILVER", "2015-05-04")):
    f = _future(sym, st, end)[start:]
    d = f.index
    days = np.r_[0, np.diff(d.to_numpy()) / np.timedelta64(1, "D")]
    rate = r.reindex(r.index.union(d)).ffill().reindex(d).shift(1).bfill().to_numpy()
    half = costs.half_spread_bps("IN", np.full(len(d), np.nan))
    buy, sell = (costs.turnover_bps("IN", "future", "commodity_future", a, d) for a in ("buy", "sell"))
    roll = f["roll"].to_numpy(bool) * (buy + sell + 2 * half) / 1e4
    mf = costs.margin_frac("IN", "commodity_future", d)
    fr = f["index"].ffill().pct_change().fillna(0)
    syn = 1 + fr + (1 - mf) * rate * days / 365 - roll
    pos = pd.DataFrame({"future": fr, "cash": (1 - mf) * rate * days / 365, "roll_cost": -roll}, index=d)
    y = d.year
    print(
        sym,
        "rolls per year",
        round(f["roll"].sum() / (len(d) / 245), 1),
        "cost per roll bps",
        round(1e4 * roll[roll > 0].mean(), 1),
    )
    syn_i = pd.Series(syn, index=d).cumprod()
    rows = {}
    g = px[px["group"].eq(grp)].copy()
    g["t"] = g["instrument_id"].map(tick)
    liquid = g.groupby("t")["traded_value"].sum().nlargest(6).index
    for t in liquid:
        e = g[g["t"].eq(t)].set_index("date")
        for name, col in ((t, "close"), (t + "_nav", "nav")):
            z = pd.concat([syn_i, e[col]], axis=1, keys=["syn", "etf"], sort=True).dropna()
            if len(z) < 200:
                continue
            ye = z.groupby(z.index.year).last()
            first = z.iloc[[0]].set_axis([z.index[0].year - 1])
            ann = pd.concat([first, ye]).pct_change().dropna()
            rows[name] = 100 * (ann["syn"] - ann["etf"])
    print("future + T-bills minus ETF, % per calendar year (positive: the future route earned more)")
    print(pd.DataFrame(rows).round(2).to_string())
    print(pd.DataFrame(rows).mean().round(2).to_dict())
    spot = pd.read_parquet("data/derived/basis/basis_daily.parquet")
