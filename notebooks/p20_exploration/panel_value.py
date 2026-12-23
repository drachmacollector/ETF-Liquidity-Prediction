"""P20: what the frozen forecasts were worth on 2024 to 2026, in the panel's own questions. Arguments: call | warn | cost | chain.
Nothing is fitted here; thresholds come from the development years."""

import sys
import warnings

import numpy as np
import pandas as pd

from esw.config import get_settings, use_settings
from esw.evaluation import held_out

warnings.filterwarnings("ignore")
s = held_out.settings_for("in_all", get_settings())
use_settings(s)
RUN, DEV = "runs/20261223-092953_lockbox_in_all/", "runs/20261222-193050_models_dev/"
inst = pd.read_parquet(s.path("curated") / "instrument.parquet").set_index("instrument_id")
tick, mirae = inst["ticker"], set(inst.index[inst["is_mirae"].eq(True)])
pd.set_option("display.width", 220)
pnl = pd.read_parquet(
    s.path("derived") / "pricing" / "pricing_panel.parquet",
    columns=[
        "instrument_id",
        "date",
        "group",
        "close",
        "nav",
        "prem_bps",
        "dev_bps",
        "z",
        "traded_value",
        "volume",
        "lock_class",
    ],
)
pnl = pnl[pnl["group"].isin(["IN_GOLD", "IN_SILVER"])]
K = ["instrument_id", "date"]

if sys.argv[1] == "call":
    rows = []
    for h in (1, 3, 5):
        d = pd.read_parquet(RUN + f"oof/dprem_e_h{h}_IN_core.parquet").merge(
            pnl[[*K, "dev_bps"]], on=K, how="left"
        )
        q = pd.read_parquet(RUN + f"oof/rev_h{h}_IN_core.parquet")[[*K, "p_final", "y"]]
        d = d.merge(q, on=K, how="left")
        sg = np.sign(d["dev_bps"])
        d["fall"], d["said"], d["simple"] = -sg * d["d"], -sg * d["q50_final"], -sg * d["q50_B-AR"]
        for name, on in (
            ("dear, any unusual", sg > 0),
            ("dear 1% or more", d["dev_bps"] >= 100),
            ("dear 2% or more", d["dev_bps"] >= 200),
            ("cheap 1% or more", d["dev_bps"] <= -100),
            ("Mirae funds, dear or cheap 1%", d["instrument_id"].isin(mirae) & d["dev_bps"].abs().ge(100)),
        ):
            x = d[on]
            rows.append(
                {
                    "days ahead": h,
                    "case": name,
                    "fund-days": len(x),
                    "months": x["month"].nunique(),
                    "gap now": x["dev_bps"].abs().mean(),
                    "said it falls by": x["said"].mean(),
                    "it fell by": x["fall"].mean(),
                    "moved towards normal": (x["fall"] > 0).mean(),
                    "half gone": x["y"].mean(),
                    "correlation": x["said"].corr(x["fall"]),
                    "corr simple": x["simple"].corr(x["fall"]),
                    "mean error": (x["said"] - x["fall"]).abs().mean(),
                    "error simple": (x["simple"] - x["fall"]).abs().mean(),
                }
            )
    print(pd.DataFrame(rows).round(2).to_string(index=False))
elif sys.argv[1] == "warn":
    y = pd.read_parquet(RUN + "oof/y_h5_IN_all.parquet")
    z = pd.read_parquet(DEV + "oof/y_h5_IN_all.parquet")
    v = s.params_v2
    hi, wa = v.THR_HIGH["IN"][5], v.THR_WATCH["IN"][5]
    for g in ("IN_SILVER", "IN_GOLD"):
        # one alarm per metal: middle forecast of its funds; level = 95% point of the development days
        def idx(o):
            o = o[o["group"].eq(g)]
            return o.groupby("date").agg(
                p=("p_final", "median"),
                top=("p_final", "max"),
                high=("p_final", lambda x: (x >= hi).mean()),
                n=("p_final", "size"),
            )

        a, b = idx(y), idx(z)
        e = pd.read_parquet(s.path("derived") / "labels" / "episodes.parquet")
        e = e[e["group"].eq(g) & e["onset"].ge("2024")]
        starts = e.groupby("onset").size()
        print(g, "breakdowns started, by month:", e.groupby(e["onset"].dt.to_period("M")).size().to_dict())
        gab = pnl[pnl["group"].eq(g)].assign(a=lambda t: t["dev_bps"].abs()).groupby("date")["a"].median()
        for w0, w1 in (
            (("2025-09-22", "2025-10-24"), ("2025-12-22", "2026-02-06"))
            if g == "IN_SILVER"
            else (("2024-07-15", "2024-07-31"), ("2025-12-22", "2026-02-06"))
        ):
            t = a.loc[w0:w1].assign(gap=gab, starts=starts).fillna({"starts": 0})
            print((t * [100, 100, 100, 1, 1, 1]).round(1).to_string())
