# How far does a fund stand from the middle fund of its metal WITHIN the day, against what the close shows?
import pandas as pd, numpy as np, sys

for f, start in (("in_5m.parquet", None), ("in_1h.parquet", None)):
    x = pd.read_parquet(f)
    x["t"] = pd.to_datetime(x["t"], utc=True).dt.tz_convert("Asia/Kolkata")
    x = x[x.Volume > 0]
    x["d"] = x.t.dt.tz_localize(None).dt.normalize()
    x["hm"] = x.t.dt.strftime("%H:%M")
    x["p"] = np.log((x.High + x.Low + x.Close) / 3)
    x["cr"] = x.Volume * x.Close / 1e7
    x = x[x.cr.gt(0)]
    # ratio of each fund to the volume-weighted middle of the metal; first take out each fund's level (median of the 5 days before, last bar)
    lvl = x.sort_values("t").groupby(["metal", "fund", "d"]).p.last().unstack("d")
    out = []
    for m, y in x.groupby("metal"):
        w = y.pivot_table(index="t", columns="fund", values="p")
        c = y.pivot_table(index="t", columns="fund", values="cr").fillna(0)
        big = c.groupby(c.index.normalize()).sum().median()
        keep = big[big >= 1].index
        w, c = w[keep], c[keep]
        rel = w.sub(w.median(axis=1), axis=0).where(w.notna().sum(axis=1).ge(4))
        day = rel.groupby(rel.index.normalize()).last()
        usual = day.rolling(5, min_periods=3).median().shift(1)
        dev = 1e4 * (rel - usual.reindex(rel.index.normalize()).set_index(rel.index))
        dev = dev.where(dev.abs() < 3000)
        z = pd.DataFrame({"dev": dev.stack(), "cr": c.stack()}).dropna().reset_index(names=["t", "fund"])
        z["metal"] = m
        out.append(z)
    z = pd.concat(out)
    z["d"] = z.t.dt.tz_localize(None).dt.normalize()
    z["hm"] = z.t.dt.strftime("%H:%M")
    print("\n##", f, "funds", z.groupby("metal").fund.nunique().to_dict())
    pers = (
        [("last 60 days", z.d >= z.d.min())]
        if "5m" in f
        else [
            ("Jan 2024-Mar 2026", z.d < "2026-04-01"),
            (
                "without storms",
                (z.d < "2026-04-01")
                & ~z.d.between("2025-10-01", "2025-10-31")
                & ~z.d.between("2026-01-12", "2026-02-13"),
            ),
            ("from Apr 2026", z.d >= "2026-04-01"),
        ]
    )
    for n, q in pers:
        for m in ("gold", "silver"):
            y = z[q & z.metal.eq(m)]
            nd = y.d.nunique()
            if not nd:
                continue
            last = y.sort_values("t").groupby(["fund", "d"]).dev.last()
            mx = y.groupby(["fund", "d"]).dev.max()
            over = (y.cr * y.dev.clip(lower=0).where(y.dev >= 50, 0) / 1e4).sum()
            print(
                f"{n:20s}{m:7s} days {nd} money {y.cr.sum():9.0f} cr | fund-days 0.5% dearer than the others: some moment {100 * (mx >= 50).mean():4.1f}%, at the close {100 * (last >= 50).mean():4.1f}% | 1%: {100 * (mx >= 100).mean():4.1f}% vs {100 * (last >= 100).mean():4.1f}% | paid too much vs other funds (from 0.5%) Rs {over:6.1f} cr = Rs {1e5 * over / y.cr.sum():5.0f} per lakh"
            )
            if "5m" in f:
                b = (
                    y.assign(
                        slot=np.where(
                            y.hm < "09:30",
                            "9:15-9:30",
                            np.where(
                                y.hm < "10:00",
                                "9:30-10:00",
                                np.where(y.hm < "15:00", "10:00-15:00", "15:00-15:30"),
                            ),
                        )
                    )
                    .groupby("slot")
                    .apply(
                        lambda k: pd.Series(
                            {
                                "share of money": k.cr.sum() / y.cr.sum(),
                                "mean |gap| bps (money weighted)": (k.dev.abs() * k.cr).sum() / k.cr.sum(),
                                "share of money >=50bps dear": k.cr[k.dev >= 50].sum() / k.cr.sum(),
                            }
                        ),
                        include_groups=False,
                    )
                )
                print(b.round(3).to_string())
