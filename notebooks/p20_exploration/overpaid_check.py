"""P20 G3 check: was the premium that buyers paid a real loss? Money traded on dear days, at the day's average price, against (a) metal
in India and (b) the middle fund of the metal, 5 and 20 trading days later. And: what would following the evening-before signal have
saved, counting every day, also those where it cost money?"""

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
pd.set_option("display.width", 250)
B, K = "data/held_out/in_all/", ["instrument_id", "date"]
inst = pd.read_parquet(B + "curated/instrument.parquet").set_index("instrument_id")
p = pd.read_parquet(
    B + "derived/pricing/pricing_panel.parquet",
    columns=[*K, "group", "close", "nav", "prem_bps", "b_bps", "dev_bps", "volume", "traded_value"],
)
p = p[p["group"].isin(["IN_GOLD", "IN_SILVER"]) & p["date"].ge("2023-09-01")].sort_values(
    K, ignore_index=True
)
w = pd.read_parquet(B + "derived/waterfall/waterfall_daily.parquet", columns=[*K, "k", "domestic_spot_inr"])
p = p.merge(w, on=K, how="left")
p["avg"] = p["traded_value"] / p["volume"].where(p["volume"] > 0)
p["cr"] = p["traded_value"] / 1e7
p["metal"] = p["k"] * p["domestic_spot_inr"]
res = []
for gr, x in p.groupby("group"):
    W = {
        c: x.pivot(index="date", columns="instrument_id", values=c)
        for c in ("close", "avg", "nav", "metal", "cr", "dev_bps", "b_bps", "traded_value", "prem_bps")
    }
    cl, av = W["close"].ffill(limit=5), W["avg"]
    dev_avg = 1e4 * (av / W["nav"] - 1) - W["b_bps"]
    adv = W["traded_value"].fillna(0).rolling(10, min_periods=5).median()
    per = av.index >= "2024"
    for h in (5, 20):
        r_etf = np.log(cl.shift(-h) / av)
        r_met = np.log(W["metal"].ffill(limit=3).shift(-h) / W["metal"])
        r_mid = r_etf.where(adv.ge(1e7)).median(axis=1)
        for name, on in (
            ("dear, avg price 0.5%+", dev_avg >= 50),
            ("dear 1%+", dev_avg >= 100),
            ("cheap 0.5%+", dev_avg <= -50),
        ):
            m = on & W["cr"].gt(0) & per[:, None]
            a, b = (W["cr"] * (r_met - r_etf)).where(m), (W["cr"] * r_etf.rsub(r_mid, axis=0)).where(m)
            paid = (W["cr"] * dev_avg / 1e4).where(m)
            res.append(
                {
                    "metal": gr,
                    "days later": h,
                    "case": name,
                    "traded cr": W["cr"].where(m).sum().sum(),
                    "above usual cr": paid.sum().sum(),
                    "lost against Indian metal": a.sum().sum(),
                    "covered": W["cr"].where(m & a.notna()).sum().sum() / W["cr"].where(m).sum().sum(),
                    "lost against middle fund": b.sum().sum(),
                }
            )
    # the evening before: own fund at least `lim` dearer than the cheapest liquid fund -> buy that one tomorrow at the average price
    for floor in (1e8, 1e9):
        d0, a0 = W["dev_bps"].shift(1), adv.shift(1)
        score = d0.where(a0.ge(floor))
        best = score.min(axis=1)
        pick = score.fillna(np.inf).idxmin(axis=1)
        alt = pd.Series(
            [dev_avg.at[t, f] if np.isfinite(best[t]) else np.nan for t, f in pick.items()], index=pick.index
        )
        for lim in (50, 100, 200):
            on = d0.sub(best, axis=0).ge(lim) & W["cr"].gt(0) & per[:, None]
            save = (W["cr"] * dev_avg.sub(alt, axis=0) / 1e4).where(on)
            later = {}
            for h in (20,):
                own = np.log(cl.shift(-h) / av)
                oth = pd.Series(
                    [own.at[t, f] if np.isfinite(best[t]) else np.nan for t, f in pick.items()],
                    index=pick.index,
                )
                later[h] = (W["cr"] * own.rsub(oth, axis=0)).where(on)
            day = save.sum(axis=1)
            res_line = {
                "metal": gr,
                "other fund trades cr/day": floor / 1e7,
                "flag at": lim,
                "days with flag": int(on.any(axis=1).sum()),
                "money cr": W["cr"].where(on).sum().sum(),
                "saved cr (all days, net)": save.sum().sum(),
                "right % of money": 100
                * W["cr"].where(on & (save > 0)).sum().sum()
                / W["cr"].where(on).sum().sum(),
                "gain after 20 days in traded prices cr": later[20].sum().sum(),
                "best 3 days share": day.nlargest(3).sum() / day.sum(),
            }
            print({k: (round(float(v), 2) if not isinstance(v, str) else v) for k, v in res_line.items()})
print(pd.DataFrame(res).round(2).to_string(index=False))
p["dev_avg"] = 1e4 * (p["avg"] / p["nav"] - 1) - p["b_bps"]
t = p[p["date"].ge("2024")]
o = t["cr"] * t["dev_avg"] / 1e4
d = (
    pd.DataFrame({"dear": o.where(t["dev_avg"] >= 50), "cheap": o.where(t["dev_avg"] <= -50), "cr": t["cr"]})
    .groupby([t["group"], t["date"]])
    .sum()
)
print(d.sort_values("dear", ascending=False).head(12).round(0).to_string())
print(d.sort_values("cheap").head(10).round(0).to_string())
