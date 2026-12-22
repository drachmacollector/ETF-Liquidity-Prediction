"""ETF-against-future trade split by how cheap the fund is to trade; reads the latest `esw study hedged` run."""

import glob

import pandas as pd

from esw.config import get_settings
from esw.trading.backtest import mean_ci, one_position_at_a_time
from esw.trading.spread import load_model

pd.set_option("display.width", 220)
s = get_settings()
r = sorted(glob.glob("runs/*_study_hedged"))[-1]
o = pd.read_parquet(r + "/predictions.parquet")
o = o[o.hold_max == 20]
m = load_model(s)
k = o[["instrument_id", "date"]].drop_duplicates()
e = m.estimate(k.instrument_id, k.date, 1e5)
k["c1"] = e.central.to_numpy()
o = o.merge(k, on=["instrument_id", "date"])
T = pd.read_parquet("data/curated/instrument.parquet").set_index("instrument_id").ticker
rows = []
for case in ("small_1L", "central_10L"):
    for name, lo, hi in (
        ("cheap to trade (<=10 bps)", 0, 10),
        ("medium (10-25)", 10, 25),
        ("expensive (>25)", 25, 1e9),
    ):
        for g in (100, 200):
            x = o[o.spread_case.eq(case) & o.c1.gt(lo) & o.c1.le(hi) & o.dev_bps.abs().ge(g)].sort_values(
                ["instrument_id", "date"]
            )
            x = x[one_position_at_a_time(x)]
            if len(x) < 8:
                rows.append((case, name, g, len(x)))
                continue
            a, b = mean_ci(x.net_bps, x.date, 1000, s.params.SEED)
            rows.append(
                (
                    case,
                    name,
                    g,
                    len(x),
                    x.date.dt.to_period("M").nunique(),
                    x.gross_bps.mean(),
                    x.cost_bps.mean(),
                    x.net_bps.mean(),
                    a,
                    b,
                    (x.net_bps > 0).mean(),
                    x.capacity.median() / 1e5,
                )
            )
print(
    pd.DataFrame(
        rows,
        columns=[
            "order",
            "fund type",
            "gap",
            "n",
            "months",
            "gross",
            "cost",
            "net",
            "lo",
            "hi",
            "hit",
            "cap_lakh",
        ],
    )
    .round(1)
    .to_string()
)
