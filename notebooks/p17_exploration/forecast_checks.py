"""P17: two checks of the forecasts. (1) Cutting off later data must not change earlier signals. (2) Does the closing forecast
pick better dear-ETF trades?"""

import sys

import numpy as np
import pandas as pd

from esw.config import get_settings

s = get_settings()
if sys.argv[1] == "cut":
    from esw.models.inputs import _panel, gap_signals

    p = _panel("IN", s, False)
    p = p[p.group.isin(["IN_GOLD", "IN_SILVER"])].reset_index(drop=True)
    full = gap_signals(p).set_index(["instrument_id", "date"])
    for t in ("2016-06-30", "2019-09-30", "2022-03-08"):
        c = gap_signals(p[p.date <= t].reset_index(drop=True)).set_index(["instrument_id", "date"])
        f = full.loc[c.index]
        bad = [
            k
            for k in c
            if k.startswith("x_")
            and not np.allclose(c[k].astype(float), f[k].astype(float), equal_nan=True, atol=1e-9)
        ]
        print(t, len(c), "rows, changed signals:", bad)
else:
    from esw.trading.dear_etf import *
    from esw.trading.money_rules import MAIN

    o = pd.read_parquet("runs/20261222-193050_models_dev/oof/rev_h5_IN_core.parquet")
    tick = pd.read_parquet("data/curated/instrument.parquet").set_index("instrument_id").ticker
    o["fund"] = o.instrument_id.map(tick)
    for size in CONTRACTS:
        b = trades(fund_days(size, ("IN_GOLD", "IN_SILVER"), s), MAIN).merge(
            o[["fund", "date", "p_final"]], on=["fund", "date"], how="left"
        )
        print(
            size,
            len(b),
            "with forecast",
            b.p_final.notna().sum(),
            "rank match with gain",
            round(b[["p_final", "net"]].corr("spearman").iloc[0, 1], 2),
        )
        print(
            b.assign(q=pd.cut(b.p_final, [0, 0.3, 0.5, 0.7, 1]))
            .groupby("q", observed=True)
            .net.agg(["size", "mean"])
            .round(0)
            .T.to_string()
        )
