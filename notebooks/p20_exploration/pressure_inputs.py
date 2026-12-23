"""P20 G2: one row per metal and trading day with signals of pressure in the metal itself, all known that night (before 08:00).
Output: data/derived/explain/pressure_inputs.parquet. No outcome is used, no fitting."""

import numpy as np
import pandas as pd

B, K = "data/held_out/in_all/", ["instrument_id", "date"]
rd = pd.read_parquet
inst = rd(B + "curated/instrument.parquet").set_index("instrument_id")
p = rd(B + "derived/pricing/pricing_panel.parquet",
       columns=[*K, "group", "dev_bps", "prem_bps", "s_bps", "traded_value", "volume", "close", "high", "low", "nav"])  # fmt: skip
w = rd(
    B + "derived/waterfall/waterfall_daily.parquet",
    columns=[*K, "g_usd", "fx", "domestic_spot_inr", "parity_inr", "k"],
)
bas = rd(B + "derived/basis/basis_daily.parquet")
f = rd(B + "derived/features/features_in.parquet",
       columns=[*K, "f6_lp_z", "f6_lp_med5", "f6_lp_chg20", "f13_etf_flow_agg20", "f13_cot_mm_net_z", "f12_gvz_z", "f9_india_days_to_dhanteras", "f9_india_days_to_budget"])  # fmt: skip
out = []
for m, grp in (("gold", "IN_GOLD"), ("silver", "IN_SILVER")):
    x = p[p["group"].eq(grp) & p["traded_value"].gt(0)].sort_values(K)
    # money traded in all funds of the metal, against its own middle value of the 60 days that ended 5 days ago
    x = x.merge(w, on=K, how="left")
    d = x.groupby("date").agg(
        funds=("dev_bps", "count"),
        gap=("dev_bps", "median"),
        prem=("prem_bps", "median"),
        traded=("traded_value", "sum"),
        spread=("dev_bps", lambda v: v.quantile(0.9) - v.quantile(0.1) if v.notna().sum() >= 5 else np.nan),
        wide=("dev_bps", lambda v: (v.abs() >= 100).mean()),
        world=("g_usd", "median"),
        fx=("fx", "median"),
        spot=("domestic_spot_inr", "median"),
        parity=("parity_inr", "median"),
    )
    d["absgap"] = x.assign(a=x["dev_bps"].abs()).groupby("date")["a"].median()
    ref = d["traded"].shift(5).rolling(60, min_periods=30).median()
    d["vol1"], d["vol5"] = d["traded"] / ref, d["traded"].rolling(5, min_periods=3).mean() / ref
    d["india"] = 1e4 * np.log(d["spot"] / d["parity"])
    d["india5"] = d["india"].rolling(5, min_periods=3).median()
    q = bas[bas["underlying"].eq("mcx_" + m)].set_index("date")
    d["fut"] = q["mispr_bps"].reindex(d.index)
    d["fut_z"] = q["mispr_z"].reindex(d.index)
    d["fut3"] = d["fut"].rolling(3, min_periods=2).median()
    d["slope"], d["slope5"] = (
        q["slope"].reindex(d.index),
        q["slope"].reindex(d.index).rolling(5, min_periods=3).median(),
    )
    lw = np.log(d["world"])
    d["run5"], d["run20"], d["run60"] = lw.diff(5), lw.diff(20), lw.diff(60)
    r = lw.diff()
    d["wobble"] = r.rolling(20, min_periods=15).std()
    d["wobble_ratio"] = r.rolling(5, min_periods=4).std() / r.rolling(250, min_periods=120).std()
    ff = f[f["instrument_id"].isin(inst.index[inst["group"].eq(grp)])].groupby("date")
    for c in f.columns[2:]:
        d[c[3:].lstrip("_")] = ff[c].median()
    out.append(d.assign(metal=m).reset_index())
z = pd.concat(out, ignore_index=True)
z.to_parquet("data/derived/explain/pressure_inputs.parquet", index=False)
print(z.groupby("metal").agg(["count"]).T.to_string())
