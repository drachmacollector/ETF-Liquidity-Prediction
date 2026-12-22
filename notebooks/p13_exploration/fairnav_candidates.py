"""P13 T13.3 exploration, development data: (a) IAU by year (its NAV clock changed), (b) India candidates.
Model estimate for internal research. Not investment advice."""

import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
US, IN = pd.Timestamp("2019-12-31"), pd.Timestamp("2023-12-31")
s = pd.read_parquet("data/curated/series_daily.parquet", columns=["series_id", "date", "value"])
S = s[
    (s.date <= US)
    & s.series_id.isin(["gold_usd_fut", "gold_usd_navimpl", "silver_usd_fut", "silver_usd_navimpl"])
].pivot(index="date", columns="series_id", values="value")
pc = ["instrument_id", "date", "close", "nav", "prem_bps", "b_bps", "group", "valid", "traded_value"]
p = pd.read_parquet("data/derived/pricing/pricing_panel.parquet", columns=pc)
p = p[p.valid]


def med(x, n=20):
    return x.rolling(n, min_periods=10).median().shift(1)


nc = pd.read_parquet("data/curated/nav_clock.parquet")
print(
    nc[nc.instrument_id.isin(["US:GLD", "US:IAU", "US:GLDM", "US:SLV"])][
        ["instrument_id", "effective_from", "effective_to", "nav_basis", "notes"]
    ].to_string()
)
for i, k in (("US:GLD", "gold"), ("US:IAU", "gold"), ("US:SLV", "silver")):
    r = (S[k + "_usd_fut"] / S[k + "_usd_navimpl"]).dropna()
    m = 1e4 * (r / med(r) - 1)
    g = p[p.instrument_id.eq(i) & (p.date <= US)].set_index("date")
    m = m.reindex(g.index)
    d = pd.DataFrame({"p": g.prem_bps, "a": 1e4 * (g.close / (g.nav * (1 + m / 1e4)) - 1), "m": m}).dropna()
    print(i)
    print(
        d.groupby(d.index.year)
        .apply(
            lambda x: pd.Series(
                {
                    "n": len(x),
                    "beta": np.polyfit(x.m.clip(-300, 300), x.p.clip(-300, 300), 1)[0],
                    "mad_raw": (x.p - x.p.median()).abs().median(),
                    "mad_adj": (x.a - x.a.median()).abs().median(),
                    "sd_raw": x.p.std(),
                    "sd_adj": x.a.std(),
                }
            )
        )
        .round(2)
        .to_string()
    )
w = pd.read_parquet(
    "data/derived/waterfall/waterfall_daily.parquet",
    columns=[
        "instrument_id",
        "date",
        "group",
        "nav",
        "close",
        "domestic_spot_inr",
        "street_inr",
        "traded_value",
        "valid",
        "duty_total_pct",
    ],
)
w = w[(w.date <= IN) & w.valid].sort_values(["instrument_id", "date"])
rows = []
for (grp, iid), g in w.groupby(["group", "instrument_id"]):
    g = g.set_index("date")
    if len(g) < 150:
        continue
    pr = 1e4 * (g.close / g.nav - 1)
    D = g.domestic_spot_inr
    A = {"raw": pr}
    for win in (5, 20):
        A[f"spot_k{win}"] = 1e4 * (
            g.close / (D * (g.nav / D).rolling(win, min_periods=win // 2).median().shift(1)) - 1
        )
    A["ibjaPM_k20"] = 1e4 * (
        g.close / (g.street_inr * (g.nav / g.street_inr).rolling(20, min_periods=10).median().shift(1)) - 1
    )
    A = pd.DataFrame(A).assign(liq=g.traded_value.fillna(0) >= 1e6, grp=grp, iid=iid)
    for c in ("raw", "spot_k5", "spot_k20", "ibjaPM_k20"):
        A["dev_" + c] = A[c] - A[c].rolling(60, min_periods=30).median().shift(1)
    rows.append(A.reset_index())
A = pd.concat(rows)
for grp, x in A[A.liq].groupby("grp"):
    x = x.dropna(subset=["dev_raw", "dev_spot_k20"])
    x["y"] = x.date.dt.year
    print(grp)
    print(
        x.groupby("y")[["dev_raw", "dev_spot_k5", "dev_spot_k20", "dev_ibjaPM_k20"]]
        .agg(lambda v: v.abs().median())
        .round(0)
        .join(x.groupby("y").size().rename("n"))
        .to_string()
    )
Q = A[A.liq]
for grp, x in Q.groupby("grp"):
    P = x.pivot(index="date", columns="iid", values="raw")
    n = P.notna().sum(axis=1)
    out = []
    for c in P:
        o = P.drop(columns=c)
        out.append((P[c] - o.median(axis=1).where(o.notna().sum(axis=1) >= 3)).rename(c))
    R = pd.concat(out, axis=1).stack().dropna()
    raw = P.stack().reindex(R.index)
    y = R.index.get_level_values(0).year
    print(grp, "peer-relative")
    print(
        pd.DataFrame(
            {
                "raw": raw.abs().groupby(y).median(),
                "peer": R.abs().groupby(y).median(),
                "n": R.groupby(y).size(),
            }
        )
        .round(0)
        .to_string()
    )
ps = pd.read_parquet("data/curated/in_spot_polls.parquet")
ps = ps[ps.date <= IN]
print(
    ps.groupby([ps.metal, ps.date.dt.year, "spot_time_local"])
    .size()
    .groupby(level=[0, 1])
    .nlargest(4)
    .to_string()[:3500]
)
