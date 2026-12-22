"""P13 T13.3 exploration (US development data, to 2019): which same-day proxy explains ETF price moves the NAV misses?

`u` = daily change of the premium (div_bps); `m` = candidate move between the NAV strike and the ETF close.
A good proxy has a slope near 1 and shrinks the premium. Model estimate for internal research. Not investment advice.
"""

import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
END = pd.Timestamp("2019-12-31")
p = pd.read_parquet(
    "data/derived/pricing/pricing_panel.parquet",
    columns=["instrument_id", "date", "close", "nav", "prem_bps", "group", "valid", "nav_spike"],
    filters=[("date", "<=", END), ("market", "==", "US")],
)
s = pd.read_parquet("data/curated/series_daily.parquet", columns=["series_id", "date", "value"])
s = s[s["date"] <= END]
S = s.pivot(index="date", columns="series_id", values="value")


def med(x, n=20):
    return x.rolling(n, min_periods=10).median().shift(1)


def level(a, b):
    r = (S[a] / S[b]).dropna()
    return 1e4 * (r / med(r) - 1)


def daily(a, b):
    return 1e4 * (np.log(S[a]).diff() - np.log(S[b]).diff())


C = {
    "gold_fut_vs_lbma": level("gold_usd_fut", "gold_usd_navimpl"),
    "silver_fut_vs_lbma": level("silver_usd_fut", "silver_usd_navimpl"),
    "wti_yf_vs_eia": level("wti_fut", "wti_c1"),
    "hh_yf_vs_eia": level("hh_fut", "hh_c1"),
}
m = {
    "US:GLD": "gold_fut_vs_lbma",
    "US:IAU": "gold_fut_vs_lbma",
    "US:GLDM": "gold_fut_vs_lbma",
    "US:SLV": "silver_fut_vs_lbma",
    "US:USO": "wti_yf_vs_eia",
    "US:USL": "wti_yf_vs_eia",
    "US:DBO": "wti_yf_vs_eia",
    "US:BNO": "wti_yf_vs_eia",
    "US:UNG": "hh_yf_vs_eia",
    "US:UNL": "hh_yf_vs_eia",
}
v = p[p["valid"]].copy()
for i, k in m.items():
    g = v[v.instrument_id.eq(i)].set_index("date")
    x = C[k].reindex(g.index)
    ok = x.notna() & (x.abs() < 500)
    a = g.prem_bps[ok]
    b = x[ok]
    if len(a) < 50:
        print(i, "few")
        continue
    beta = np.polyfit(b.clip(*b.quantile([0.01, 0.99])), a, 1)[0]
    print(
        i,
        k,
        "n",
        len(a),
        "corr {:.2f} beta {:.2f}".format(a.corr(b, method="spearman"), beta),
        f"sd prem {a.std():.0f} -> {(a - b).std():.0f}",
        f"med|prem| {a.abs().median():.0f} -> {(a - b).abs().median():.0f}",
        f"|proxy| med {b.abs().median():.1f}",
    )
# peers
fam = {
    "gold": ["US:GLD", "US:IAU", "US:GLDM"],
    "oil": ["US:USO", "US:USL", "US:DBO", "US:BNO", "US:UGA"],
    "gas": ["US:UNG", "US:UNL"],
    "broad": ["US:DBC", "US:GSG", "US:USCI"],
    "agri": ["US:DBA", "US:CORN", "US:WEAT", "US:SOYB"],
}
P = v.pivot(index="date", columns="instrument_id", values="prem_bps")
for f, ids in fam.items():
    q = P[[c for c in ids if c in P]]
    print(f)
    print(q.corr(method="spearman").round(2).to_string())
    for c in q:
        o = q.drop(columns=c)
        pm = o.median(axis=1).where(o.notna().sum(axis=1) >= 2)
        d = (q[c] - pm).dropna()
        if len(d):
            print(
                "  ",
                c,
                len(d),
                f"sd {q[c].reindex(d.index).std():.0f} -> {d.std():.0f} med|.| {q[c].reindex(d.index).abs().median():.0f} -> {d.abs().median():.0f}",
            )
