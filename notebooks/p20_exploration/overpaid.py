"""P20 G3: what buyers of gold and silver ETFs paid too much, 2024 to 16 Nov 2026, by four yardsticks, with the closing price and
with the day's average traded price (money traded / units traded)."""

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
pd.set_option("display.width", 250)
B, K = "data/held_out/in_all/", ["instrument_id", "date"]
inst = pd.read_parquet(B + "curated/instrument.parquet").set_index("instrument_id")
p = pd.read_parquet(B + "derived/pricing/pricing_panel.parquet",
                    columns=[*K, "group", "open", "high", "low", "close", "nav", "prem_bps", "b_bps", "dev_bps", "volume", "traded_value", "lock_class"])  # fmt: skip
p = p[p["group"].isin(["IN_GOLD", "IN_SILVER"]) & p["date"].ge("2023-10-01")].sort_values(
    K, ignore_index=True
)
p["avg"] = p["traded_value"] / p["volume"].where(p["volume"] > 0)
bad = (p["avg"] < 0.995 * p["low"]) | (p["avg"] > 1.005 * p["high"])
print("average price outside the day's range:", int(bad.sum()), "of", int(p["avg"].notna().sum()))
p.loc[bad, "avg"] = np.nan
w = pd.read_parquet(B + "derived/waterfall/waterfall_daily.parquet", columns=[*K, "k", "domestic_spot_inr"])
p = p.merge(w, on=K, how="left")
g = p.groupby("instrument_id")
p["adv"] = g["traded_value"].transform(lambda x: x.fillna(0).rolling(10, min_periods=5).median())
for n, c in (("close", "close"), ("avg", "avg")):
    p["dev_" + n] = 1e4 * (p[c] / p["nav"] - 1) - p["b_bps"]
    ref = (
        p[p["adv"].ge(1e7) & p["traded_value"].gt(0) & p["dev_" + n].notna()]
        .groupby(["group", "date"])["dev_" + n]
        .quantile(0.25)
    )
    med = (
        p[p["adv"].ge(1e7) & p["traded_value"].gt(0) & p["dev_" + n].notna()]
        .groupby(["group", "date"])["dev_" + n]
        .median()
    )
    p = p.merge(ref.rename("q25_" + n).reset_index(), on=["group", "date"], how="left").merge(
        med.rename("med_" + n).reset_index(), on=["group", "date"], how="left"
    )
    p["other_" + n], p["mid_" + n] = p["dev_" + n] - p["q25_" + n], p["dev_" + n] - p["med_" + n]
    # against metal in India: distance of price from the local spot value of the units, less its own usual level (60 days)
    x = (
        1e4 * np.log(p[c] * 1.0 / (p["nav"]))
        if False
        else 1e4 * np.log(p[c] / (p["k"] * p["domestic_spot_inr"]))
    )
    p["local_" + n] = x - x.groupby(p["instrument_id"]).transform(
        lambda s: s.shift(1).rolling(60, min_periods=20).median()
    )
g = p.groupby("instrument_id")
p["flag"] = g["dev_close"].shift(1) >= 100
t = p[p["date"].ge("2024") & p["traded_value"].gt(0)].copy()
t["cr"] = t["traded_value"] / 1e7
print("traded Rs crore", round(t["cr"].sum()))
for m in ("dev", "other", "mid", "local"):
    for n in ("close", "avg"):
        v = t[f"{m}_{n}"]
        r = {}
        for lim in (0, 50, 100):
            q = t["cr"] * v / 1e4
            r[f"dear>{lim}"] = q[v > lim].sum()
        r["cheap<-50"], r["net"] = (t["cr"] * v / 1e4)[v < -50].sum(), (t["cr"] * v / 1e4).sum()
        r["flag share of >50"] = (t["cr"] * v / 1e4)[(v > 50) & t["flag"]].sum() / r["dear>50"]
        print(f"{m:6s}{n:6s}", {k: round(float(x), 2 if "share" in k else 0) for k, x in r.items()})
for m in ("dev_avg", "mid_avg", "other_avg"):
    t["o"] = t["cr"] * t[m].where(t[m] >= 50, 0) / 1e4
    print(m, t.groupby(["group", t["date"].dt.year])["o"].sum().round(0).to_dict())
f = t.groupby("instrument_id").agg(cr=("cr", "sum"), days=("cr", "size"))
for m in ("dev_close", "dev_avg", "mid_avg", "other_avg"):
    f[m] = (t["cr"] * t[m].where(t[m] >= 50, 0) / 1e4).groupby(t["instrument_id"]).sum()
    f[m + "_per100"] = 100 * f[m] / f["cr"]
f["group"], f["mirae"], f.index = (
    inst["group"].reindex(f.index),
    inst["is_mirae"].reindex(f.index).eq(True),
    f.index.map(inst["ticker"]),
)
for gr, x in f[f["cr"] > 100].groupby("group"):
    print(gr)
    print(x.drop(columns="group").sort_values("dev_avg_per100").round(3).to_string())
