"""After part 2 (exploratory; no unseen Indian month is left): what the results mean, and which ideas deserve a live test.
Data: the copy of all Indian months to 16 November 2026. Arguments: gold | trade | wait."""

import sys
import warnings

import numpy as np
import pandas as pd

from esw.config import get_settings, use_settings
from esw.evaluation import held_out
from esw.evaluation.added_rules import calm_rule, whole_months, yearly
from esw.evaluation.lockbox_money import EVERY, METALS, book_line
from esw.evaluation.splits import market_days
from esw.trading import buyers, dear_etf
from esw.trading.carry_study import monthly_steps
from esw.trading.dear_etf import CONTRACTS, DearRule, contract_index, fund_days, trades
from esw.trading.gold_switch import Costs, Rule, cost_rule, load_market, simulate, spread

warnings.filterwarnings("ignore")
s = held_out.settings_for("in_all", get_settings())
use_settings(s)
SEED, T0, T1 = s.params.SEED, pd.Timestamp("2024-01-01"), pd.Timestamp("2025-07-01")
PERIODS = {
    "2015-23": ("2015", "2023"),
    "part 1": ("2024", "2025-06"),
    "part 2": ("2025-07", "2026-10"),
    "2024 on": ("2024", "2026-10"),
    "2015 on": ("2015", "2026-10"),
}


def show(r):
    return f"{r['value']:.1f} ({r['lo']:.1f} to {r['hi']:.1f})"


if sys.argv[1] == "gold":
    m, c, days = load_market("gold", s), Costs(), market_days("IN", s)
    runs = {
        "daily rule": spread(m, cost_rule(m, c), c, 5),
        "always the future": simulate(m, Rule(always=True), c),
        "calm rule": spread(m, calm_rule(m, c), c, 5),
    }
    q = {
        k: whole_months(monthly_steps(x["excess"], "2015-01-01"), days, m.dates[-1]) for k, x in runs.items()
    }
    q["daily rule minus always the future"] = q["daily rule"] - q["always the future"]
    print(
        pd.DataFrame(
            {k: {p: show(yearly(z[a:b], SEED)) for p, (a, b) in PERIODS.items()} for k, z in q.items()}
        ).T.to_string()
    )
    x = runs["daily rule"]
    print(
        "share in futures by half-year:",
        x["position"]
        .loc["2024":]
        .groupby([x.loc["2024":].index.year, x.loc["2024":].index.month > 6])
        .mean()
        .round(2)
        .to_dict(),
    )
    print(
        "worst 12 months in a row, %:", {k: round(100 * z.rolling(12).sum().min(), 1) for k, z in q.items()}
    )
elif sys.argv[1] == "trade":
    # both legs at the same hour: the future at the middle of its day's range instead of its night settlement
    size, rows = sys.argv[2], []
    col, sym, _ = CONTRACTS[size]
    f = pd.read_parquet(s.path("curated") / "futures_daily.parquet")
    f = f[
        f["source"].eq("in_mcx_fut_samco")
        & f["settle"].gt(0)
        & f["volume"].gt(0)
        & f["high"].gt(0)
        & f["low"].gt(0)
    ]
    funds = fund_days(size, METALS, s)
    end = pd.Timestamp(s.params.DATA_CUTOFF)
    from esw.basis.core import near_next

    shift = {}
    for g in METALS:
        x = f[f["symbol"].eq(sym[g])]
        near = near_next(x, market_days("IN", s), s.params_v2.ROLL_DAYS).set_index("date")["contract_id_1"]
        k = x.assign(d=np.log((x["high"] + x["low"]) / 2 / x["settle"])).set_index(["date", "contract_id"])[
            "d"
        ]
        ix = pd.MultiIndex.from_arrays([near.index, near.values])
        shift[g] = pd.Series(k.reindex(ix).to_numpy(), index=near.index)
        assert len(contract_index(sym[g], s, end))
    mid = [
        d
        | {
            "future": d["future"]
            + shift[d["group"]].reindex(pd.DatetimeIndex(d["date"])).fillna(0).to_numpy()
        }
        for d in funds
    ]
    for name, data in (
        ("future at the night settlement (frozen)", funds),
        ("future at the middle of the day", mid),
    ):
        for rule_name, rule in (
            ("dear ETF, main rule", DearRule()),
            (
                "cheap ETF",
                dear_etf.replace(EVERY, side=-1)
                if hasattr(dear_etf, "replace")
                else DearRule(200.0, 1e9, 20, -1),
            ),
            ("dear, back after 5 days", DearRule(hold=5)),
        ):
            b = trades(data, rule)
            for metal, gs in (("gold", ("IN_GOLD",)), ("silver", ("IN_SILVER",)), ("both", METALS)):
                r = {"priced": name, "rule": rule_name, "metal": metal}
                for p, lo, hi in (
                    ("2015-23", "2010", "2023-12-31"),
                    ("part 1", "2024", "2025-06-30"),
                    ("part 2", "2025-07-01", "2027"),
                    ("2024 on", "2024", "2027"),
                ):
                    y = b[b["group"].isin(gs) & b["date"].between(lo, hi)]
                    z = book_line(y, SEED)
                    r[p] = f"{z['net']:.0f} ({z['lo']:.0f} to {z['hi']:.0f}), {len(y)}" if len(y) else "-"
                rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
else:
    # waiting, for gold and for silver funds, against the metal in India and in rupees of the ETF itself
    b = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
    rows = []
    for g, u in (("IN_GOLD", "mcx_gold"), ("IN_SILVER", "mcx_silver")):
        real = buyers._panel
        buyers._panel = lambda st, mk, _, g=g, real=real: real(st, mk, [g])
        w = buyers.wide_panel(s)
        buyers._panel = real
        spot = b[b["underlying"].eq(u)].set_index("date")["S"]
        for limit in (100, 200, 300):
            for hold in (1, 5, 20):
                x = buyers.waiting(w, spot, limit, hold)
                r = {"metal": u[4:], "dear by": limit, "wait": hold}
                for p, lo, hi in (
                    ("2015-23", "2010", "2023-12-31"),
                    ("part 1", "2024", "2025-06-30"),
                    ("part 2", "2025-07-01", "2027"),
                    ("2024 on", "2024", "2027"),
                ):
                    y = x[x["date"].between(lo, hi)]
                    if len(y):
                        d = buyers.describe_saving(y, SEED)
                        r[p] = f"{d['saves (bps)']:.0f} ({d['range']}), {d['days']} d, {d['months']} m"
                y = x[x["date"].ge(T0)]
                r["metal's own swing"] = round(y["with_gold"].std()) if len(y) else np.nan
                rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
