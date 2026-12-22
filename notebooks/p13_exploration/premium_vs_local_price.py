"""P13 exploration (development data only): is the Indian ETF 'premium to NAV' really the local gold premium?

Model estimate for internal research. Not investment advice.
"""

import pandas as pd

END = {"IN": "2023-12-31"}
w = pd.read_parquet("data/derived/waterfall/waterfall_daily.parquet")
w = w[w["date"] <= END["IN"]].sort_values(["instrument_id", "date"])
w["y"] = w["date"].dt.year
for grp in ("IN_GOLD", "IN_SILVER"):
    g = w[w["group"].eq(grp) & w["valid"]]
    liq = g[g["traded_value"].fillna(0) >= 1e6]
    t = liq.groupby("y").agg(
        n=("date", "size"),
        funds=("instrument_id", "nunique"),
        prem=("wf_nav_to_price", "median"),
        LP=("wf_parity_to_spot", "median"),
        fut=("wf_spot_to_future", "median"),
    )
    c = (
        liq.dropna(subset=["wf_nav_to_price", "wf_parity_to_spot"])
        .groupby("y")
        .apply(
            lambda x: pd.Series(
                {
                    "corr_lvl": x["wf_nav_to_price"].corr(x["wf_parity_to_spot"]),
                    "gap_med": (x["wf_nav_to_price"] - x["wf_parity_to_spot"]).median(),
                }
            )
        )
    )
    print(grp)
    print(t.join(c).round(2).to_string())
