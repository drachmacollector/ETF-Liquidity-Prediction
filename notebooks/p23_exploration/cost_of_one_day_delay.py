import pandas as pd, numpy as np
from esw.config import load_settings
from esw.value.metals import fund_days
from esw.value.overpaid import other_fund
from esw.evaluation import held_out
from esw.value.study import STORE
from esw.config import get_settings

s = held_out.settings_for(STORE, get_settings())
p = fund_days(s)
days = pd.DatetimeIndex(np.sort(p["date"].unique()))
p = p[~p["nav_old"]]
for k in (0, 1, 2):
    r = other_fund(p, s, days, delay=k).dropna(subset=["buyer"])
    for m in ("gold", "silver"):
        for n, q in (("2010-23", r.date.dt.year <= 2023), ("2024-26", r.date.dt.year >= 2024)):
            y = r[q & r.metal.eq(m)]
            if len(y):
                e = y.groupby("event").buyer.mean()
                print(
                    f"act {k} days after the signal | {m:6s} {n} | purchases {len(y):4d} episodes {len(e):3d} | Rs per lakh, average episode {10 * e.mean():6.0f} | better in {(e > 0).sum()} of {len(e)}"
                )
