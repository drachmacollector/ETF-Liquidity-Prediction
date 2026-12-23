"""P20: one alarm per metal from the frozen breakdown cards, computed as it would run live.

Every test year: card of Part B refitted on all earlier rows (frozen procedure), then applied to EVERY fund and evening with
signals, also to days that the exam leaves out because a breakdown turned out to be running (known only later). Gauge of a metal:
share of its funds at the frozen HIGH level. Event: the middle fund of the metal is 2% or more away from its usual level (the
project's own limit). Beside it: a simple alarm on today's middle gap, set to the same number of alarm days in 2014 to 2023."""

import sys
import warnings

import numpy as np
import pandas as pd

from esw.config import get_settings, use_settings
from esw.evaluation import held_out, splits
from esw.models.inputs import signal_table
from esw.models.train import _stack, family_folds, make_card, read_configs

warnings.filterwarnings("ignore")
out = sys.argv[1]
base = get_settings()
opened = held_out.settings_for("in_all", base)
hi = base.params_v2.THR_HIGH["IN"][5]
parts = []
for s in (base, opened):  # development years from the normal store, 2024 on from the copy of the exam
    use_settings(s)
    c = read_configs(s)["y_IN_all"]
    sig = signal_table("IN", s)
    for year, hs in family_folds(c, s).items():
        card = make_card(c).fit(_stack([tr for _, tr, _ in hs.values()], c["card"]["signals"]))
        x = sig[sig["date"].dt.year.eq(year)].copy()
        x = x[x["x_abs_dev"].notna() & x["x_dist"].notna()]
        x["p"] = card.predict(x.assign(horizon=5))
        parts.append(x[["instrument_id", "date", "p", "x_abs_dev", "x_side"]])
p = pd.concat(parts, ignore_index=True)
ref = pd.read_parquet(
    opened.path("derived") / "pricing" / "pricing_panel.parquet",
    columns=["instrument_id", "date", "group", "traded_value", "close"],
)
p = p.merge(ref, on=["instrument_id", "date"], how="left")
# the same forecasts as in the exam where both exist
for run, lo in (("runs/20261222-193050_models_dev", "2014"), ("runs/20261223-092953_lockbox_in_all", "2024")):
    o = pd.read_parquet(f"{run}/oof/y_h5_IN_all.parquet", columns=["instrument_id", "date", "p_card"]).merge(
        p, on=["instrument_id", "date"]
    )
    print(
        run[-20:],
        "rows",
        len(o),
        "largest difference to the stored forecast",
        (o["p"] - o["p_card"]).abs().max(),
    )
p = p[p["group"].isin(["IN_GOLD", "IN_SILVER"]) & p["traded_value"].gt(0)]
g = (
    p.groupby(["group", "date"])
    .agg(
        funds=("p", "size"),
        high=("p", lambda v: (v >= hi).mean()),
        p=("p", "median"),
        gap=("x_abs_dev", "median"),
    )
    .reset_index()
)
g = g[g["funds"] >= 3]
g.to_parquet(out)
print(
    g.groupby([g["group"], g["date"].dt.year])
    .agg(days=("p", "size"), alarm50=("high", lambda v: (v >= 0.5).sum()), biggest=("gap", "max"))
    .round(0)
    .to_string()
)
