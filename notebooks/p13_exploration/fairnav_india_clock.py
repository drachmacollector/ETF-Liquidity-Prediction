"""P13 T13.3 exploration (Indian development data, to 2023): what clock does the Indian gold/silver NAV run on?

Daily NAV return regressed on candidate gold moves (same day / day before). Model estimate for internal research.
Not investment advice.
"""

import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
END = pd.Timestamp("2023-12-31")
w = pd.read_parquet("data/derived/waterfall/waterfall_daily.parquet", filters=[("date", "<=", END)])
w = w[w["valid"]]
s = pd.read_parquet("data/curated/series_daily.parquet", columns=["series_id", "date", "value"])
s = s[s["date"] <= END]
S = s[
    s.series_id.isin(
        ["gold_usd_fut", "gold_usd_navimpl", "silver_usd_fut", "silver_usd_navimpl", "usdinr_yf", "usdinr"]
    )
].pivot(index="date", columns="series_id", values="value")
ib = pd.read_parquet("data/curated/spot_street.parquet")
ib = ib[(ib["date"] <= END) & ib.purity.astype(int).eq(999)]
T = pd.read_parquet("data/curated/instrument.parquet").set_index("instrument_id")["ticker"]
for metal, funds in (
    ("gold", ["HDFCGOLD", "GOLD1", "GOLDBEES", "SBIGOLD"]),
    ("silver", ["SILVERBEES", "SILVERIETF", "SILVER"]),
):
    for lo, hi in ((2012, 2015), (2016, 2019), (2020, 2023)):
        for f in funds:
            g = (
                w[w.instrument_id.map(T).eq(f) & w.date.dt.year.between(lo, hi)]
                .set_index("date")
                .sort_index()
            )
            if len(g) < 150:
                continue
            X = {"nav": g.nav, "px": g.close, "spot": g.domestic_spot_inr, "duty": 1 + g.duty_total_pct / 100}
            for n, c in (("comex", f"{metal}_usd_fut"), ("lbma", f"{metal}_usd_navimpl")):
                a = S[c].dropna()
                X[n + "0"] = a.reindex(a.index.union(g.index)).ffill().reindex(g.index)
                b = a.copy()
                b.index = b.index + pd.Timedelta(days=1)
                X[n + "1"] = b.reindex(b.index.union(g.index)).ffill().reindex(g.index)
            for n, c in (("fxyf", "usdinr_yf"), ("fxfred", "usdinr")):
                a = S[c].dropna()
                X[n + "0"] = a.reindex(a.index.union(g.index)).ffill().reindex(g.index)
                b = a.copy()
                b.index = b.index + pd.Timedelta(days=1)
                X[n + "1"] = b.reindex(b.index.union(g.index)).ffill().reindex(g.index)
            for ses in ("AM", "PM"):
                q = (
                    ib[ib.metal.eq(metal) & ib.session.eq(ses)]
                    .drop_duplicates("date")
                    .set_index("date")
                    .price_inr
                )
                X["ibja" + ses] = q.reindex(g.index)
            R = np.log(pd.DataFrame(X)).diff().clip(-0.06, 0.06)
            y = R["nav"] - R["duty"]
            cols = ["comex0", "comex1", "lbma0", "lbma1", "fxyf0", "fxyf1", "fxfred0", "fxfred1"]
            d = pd.concat([y, R[cols]], axis=1).dropna()
            c = np.linalg.lstsq(np.column_stack([np.ones(len(d)), d[cols]]), d[0], rcond=None)[0]
            r2 = (
                1
                - ((d[0] - np.column_stack([np.ones(len(d)), d[cols]]) @ c) ** 2).sum()
                / ((d[0] - d[0].mean()) ** 2).sum()
            )
            print(
                metal,
                f,
                lo,
                hi,
                len(d),
                f"R2 {r2:.2f}",
                dict(zip(cols, c[1:].round(2), strict=False)),
                f"| corr nav: spot {R.nav.corr(R.spot):.2f} px {R.nav.corr(R.px):.2f} ibjaAM {R.nav.corr(R.ibjaAM):.2f} ibjaPM {R.nav.corr(R.ibjaPM):.2f} | corr px: spot {R.px.corr(R.spot):.2f} comex1 {R.px.corr(R.comex1):.2f} lbma0 {R.px.corr(R.lbma0):.2f}",
            )
