"""Gain for someone buying a gold ETF anyway who picks the cheapest liquid fund (development data)."""

import pandas as pd

from esw.config import get_settings
from esw.trading.backtest import mean_ci
from esw.trading.switching import study

pd.set_option("display.width", 200)
s = get_settings()
T = pd.read_parquet("data/curated/instrument.parquet").set_index("instrument_id").ticker
for f, label in (("1e6", "10 lakh"), ("1e7", "1 crore")):
    o, _ = study("IN_GOLD", float(f))
    o = o[o.spread_case.eq("small_1L") & o.hold_max.eq(20)].copy()
    o["tk"] = o.instrument_id.map(T)
    rows = []
    for name, x in (
        ("would have bought GOLDBEES", o[o.tk.eq("GOLDBEES")]),
        ("would have bought any richer fund", o),
    ):
        for g in (50, 100, 150):
            y = x[x.gap_bps >= g]
            if len(y) < 30:
                continue
            lo, hi = mean_ci(y.gross_bps, y.date, 1000, s.params.SEED)
            rows.append(
                (
                    label,
                    name,
                    g,
                    len(y),
                    y.date.dt.to_period("M").nunique(),
                    y.gross_bps.mean(),
                    lo,
                    hi,
                    (y.gross_bps > 0).mean(),
                )
            )
    print(
        pd.DataFrame(
            rows,
            columns=["floor", "buyer", "min_gap", "fund_days", "months", "gain_bps_20d", "lo", "hi", "hit"],
        )
        .round(2)
        .to_string()
    )
    b = o[o.tk.eq("GOLDBEES") & o.gap_bps.ge(50)]
    print(b.groupby(b.date.dt.year).gross_bps.agg(["size", "mean"]).round(0).T.to_string())
