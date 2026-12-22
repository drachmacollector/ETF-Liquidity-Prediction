"""P17 part 1: why were 2021-2023 weak? Contract period by contract period, development years only."""

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.trading import carry as C

s = get_settings()
x = C._inputs("gold", s)
f = x["f"]
d = f.index
b = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
b = b[b.underlying.eq("mcx_gold") & b.date.le("2023-12-31")].set_index("date").reindex(d)
at = d[f.roll.to_numpy(bool)]
at = at[at >= "2015-01-01"]
days = np.r_[0.0, np.diff(d.to_numpy()) / np.timedelta64(1, "D")]
cash = pd.Series((1 - x["margin"]) * x["bill"].to_numpy() * days / 365, index=d)
# smooth price of the held contract against metal: 11-day centred median of log(F/S) within contract
lb = np.log(b.F1 / b.S)
rich = 1e4 * (lb - np.log1p(b.r / 100 * b.d1 / 365))
rows = []
for a, z in zip(at[:-1], at[1:]):
    p = d[(d >= a) & (d < z)]
    c0 = lb[p[:8]].median()
    c1 = lb[p[-8:]].median()
    r = dict(
        start=a.date(),
        days=(z - a).days,
        bill=100 * b.r[a],
        slope=b.slope.shift(1)[a],
        richness_in=rich[p[:8]].median(),
        richness_out=rich[p[-8:]].median(),
        interest=1e4 * cash[(d > a) & (d <= z)].sum(),
        premium=1e4 * (c0 - c1),
        cost=x["turn"][d.get_loc(a)] + 2 * x["half"][d.get_loc(a)],
    )
    r["gain"] = r["interest"] - r["premium"] - r["cost"]
    rows.append(r)
t = pd.DataFrame(rows)
t["bill"] /= 100
pd.set_option("display.width", 220)
print(t.round(1).to_string())
t["y"] = pd.to_datetime(t.start).dt.year
print(t.groupby("y")[["interest", "premium", "cost", "gain", "richness_in", "richness_out"]].sum().round(0))
print(
    "corr gain with: ",
    t[["slope", "bill", "richness_in"]].corrwith(t.gain).round(2).to_dict(),
    "bill-slope",
    np.corrcoef(t.bill - t.slope, t.gain)[0, 1].round(2),
)
