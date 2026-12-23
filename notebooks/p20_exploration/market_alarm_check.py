"""P20: the gauge of `market_alarm.py` against a simple alarm. Alarm = at least half of the metal's funds at HIGH. Simple alarm =
the middle gap of the funds today is above a limit, set so that 2014 to 2023 has the same number of alarm days. Event = the middle
gap reaches 2%; a new event needs 10 quiet days before. A spell of alarm days counts once (10 quiet days between spells)."""

import numpy as np
import pandas as pd

g = pd.read_parquet("data/derived/explain/market_gauge.parquet").sort_values(
    ["group", "date"], ignore_index=True
)


def spells(on, quiet=10):
    i = np.nonzero(on)[0]
    return i[np.r_[True, np.diff(i) > quiet]] if len(i) else i


for share in (0.3, 0.5, 0.7):
    for m, x in g.groupby("group"):
        x = x.reset_index(drop=True)
        dev = x["date"].lt("2024")
        a = (x["high"] >= share).to_numpy()
        k = int(a[dev].sum())
        lim = (
            np.sort(x.loc[dev, "gap"])[-k] if k else 208.0
        )  # silver had no alarm day before 2024: the limit of gold
        b = (x["gap"] >= lim).to_numpy()
        ev = spells((x["gap"] >= 200).to_numpy())
        for per, lo, hi in (("2014-23", "2014", "2023-12-31"), ("unseen 2024-26", "2024", "2027")):
            on = x["date"].between(lo, hi).to_numpy()
            r = {"alarm at": share, "metal": m, "years": per, "limit simple": round(lim)}
            for name, z in (("ours", a), ("simple", b)):
                st = [i for i in spells(z) if on[i]]
                e = [i for i in ev if on[i]]
                before = [next((i - j for j in range(max(0, i - 10), i) if z[j]), 0) for i in e]
                hit = [bool((x["gap"].iloc[i + 1 : i + 11] >= 200).any()) for i in st]
                r |= {
                    f"{name}: days": int(z[on].sum()),
                    f"{name}: spells": len(st),
                    f"{name}: 2% gap within 10 days": sum(hit),
                    "events": len(e),
                    f"{name}: warned before": sum(v > 0 for v in before),
                    f"{name}: days ahead": [int(v) for v in before if v],
                }
            print(r)
x = g[g["date"].ge("2024") & g["high"].ge(0.5)]
print(
    x.assign(
        high=lambda t: (100 * t["high"]).round(),
        p=lambda t: (100 * t["p"]).round(1),
        gap=lambda t: t["gap"].round(),
    ).to_string()
)
z = g[
    g["group"].eq("IN_SILVER") & g["date"].between("2025-09-29", "2025-10-17")
    | g["group"].eq("IN_SILVER") & g["date"].between("2025-12-22", "2026-02-03")
]
print(
    z.assign(
        high=lambda t: (100 * t["high"]).round(),
        p=lambda t: (100 * t["p"]).round(1),
        gap=lambda t: t["gap"].round(),
    ).to_string()
)