elif sys.argv[1] == "cost":
    p = pnl[pnl["date"].ge("2023-12-15")].copy()
    ok = p["traded_value"].gt(0) & p["lock_class"].ne("confirmed_locked") & p["dev_bps"].notna()
    p["adv"] = p.groupby("instrument_id")["traded_value"].transform(
        lambda x: x.fillna(0).rolling(10, min_periods=5).median()
    )
    liquid = ok & p["adv"].ge(1e7)
    best = (
        p[liquid].groupby(["group", "date"])["dev_bps"].quantile(0.25).rename("ref").reset_index()
    )  # a cheap quarter of liquid funds, not the single best
    p = p.merge(best, on=["group", "date"], how="left")
    p["over"] = p["dev_bps"] - p["ref"]
    y = pd.concat([pd.read_parquet(RUN + "oof/y_h5_IN_all.parquet")[[*K, "p_final"]]])
    p = p.merge(y, on=K, how="left").sort_values(K)
    g = p.groupby("instrument_id")
    p["signal"] = g["over"].shift(1) >= 100
    p["usual"] = p["dev_bps"].clip(lower=0)
    p["signal_usual"] = g["dev_bps"].shift(1) >= 100
    p = p[p["date"].ge("2024") & p["traded_value"].gt(0) & p["dev_bps"].notna()]
    p["cr_over"] = p["traded_value"] * p["over"].where(p["over"] >= 50, 0) / 1e4 / 1e7
    p["cr_usual"] = p["traded_value"] * p["usual"].where(p["usual"] >= 50, 0) / 1e4 / 1e7
    p["cr"] = p["traded_value"] / 1e7
    for by in (["group"], ["group", p["date"].dt.year]):
        t = p.groupby(by).agg(
            traded=("cr", "sum"), against_other=("cr_over", "sum"), against_usual=("cr_usual", "sum")
        )
        t["against_other flagged evening before"] = (
            p[p["signal"]]
            .groupby(by if len(by) == 1 else ["group", p.loc[p["signal"], "date"].dt.year])["cr_over"]
            .sum()
        )
        t["against_usual flagged"] = (
            p[p["signal_usual"]]
            .groupby(by if len(by) == 1 else ["group", p.loc[p["signal_usual"], "date"].dt.year])["cr_usual"]
            .sum()
        )
        print(t.round(0).to_string())
    m = (
        p.groupby(p["date"].dt.to_period("M"))[["cr_over", "cr_usual"]]
        .sum()
        .sort_values("cr_usual", ascending=False)
        .head(8)
    )
    print(m.round(0).to_string())
    f = p.groupby("instrument_id")[["cr", "cr_over", "cr_usual"]].sum()
    f["Mirae"] = f.index.isin(mirae)
    f.index = f.index.map(tick)
    print(f.sort_values("cr_usual", ascending=False).head(12).round(0).to_string())
    print(f[f["Mirae"]].round(0).to_string())
else:
    w = pd.read_parquet(s.path("derived") / "waterfall" / "waterfall_daily.parquet")
    w["fund"] = w["instrument_id"].map(tick)
    for fund, cases in (
        (
            "GOLDBEES",
            (
                ("2024-07-22", "2024-07-26"),
                ("2025-12-31", "2026-01-29"),
                ("2026-01-29", "2026-02-02"),
                ("2026-01-29", "2026-10-30"),
                ("2026-05-12", "2026-05-15"),
                ("2023-12-29", "2024-12-31"),
                ("2024-12-31", "2025-12-31"),
                ("2025-12-31", "2026-11-13"),
            ),
        ),
        (
            "SILVERBEES",
            (
                ("2024-07-22", "2024-07-26"),
                ("2025-10-01", "2025-10-15"),
                ("2025-10-15", "2025-10-27"),
                ("2026-01-29", "2026-02-02"),
                ("2026-01-29", "2026-10-30"),
                ("2023-12-29", "2024-12-31"),
                ("2024-12-31", "2025-12-31"),
                ("2025-12-31", "2026-11-13"),
            ),
        ),
    ):
        x = w[w["fund"].eq(fund)].set_index("date").sort_index()
        L = pd.DataFrame(
            {
                "world": np.log(x["g_usd"]),
                "rupee": np.log(x["fx"]),
                "duty": np.log1p(x["duty_total_pct"] / 100),
                "India premium": np.log(x["domestic_spot_inr"] / x["parity_inr"]),
                "NAV": np.log(x["nav"] / x["domestic_spot_inr"]),
                "ETF gap": np.log(x["close"] / x["nav"]),
                "ETF price": np.log(x["close"]),
            }
        ).dropna()
        r = []
        for a, b in cases:
            u, z = L[:a].iloc[-1], L[:b].iloc[-1]
            r.append(
                {
                    "from": L[:a].index[-1].date(),
                    "to": L[:b].index[-1].date(),
                    **(100 * (z - u)).round(1).to_dict(),
                    "world %": round(100 * np.expm1(z["world"] - u["world"]), 1),
                    "ETF %": round(100 * np.expm1(z["ETF price"] - u["ETF price"]), 1),
                }
            )
        print(fund)
        print(pd.DataFrame(r).to_string(index=False))
