"""I-023: does a large move of the world price during the night announce a one-day break of Indian gold and silver ETFs?

World price of day t+1 in the price chain = New York close of day t, known before 08:00 on t+1. A first break day = middle fund 2% or more
from usual, none in the 10 trading days before. How often does a first break follow a night with a move of x% or more?"""

import numpy as np
import pandas as pd

from esw.brief import desk

d = desk.load()
s, c = d["stages"], d["chain"]
metal = d["funds"].drop_duplicates("instrument_id").set_index("instrument_id")["metal"]
c = c.assign(metal=c["instrument_id"].map(metal))
g = c.groupby(["metal", "date"])["g_usd"].median().reset_index()
g["night"] = 100 * g.groupby("metal")["g_usd"].pct_change().abs()
x = s.merge(g, on=["metal", "date"]).sort_values(["metal", "date"])
b = x["break_"].astype(float)
x["first"] = x["break_"] & b.groupby(x["metal"]).transform(lambda v: v.shift(1).rolling(10, min_periods=1).max()).fillna(0).eq(0)  # fmt: skip
rows = []
for (m, lo, hi), y in ((k, x[x["metal"].eq(k[0]) & x["date"].between(k[1], k[2])]) for k in (("gold", "2014", "2023-12-31"), ("silver", "2022", "2023-12-31"), ("gold", "2024", "2026-12-31"), ("silver", "2024", "2026-12-31"))):  # fmt: skip
    for lim in (2, 3, 4, 5):
        on = y["night"] >= lim
        rows.append({"metal": m, "years": f"{lo} to {hi[:4]}", "night move from, %": lim, "nights": int(on.sum()), "first break that day": int((on & y["first"]).sum()), "all first breaks": int(y["first"].sum())})  # fmt: skip
print(pd.DataFrame(rows).to_string(index=False))
z = x[x["first"] & x["date"].ge("2024")][["metal", "date", "gap", "night"]]
print(z.assign(gap=z["gap"] / 100).round(1).to_string(index=False))
assert np.isfinite(z["night"]).all()
