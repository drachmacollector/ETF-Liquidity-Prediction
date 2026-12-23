"""P20 G1 with G2: does the premium call depend on the pressure alarm? Per fund (Mirae first), all fund-days 1% or more dear with a
price five days later; and what a buyer or holder of a dear fund gained by using another fund of the same metal."""

import io
import sys
from contextlib import redirect_stdout

import numpy as np
import pandas as pd

sys.path.insert(0, "notebooks/p20_exploration")
sys.argv = ["x"]
with redirect_stdout(io.StringIO()):
    import premium_call_look as L
    import squeeze_rule as Q
p, z = L.p, Q.z
z["group"], z["alarm"] = (
    z["metal"].map({"gold": "IN_GOLD", "silver": "IN_SILVER"}),
    (z["r_vol"] >= 0.9) & (z["r_ind"] >= 0.9),
)
x = p[p["date"].ge("2024") & p["traded_value"].gt(0) & p["prem5"].notna()].merge(
    z[["group", "date", "alarm"]], on=["group", "date"], how="left"
)
x["alarm"] = x["alarm"].eq(True)
x["unusual"] = x["z"].ge(2)
for h in (1, 3, 5):
    x[f"fell{h}"] = x["prem_bps"] - x[f"prem{h}"]
x["ticker"] = x["instrument_id"].map(L.inst["ticker"])
for lim in (100, 200, 300):
    d = x[x["dev_bps"].ge(lim)]
    for k in (["alarm"], ["unusual"], ["unusual", "alarm"]):
        r = d.groupby(k).agg(
            n=("fell5", "size"),
            months=("date", lambda v: v.dt.to_period("M").nunique()),
            gap=("dev_bps", "mean"),
            fell1=("fell1", "mean"),
            fell3=("fell3", "mean"),
            fell5=("fell5", "mean"),
            down1=("fell1", lambda v: (v > 0).mean()),
            down3=("fell3", lambda v: (v > 0).mean()),
            down5=("fell5", lambda v: (v > 0).mean()),
            half5=("fell5", lambda v: (v >= 0.5 * d.loc[v.index, "dev_bps"]).mean()),
        )
        print(lim, r.round(2).to_string())
d = x[x["dev_bps"].ge(100) & x["unusual"]]
d = d.assign(ev=L.events(d))
f = d.groupby("ticker").agg(
    n=("fell5", "size"),
    events=("ev", "nunique"),
    gap=("dev_bps", "mean"),
    fell5=("fell5", "mean"),
    down5=("fell5", lambda v: (v > 0).mean()),
    half5=("fell5", lambda v: (v >= 0.5 * d.loc[v.index, "dev_bps"]).mean()),
    worst=("fell5", "min"),
)
print(f.sort_values("n", ascending=False).round(2).to_string())
bad = d[d["fell5"] <= 0]
print(bad[["ticker", "date", "dev_bps", "fell5", "alarm"]].round(0).to_string())
