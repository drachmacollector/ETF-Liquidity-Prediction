"""How often elevated gaps close and what a next-day entry would capture, by fund group (development data, before costs)."""

import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
p = pd.read_parquet(
    "data/derived/pricing/pricing_panel.parquet",
    columns=[
        "instrument_id",
        "date",
        "market",
        "group",
        "prem_bps",
        "b_bps",
        "dev_bps",
        "z",
        "excess_bps",
        "valid",
        "traded_value",
        "close",
        "volume",
    ],
)
cut = {"US": pd.Timestamp("2019-12-31"), "IN": pd.Timestamp("2023-12-31")}
p = p[p.date <= p.market.map(cut)].sort_values(["instrument_id", "date"])
E = (p.z.abs() >= 2) & (p.excess_bps.fillna(0) != 0) & (p.dev_bps.abs() >= 30)
g = p.groupby("instrument_id").prem_bps
sg = np.sign(p.dev_bps)
for k in range(1, 12):
    p[f"p{k}"] = g.shift(-k)


def rev(h):
    hit = pd.concat(
        [sg * (p[f"p{k}"] - p.b_bps) <= 0.5 * p.dev_bps.abs() for k in range(1, h + 1)], axis=1
    ).any(axis=1)
    full = p[[f"p{k}" for k in range(1, h + 1)]].notna().all(axis=1)
    return hit.where(hit | full).astype(float)


for h in (1, 3, 5):
    p[f"rev{h}"] = rev(h)
# captured convergence (bps, before costs) if entered at close t (not achievable) or close t+1, held 5 more days
p["cap0"] = sg * (p.prem_bps - p.p5)
p["cap1"] = sg * (p.p1 - p.p6)
q = p[E].copy()
q["side"] = np.where(q.dev_bps > 0, "premium", "discount")
q["month"] = q.date.dt.to_period("M")
a = q.groupby(["group", "side"]).agg(
    n=("z", "size"),
    inst_months=("month", lambda x: len(set(zip(q.loc[x.index, "instrument_id"], x, strict=True)))),
    med_gap=("dev_bps", lambda x: x.abs().median()),
    rev1=("rev1", "mean"),
    rev3=("rev3", "mean"),
    rev5=("rev5", "mean"),
    cap_if_same_close=("cap0", "mean"),
    cap_next_day=("cap1", "mean"),
    cap_next_med=("cap1", "median"),
)
print(a.round(2).to_string())
q["persist"] = (p.z.abs() > 2).groupby(p.instrument_id).rolling(5).sum().droplevel(0).reindex(q.index)
print("\nby days elevated in last 5")
print(
    q[q.group.isin(["US_COMM_PHYS", "US_COMM_FUT", "IN_GOLD", "IN_SILVER"])]
    .groupby(["group", "side", "persist"])
    .agg(
        n=("z", "size"),
        gap=("dev_bps", lambda x: x.abs().median()),
        rev5=("rev5", "mean"),
        next_day=("cap1", "mean"),
        med=("cap1", "median"),
    )
    .round(2)
    .to_string()
)
