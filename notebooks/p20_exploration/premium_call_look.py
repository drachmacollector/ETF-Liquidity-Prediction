"""P20 G1: the premium call on 2024 to 2026: events instead of fund-days, all dear days (not only those of the exam), simple
alternatives, and why the fall was underestimated. Nothing is fitted here."""

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
pd.set_option("display.width", 230)
B = "data/held_out/in_all/"
RUN, DEV = "runs/20261223-092953_lockbox_in_all/", "runs/20261222-193050_models_dev/"
K = ["instrument_id", "date"]
inst = pd.read_parquet(B + "curated/instrument.parquet").set_index("instrument_id")
p = pd.read_parquet(
    B + "derived/pricing/pricing_panel.parquet",
    columns=[
        *K,
        "group",
        "close",
        "nav",
        "prem_bps",
        "b_bps",
        "s_bps",
        "dev_bps",
        "z",
        "valid",
        "lock_class",
        "traded_value",
    ],
)
p = p[p["group"].isin(["IN_GOLD", "IN_SILVER"])].sort_values(K, ignore_index=True)
g = p.groupby("instrument_id")
for h in (1, 3, 5):
    p[f"prem{h}"], p[f"close{h}"], p[f"nav{h}"], p[f"date{h}"] = (
        g[c].shift(-h) for c in ("prem_bps", "close", "nav", "date")
    )
    p[f"usual{h}"] = p[f"prem{h}"] - p["b_bps"]  # distance from the level that was usual on day t


def events(d, quiet=5):
    """Spells per metal: a new event after more than `quiet` trading days without any dear fund."""
    days = np.sort(p["date"].unique())
    out = pd.Series(index=d.index, dtype=object)
    for m, x in d.groupby("group"):
        u = np.sort(x["date"].unique())
        i = np.searchsorted(days, u)
        n = np.cumsum(np.r_[True, np.diff(i) > quiet])
        out.loc[x.index] = m[3:] + x["date"].map(dict(zip(u, n, strict=True))).astype(str).str.zfill(3)
    return out


# ---- all dear fund-days against those of the exam
q = pd.read_parquet(RUN + "oof/dprem_e_h5_IN_core.parquet")
p = p.merge(q[[*K, "d", "q50_final", "q10_final", "q90_final", "q50_B-AR"]], on=K, how="left")
t = p[p["date"].ge("2024") & p["dev_bps"].ge(100)]
print("dear 1%+ fund-days", len(t), "traded", t["traded_value"].gt(0).sum(), "in exam", t["d"].notna().sum())
print(
    t.assign(
        ex=t["d"].notna(), z2=t["z"].ge(2), lock=t["lock_class"].fillna("none"), later=t["prem5"].notna()
    )
    .groupby(["ex", "z2", "lock", "valid", "later"])
    .size()
)
for name, x in (
    ("exam", t[t["d"].notna()]),
    ("all with a price 5 days later", t[t["prem5"].notna() & t["traded_value"].gt(0)]),
):
    x = x.assign(ev=events(x), fell=x["prem_bps"] - x["prem5"])
    e = x.groupby("ev").agg(
        start=("date", "min"),
        end=("date", "max"),
        fund_days=("fell", "size"),
        funds=("instrument_id", "nunique"),
        gap=("dev_bps", "mean"),
        fell=("fell", "mean"),
        share=("fell", lambda v: (v > 0).mean()),
        after=("usual5", "mean"),
    )
    print(
        "\n",
        name,
        len(x),
        "fund-days",
        len(e),
        "events; fell in",
        round((x["fell"] > 0).mean(), 3),
        "of days;",
        int((e["fell"] > 0).sum()),
        "of",
        len(e),
        "events; mean fall",
        round(x["fell"].mean()),
        "per event",
        round(e["fell"].mean()),
    )
    print(e.round(2).to_string())
# ---- how trivial is it? the same measure for ordinary days, and the simplest rule "all of it goes"
x = p[p["date"].ge("2024") & p["prem5"].notna() & p["traded_value"].gt(0) & p["dev_bps"].notna()].copy()
x["fell"] = x["prem_bps"] - x["prem5"]
x["size"] = pd.cut(x["dev_bps"], [-1e5, -200, -100, -50, 0, 50, 100, 200, 300, 500, 1e5])
r = x.groupby("size").agg(
    days=("fell", "size"),
    gap=("dev_bps", "mean"),
    fell=("fell", "mean"),
    median=("fell", "median"),
    share=("fell", lambda v: (v > 0).mean()),
    left=("usual5", "mean"),
)
print("\nall fund-days by gap\n", r.round(2).to_string())
o = pd.read_parquet(DEV + "oof/dprem_e_h5_IN_core.parquet")
pp = p[[*K, "dev_bps"]]
o = o.merge(
    pd.read_parquet("data/derived/pricing/pricing_panel.parquet", columns=[*K, "dev_bps"]), on=K, how="left"
)
a = pd.concat([o, q.merge(pp, on=K)], ignore_index=True)
a = a[a["dev_bps"].ge(100)]
a["fell"], a["said"], a["simple"] = -a["d"], -a["q50_final"], -a["q50_B-AR"]
a["all"] = a["dev_bps"]
y = a.groupby(a["date"].dt.year).agg(
    n=("fell", "size"),
    gap=("dev_bps", "mean"),
    fell=("fell", "mean"),
    said=("said", "mean"),
    simple=("simple", "mean"),
)
for c in ("said", "simple", "all"):
    y["err_" + c] = (a[c] - a["fell"]).abs().groupby(a["date"].dt.year).mean()
y["share_gone"] = a["fell"].groupby(a["date"].dt.year).sum() / a["dev_bps"].groupby(a["date"].dt.year).sum()
y["share_said"] = a["said"].groupby(a["date"].dt.year).sum() / a["dev_bps"].groupby(a["date"].dt.year).sum()
print("\nper year, dear 1% or more\n", y.round(2).to_string())
