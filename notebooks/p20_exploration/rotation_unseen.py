"""P20: the rule of D-069 on 2024 to 2026, once; neighbours beside it. Arguments: gold|silver, order size in rupees."""

import sys
import warnings

import numpy as np
import pandas as pd
import rotation_design as r

from esw.config import get_settings, use_settings
from esw.evaluation import held_out

warnings.filterwarnings("ignore")
r.s = held_out.settings_for("in_all", get_settings())
use_settings(r.s)
metal, size = sys.argv[1], float(sys.argv[2])
w = r.wide({"gold": "IN_GOLD", "silver": "IN_SILVER"}[metal], size)
inst = pd.read_parquet(r.s.path("curated") / "instrument.parquet").set_index("instrument_id")["ticker"]
gb = inst[inst.isin(["GOLDBEES", "SILVERBEES"]) & inst.index.isin(w["close"].columns)].index[0]
rows, start = [], "2023-12-29"
for signal, limit, floor, smooth, name in (
    ("dev_bps", 150, 1e7, 1, "RULE D-069"),
    ("dev_bps", 100, 1e7, 1, ""),
    ("dev_bps", 200, 1e7, 1, ""),
    ("dev_bps", 150, 1e7, 3, ""),
    ("dev_bps", 150, 1e6, 1, ""),
    ("prem_bps", 100, 1e7, 1, ""),
    ("prem_bps", 150, 1e7, 1, ""),
    ("prem_bps", 75, 1e7, 1, ""),
):
    x, log = r.rotate(w, start, limit, floor, signal, smooth, first=w["close"].columns.get_loc(gb))
    for b, z in ((inst[gb], r.bench(w, start, gb)), ("middle fund", r.bench(w, start, floor=1e7))):
        e = (x - z.reindex(x.index)).fillna(0)
        y, lo, hi = r.yearly(e)
        parts = {
            p: round(100 * e.loc[a:c].sum(), 2)
            for p, a, c in (("2024", "2024", "2024"), ("2025", "2025", "2025"), ("2026", "2026", "2026"))
        }
        no = e[~e.index.to_period("M").astype(str).isin(["2025-10", "2026-01", "2026-02"])]
        rows.append(
            {
                "rule": name or f"{signal} {limit} {floor / 1e7:g}cr {smooth}d",
                "against": b,
                "% a year": y,
                "lo": lo,
                "hi": hi,
                "switches": len(log),
                "cost": log["cost"].mean() if len(log) else np.nan,
                **parts,
                "without Oct25 Jan26 Feb26, total": 100 * no.sum(),
            }
        )
    if name:
        print(log.assign(**{"from": log["from"].map(inst), "to": log["to"].map(inst)}).round(0).to_string())
print(metal, size)
print(pd.DataFrame(rows).round(2).to_string(index=False))
