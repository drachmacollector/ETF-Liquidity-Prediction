"""P20 G2, first look: which pressure signals ran ahead of market-wide gaps (middle fund 2% or more from its usual level)?
Design years: to 2023. 2024 to 2026 are printed beside them only after the limits are set on the design years."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

pd.set_option("display.width", 250)
z = pd.read_parquet("data/derived/explain/pressure_inputs.parquet").sort_values(
    ["metal", "date"], ignore_index=True
)
z = z[z["funds"].ge(3)].reset_index(drop=True)
c = pd.read_parquet("data/derived/explain/market_gauge.parquet")
c["metal"] = c["group"].map({"IN_GOLD": "gold", "IN_SILVER": "silver"})
z = z.merge(c[["metal", "date", "high", "p"]], on=["metal", "date"], how="left")
H = 10
z["now"] = z["absgap"].ge(200)
z["soon"] = np.nan
for _, i in z.groupby("metal").groups.items():
    v = z.loc[i, "now"].to_numpy(float)
    a = np.full((len(v), H), np.nan)
    for k in range(1, H + 1):
        a[:-k, k - 1] = v[k:]
    z.loc[i, "soon"] = np.where(np.isnan(a).any(1), np.nan, np.nanmax(np.where(np.isnan(a), 0, a), axis=1))
z["lv5"], z["lv1"] = np.log(z["vol5"].clip(0.1, 50)), np.log(z["vol1"].clip(0.1, 50))
z["afut"], z["aindia"], z["alp_z"], z["afut_z"] = (
    z["fut3"].abs(),
    z["india5"].abs(),
    z["lp_z"].abs(),
    z["fut_z"].abs(),
)
z["arun5"], z["arun20"] = z["run5"].abs(), z["run20"].abs()
z["dfut"] = -z["fut3"]
z["wob"] = np.log(z["wobble_ratio"])
z["calm"] = ~z.groupby("metal")["now"].transform(lambda s: s.rolling(5, min_periods=1).max()).astype(bool)
cols = [
    "absgap",
    "wide",
    "spread",
    "lv1",
    "lv5",
    "lp_z",
    "alp_z",
    "india5",
    "afut",
    "afut_z",
    "dfut",
    "run5",
    "run20",
    "arun5",
    "arun20",
    "run60",
    "wobble",
    "wob",
    "etf_flow_agg20",
    "cot_mm_net_z",
    "gvz_z",
    "high",
    "p",
    "slope5",
]
e = z[z["calm"] & z["soon"].notna()]
r = []
for name, q in (
    ("2010-13", ("2010", "2013-12")),
    ("2014-19", ("2014", "2019-12")),
    ("2020-23", ("2020", "2023-12")),
    ("2024-26", ("2024", "2026-12")),
):
    x = e[e["date"].between(*map(pd.Timestamp, q))]
    r.append(
        pd.Series(
            {
                k: roc_auc_score(x.loc[x[k].notna(), "soon"], x.loc[x[k].notna(), k])
                if x[k].notna().sum() > 100 and x.loc[x[k].notna(), "soon"].nunique() == 2
                else np.nan
                for k in cols
            }
            | {"days": len(x), "yes": x["soon"].mean()},
            name=name,
        )
    )
print(pd.concat(r, axis=1).round(2).to_string())
z.to_parquet("data/derived/explain/pressure_table.parquet", index=False)
