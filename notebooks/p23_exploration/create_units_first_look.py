# First look: whoever can CREATE units (market maker, fund house) sells them on the day after a "dear" evening.
import pandas as pd, numpy as np, sys
from esw.config import load_settings
from esw.value.metals import fund_days, event_id, KEY

s = load_settings()
p = fund_days(s)
w = pd.read_parquet(
    "data/derived/waterfall/waterfall_daily.parquet", columns=KEY + ["domestic_spot_inr", "parity_inr"]
)
p = p.merge(w, on=KEY, how="left").sort_values(KEY, ignore_index=True)
g = p.groupby("instrument_id")
# metal per unit: NAV over import cost, middle value of the 60 days before (so today's premium does not enter)
p["r"] = p["nav"] / p["parity_inr"]
p["content"] = g["r"].transform(lambda x: x.shift(1).rolling(60, min_periods=20).median())
p["metal_val"] = p["content"] * p["domestic_spot_inr"]
p["cost_unit"] = p[["nav", "metal_val"]].max(axis=1).where(p["metal_val"].notna())
p["edge"] = 1e4 * (p["avg"] / p["cost_unit"] - 1)
p["edge_nav"] = 1e4 * (p["avg"] / p["nav"] - 1)
g = p.groupby("instrument_id")
for c in ["edge", "edge_nav", "crore", "nav_old", "metal_val", "nav"]:
    p[c + "_1"] = g[c].shift(-1)
p["now_metal"] = 1e4 * (p["close"] / p["cost_unit"] - 1)
p["yr"] = p["date"].dt.year
days = pd.DatetimeIndex(np.sort(p["date"].unique()))


def show(name, on):
    x = p[on & p["edge_1"].notna() & ~p["nav_old_1"].eq(True) & p["crore_1"].gt(0)].copy()
    x["ev"] = event_id(x["date"], x["metal"], days)
    for per, q in (
        ("2010-2023", x["yr"] <= 2023),
        ("2024-2026", x["yr"] >= 2024),
        (
            "2024-26 without storms",
            (x["yr"] >= 2024)
            & ~x["date"].between("2025-10-01", "2025-10-31")
            & ~x["date"].between("2026-01-12", "2026-02-13"),
        ),
        ("from Apr 2026", x["date"] >= "2026-04-01"),
    ):
        for m in ("gold", "silver"):
            y = x[q & x["metal"].eq(m)]
            if len(y) < 3:
                print(f"{name:28s}{per:24s}{m:7s} n={len(y)}")
                continue
            e = y.groupby("ev")["edge_1"].mean()
            print(
                f"{name:28s}{per:24s}{m:7s} n={len(y):4d} events={len(e):3d} vs dearer of NAV/metal: mean {y.edge_1.mean():6.0f} median {y.edge_1.median():6.0f} >50bps {100 * (y.edge_1 > 50).mean():3.0f}% | event mean {e.mean():6.0f} events>50 {100 * (e > 50).mean():3.0f}% | vs NAV {y.edge_nav_1.mean():6.0f} | traded {y.crore_1.sum():8.0f} cr, at 10% share net of 0.5%: Rs {0.1 * (y.crore_1 * (y.edge_1 - 50) / 1e4).sum():6.1f} cr"
            )


base = p["gap_bps"].notna() & ~p["nav_old"]
show("dear 1% (usual)", base & (p["gap_bps"] >= 100) & (p["now_metal"] > 0))
show("1% above NAV AND metal", base & (p["now_metal"] >= 100))
show("2% above NAV AND metal", base & (p["now_metal"] >= 200))
