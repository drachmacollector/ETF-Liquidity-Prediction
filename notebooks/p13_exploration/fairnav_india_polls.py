"""P13 T13.3 exploration (Indian development data): use the midday and late-afternoon MCX polls to time the NAV and the ETF close.
Model estimate for internal research. Not investment advice."""

import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
IN = pd.Timestamp("2023-12-31")
q = pd.read_parquet("data/curated/in_spot_polls.parquet")
q = q[q.date <= IN]
t = q.polled_at_ist
q["h"] = t.dt.hour + t.dt.minute / 60
print(
    q.groupby(["metal", pd.cut(q.h, [0, 11, 12, 13, 14, 15, 15.5, 16, 17, 18, 20, 24])], observed=True)
    .size()
    .unstack(0)
    .to_string()
)
print("polls per day", q.groupby(["metal", "date"]).size().groupby(level=0).value_counts().to_string())
mid = q[q.h < 15.5].sort_values("h").groupby(["metal", "date"]).last()[["price_inr", "h"]]
late = q[q.h >= 15.5].sort_values("h").groupby(["metal", "date"]).first()[["price_inr", "h"]]
b = mid.join(late, lsuffix="_m", rsuffix="_l", how="outer")
prev = b.groupby(level=0)["price_inr_m"].shift()
w = pd.read_parquet(
    "data/derived/waterfall/waterfall_daily.parquet",
    columns=["instrument_id", "date", "group", "nav", "close", "traded_value", "valid"],
)
w = w[(w.date <= IN) & w.valid & (w.traded_value.fillna(0) >= 1e6)].sort_values(["instrument_id", "date"])
w["prem"] = 1e4 * (w.close / w.nav - 1)
w["metal"] = w.group.map({"IN_GOLD": "gold", "IN_SILVER": "silver"})
w["dev"] = w.prem - w.groupby("instrument_id").prem.transform(
    lambda x: x.rolling(20, min_periods=10).median().shift(1)
)
w = w.merge(b.reset_index(), on=["metal", "date"])
w["mv"] = 1e4 * (w.price_inr_l / w.price_inr_m - 1)
bst = w.date.dt.tz_localize("Europe/London").dt.strftime("%z").eq("+0100")
w["bst"] = bst
x = w.dropna(subset=["dev", "mv"])
x = x[(x.mv.abs() < 400) & (x.dev.abs() < 500) & x.mv.ne(0)]
for k, g in x.groupby(["metal", "bst"]):
    c = np.polyfit(g.mv, g.dev, 1)[0]
    print(k, len(g), f"slope of premium on the midday-to-evening move {c:.2f} corr {g.mv.corr(g.dev):.2f}")
    for yr, h in g.groupby(pd.cut(g.date.dt.year, [2004, 2011, 2015, 2019, 2023])):
        if len(h) > 200:
            print("   ", yr, len(h), f"{np.polyfit(h.mv, h.dev, 1)[0]:.2f}")
P = pd.read_parquet(
    "data/derived/pricing/pricing_panel.parquet", columns=["instrument_id", "date", "prem_bps", "group"]
)
a = P[P.instrument_id.eq("US:IAU") & P.date.between("2010-09-01", "2011-03-01")].set_index("date").prem_bps
s = pd.read_parquet("data/curated/series_daily.parquet", columns=["series_id", "date", "value"])
S = s[
    s.series_id.isin(["gold_usd_fut", "gold_usd_navimpl"]) & s.date.between("2010-08-01", "2011-03-01")
].pivot(index="date", columns="series_id", values="value")
r = S.gold_usd_fut / S.gold_usd_navimpl
m = 1e4 * (r / r.rolling(20, min_periods=10).median().shift(1) - 1)
d = pd.DataFrame({"prem": a, "m": m}).dropna()
print(
    d.groupby(d.index.to_period("M"))
    .apply(lambda x: pd.Series({"corr": x.prem.corr(x.m), "beta": np.polyfit(x.m, x.prem, 1)[0]}))
    .round(2)
)
print(d.loc["2010-12-01":"2011-01-20"].round(0).T.to_string())
