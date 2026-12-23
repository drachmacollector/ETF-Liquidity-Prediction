"""After part 1 (exploratory): would a changed gold rule or trade rule have done better, on the development years AND on part 1?
Data: the capped copy of India (to 30 June 2025). Anything chosen here can only be judged on part 2 (D-061)."""

import itertools
import sys
import warnings

import numpy as np
import pandas as pd

from esw.config import get_settings, use_settings
from esw.evaluation import held_out
from esw.evaluation.lockbox_money import METALS, book_line
from esw.trading.carry_study import interval, monthly_steps
from esw.trading.dear_etf import DearRule, fund_days, trades
from esw.trading.gold_switch import Costs, Rule, cost_rule, load_market, simulate, spread

warnings.filterwarnings("ignore")
s = held_out.settings_for("in_part1", get_settings())
use_settings(s)
SEED, CUT = s.params.SEED, pd.Timestamp("2024-01-01")

if sys.argv[1] == "gold":
    m, rows = load_market("gold", s), []

    def line(name, x):
        q = monthly_steps(x["excess"])
        r = {"rule": name}
        for k, z in (
            ("2015-23", q[q.index.year < 2024]),
            ("2021-23", q[q.index.year.isin([2021, 2022, 2023])]),
            ("part 1", q[q.index.year >= 2024]),
        ):
            lo, hi = interval(z, SEED)
            r[k] = f"{1200 * z.mean():.1f} ({lo:.1f} to {hi:.1f})"
        y = x.loc[CUT:]
        rows.append(
            r
            | {
                "changes a year, part 1": y["position"].diff().abs().sum() / 1.5,
                "in futures": y["position"].mean(),
            }
        )

    for metal in (10.0, 28.0):
        c = Costs(metal_bps=metal)
        base = cost_rule(m, c)
        line(f"metal {metal:.0f}: always futures", simulate(m, Rule(always=True), c))
        for n, leave in itertools.product((10, 20), (0.0, -0.5, -1.0)):
            line(
                f"metal {metal:.0f}: {n} days, leave at {leave * base.enter:.0f}",
                spread(m, Rule(n, base.enter, leave * base.enter), c, 5),
            )
    print(pd.DataFrame(rows).round(2).to_string(index=False))
    x = monthly_steps(spread(m, cost_rule(m, Costs()), Costs(), 5)["excess"], CUT)
    print(
        "frozen rule by half-year:",
        (100 * x.groupby([x.index.year, (x.index.month - 1) // 6 + 1]).sum()).round(2).to_dict(),
    )
else:
    size = "Rs 1 lakh" if sys.argv[2] == "1" else "Rs 10 lakh"
    f = fund_days(size, METALS, s)
    b = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
    # what the future costs above T-bills in 20 trading days (28 days), from the curve of the day before, bps
    extra, curve = {}, {}
    for g, u in (("IN_GOLD", "mcx_gold"), ("IN_SILVER", "mcx_silver")):
        z = b[b["underlying"].eq(u)].set_index("date")
        extra[g] = (
            (100 * (z["slope"] - z["r"]) * 28 / 365)
            .rolling(20, min_periods=5)
            .median()
            .shift(1)
            .clip(lower=0)
        )
        curve[g] = (z["slope"] - z["r"]).rolling(20, min_periods=5).median().shift(1)
        print(
            u,
            "future dearer than T-bills, bps per 20 days, by year:",
            extra[g].groupby(extra[g].index.year).median().round(0).to_dict(),
        )
    rows = []

    def show(name, x):
        for metal, k in (("both", METALS), ("gold", ("IN_GOLD",)), ("silver", ("IN_SILVER",))):
            for per, on in (("2015-23", x["date"].lt(CUT)), ("part 1", x["date"].ge(CUT))):
                y = x[on & x["group"].isin(k)]
                r = book_line(y, SEED)
                rows.append(
                    {
                        "rule": name,
                        "metal": metal,
                        "period": per,
                        "trades": len(y),
                        "months": r.get("months"),
                        "net": r.get("net"),
                        "lo": r.get("lo"),
                        "hi": r.get("hi"),
                    }
                )

    show("frozen", trades(f, DearRule()))
    less = [
        d
        | {
            "gap": d["gap"]
            - extra[d["group"]].reindex(pd.DatetimeIndex(d["date"])).ffill(limit=5).fillna(0).to_numpy()
        }
        for d in f
    ]
    show("gap less the extra cost of the future at least 2%", trades(less, DearRule()))
    cheap = [
        d
        | {
            "gap": np.where(
                curve[d["group"]].reindex(pd.DatetimeIndex(d["date"])).ffill(limit=5).to_numpy() < 0,
                d["gap"],
                np.nan,
            )
        }
        for d in f
    ]
    show("only while the future costs less than T-bills", trades(cheap, DearRule()))
    show("gap at least 3%", trades(f, DearRule(gap_bps=300)))
    print(pd.DataFrame(rows).round(0).to_string(index=False))
    t = trades(f, DearRule())
    t = t[t["date"].ge(CUT)]
    on = t["date"].between("2024-07-23", "2024-07-26")
    print(
        "part 1 around the duty cut of 23 Jul 2024:",
        t[on].groupby("group")["net"].agg(["size", "mean"]).round(0).to_dict(),
        "| other days:",
        t[~on].groupby("group")["net"].agg(["size", "mean"]).round(0).to_dict(),
    )
    print(np.unique(t["fund"]).size, "funds")
