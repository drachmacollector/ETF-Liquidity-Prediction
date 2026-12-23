"""P19: the money rules of B2 to B4 on the held-out years: H-CARRY, H-FUND, H-TRADE, H-SIMPLE, H-SELECT and what A7 lists beside
them. Only frozen code computes prices and trades; this module picks the period and writes tables.

Tables in the run folder: `money.csv` (one line per case, percent a year), `trades.csv` (one line per case, bps per trade),
`trade_rows.csv` (every trade of the two main books), `buyers.csv`, `gold_months.csv` (monthly steps), `carry_periods.csv`,
`tax.csv`.

A trade counts for the held-out years if its signal lies in them; the rule runs from the first day of the data, so a trade
that is still open at the start blocks its fund as it would in life.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

from esw.config import Settings
from esw.evaluation.added_rules import MIN_FOR_RANGE, SEEN, WITHOUT, periods, whole_months
from esw.evaluation.bootstrap import ci, mean_boot
from esw.evaluation.splits import market_days
from esw.trading import buyers, dear_etf
from esw.trading.carry import Case, compare, holding_cost_advantage
from esw.trading.carry_study import (
    BLOCK,
    FUNDS,
    START,
    TAX_CASES,
    after_tax,
    block_means,
    cost_interval,
    describe,
    describe_cost,
    monthly_steps,
    per_year,
)
from esw.trading.dear_etf import DearRule, fund_days, trades
from esw.trading.gold_switch import Costs, Rule, cost_rule, load_market, simulate, spread
from esw.trading.gold_switch_study import CASES as SWITCH_CASES
from esw.trading.gold_switch_study import ETF_ONE_WAY, PARTS, etf_market
from esw.trading.gold_switch_study import FUNDS as SWITCH_FUNDS

THREE_TESTS = 1 - 0.05 / 3  # A6: the range corrected for three main tests, 98.3%
METALS = ("IN_GOLD", "IN_SILVER")
EVERY = DearRule(max_cost_bps=1e9)  # H-SIMPLE: no limit on the cost of the trade (D-060)
HIGH = "Rs 10 lakh, high cost"
CARRY_CASES = {
    "main measure": ({}, 0.008),
    "contract costs doubled": ({"roll_cost_mult": 2}, 0.008),
    "15 bps half-spread per leg": ({"future_half_bps": 15}, 0.008),
    "15% margin that earns nothing": ({"margin": 0.15}, 0.008),
    "without the ETF's yearly cost": ({}, 0.0),
}
PRICE_CASES = {
    "GOLDBEES price": {"ticker": "GOLDBEES"},
    "average of GOLDBEES, HDFC, SBI and Kotak": {"ticker": FUNDS},
    "GOLDBEES NAV": {"ticker": "GOLDBEES", "etf_col": "nav"},
}


# ---------------------------------------------------------------- yearly rates
def with_wide(x: dict, steps: pd.Series, seed: int) -> dict:
    """Adds the 98.3% range to `describe`, from the same draws."""
    b = 1200 * block_means(np.asarray(steps, float), BLOCK, 2000, seed)
    lo, hi = ci(b, THREE_TESTS)
    if len(steps) < MIN_FOR_RANGE:
        lo = hi = np.nan
        x = x | {"lo": lo, "hi": hi}
    return x | {"lo_983": lo, "hi_983": hi}


def carry_first_roll(start: pd.Timestamp) -> pd.Timestamp:
    """All contract periods that start in the test years; on the development years as in P16: from November 2014."""
    return pd.Timestamp("2014-11-01") if start <= START else start


def carry(settings: Settings, start: pd.Timestamp) -> tuple[list[dict], dict[str, pd.DataFrame]]:
    seed, rows, keep = settings.params.SEED, [], {}
    first = carry_first_roll(start)

    def add(name, x):
        r = describe_cost(x, seed)
        half = float(cost_interval(x["advantage"].to_numpy(), seed)[0])
        dof, per_pa = len(x) // BLOCK, len(x) / (x["days"].sum() / 365.25)
        wide = 100 * per_pa * half * student.ppf(0.5 + THREE_TESTS / 2, dof) / student.ppf(0.975, dof)
        rows.append(
            {"test": "H-CARRY", "case": name, "n": r["periods"], "pct_a_year": r["pct_a_year"], "lo": r["lo"], "hi": r["hi"],
             "lo_983": per_year(x) - wide, "hi_983": per_year(x) + wide, "years_ahead": r["years_ahead"]}
        )  # fmt: skip

    for name, (case, etf_cost) in CARRY_CASES.items():
        x = holding_cost_advantage("gold", settings, etf_cost, case=Case(**case), start=first)
        add(name, x)
        if name == "main measure":
            keep["carry_periods"] = x.reset_index(names="from")
            seen = [pd.Period(m, "M") for m in SEEN]
            hit = np.array(
                [any(m.start_time <= b and a <= m.end_time for m in seen) for a, b in zip(x.index, x["until"], strict=True)]
            )  # fmt: skip
            if hit.any() and (~hit).sum() >= BLOCK:
                add(f"{name}, without contracts held in October 2025 or February 2026", x[~hit])
    steps, days = {}, market_days("IN", settings)
    for name, kw in PRICE_CASES.items():
        d = compare("gold", settings=settings, **kw)
        for col, version in (("excess", ""), ("rule_excess", ", cheaper route at each contract change")):
            every = monthly_steps(d[col], max(start, START))
            q = whole_months(every, days, d.index[-1])
            steps[f"future against {name}{version}"] = q
            rows.append(_line("H-CARRY prices", f"{name}{version}", q, seed))
            if name == "GOLDBEES price" and not version:
                rows += [
                    _line("H-CARRY prices", f"{name}, {k}", q[on], seed) for k, on in periods(q.index).items()
                ]
                if len(every) > len(q):
                    rows.append(
                        _line("H-CARRY prices", f"{name}, with the incomplete last month", every, seed)
                    )
        if name == "GOLDBEES price":
            y = d.loc[max(start, START) : q.index[-1].end_time]
            by = y.index.year
            route, etf = ((1 + y[k]).groupby(by).prod() - 1 for k in ("ret", "etf"))
            keep["tax"] = tax_table(route, etf, len(q))
    d = compare("silver", "SILVERBEES", settings)
    q = whole_months(monthly_steps(d["excess"], max(start, pd.Timestamp("2022-03-01"))), days, d.index[-1])
    rows.append(_line("H-CARRY prices", "silver, SILVERBEES price", q, seed))
    keep["gold_months"] = pd.DataFrame(steps)
    return rows, keep


def tax_table(future: pd.Series, etf: pd.Series, months: int) -> pd.DataFrame:
    """Percent a year after tax. `after_tax` divides by the number of calendar years; here by the true length."""
    y, rows = pd.DataFrame({"future_route": future, "etf": etf}), []
    for name, a, b in TAX_CASES:
        r = after_tax(y, a, b)
        f, e = (100 * ((1 + r[k] / 100) ** (len(y) * 12 / months) - 1) for k in ("future_pct", "etf_pct"))
        rows.append({"investor": name, "future_pct": f, "etf_pct": e, "difference": f - e})
    return pd.DataFrame(rows)


def _line(test: str, case: str, steps: pd.Series, seed: int, **more) -> dict:
    r = with_wide(describe(steps, seed), steps, seed)
    return {
        "test": test, "case": case, "n": r["months"],
        **{k: r[k] for k in ("pct_a_year", "lo", "hi", "lo_983", "hi_983", "years_ahead")}, **more,
    }  # fmt: skip


def fund(settings: Settings, start: pd.Timestamp) -> tuple[list[dict], pd.DataFrame]:
    """H-FUND: the daily rule of B2 against holding metal."""
    seed, rows, m = settings.params.SEED, [], load_market("gold", settings)
    first, steps, days = max(start, START), {}, market_days("IN", settings)

    def add(case, x):
        every = monthly_steps(x["excess"], first)
        q = whole_months(every, days, x.index[-1])
        y = x.loc[first : q.index[-1].end_time]
        years = len(q) / 12
        steps[f"rule: {case}"] = q
        if case == "main case" and len(every) > len(q):
            rows.append(_line("H-FUND", "main case, with the incomplete last month", every, seed))
        rows.append(
            _line("H-FUND", case, q, seed, time_in_futures=y["position"].mean(), changes_a_year=y["position"].diff().abs().sum() / years)
        )  # fmt: skip

    cases = SWITCH_CASES | {
        "2 bps a futures leg": Costs(half_bps=2),
        "15 bps a futures leg": Costs(half_bps=15),
    }
    for name, c in cases.items():
        add(name, spread(m, cost_rule(m, c), c, PARTS))
        if name == "main case":
            q = steps["rule: main case"]
            rows += [_line("H-FUND", f"main case, {k}", q[on], seed) for k, on in periods(q.index).items()]
    always, main = Rule(always=True), Costs()
    add("always futures", simulate(m, always, main))
    idle = replace(m, margin=np.full(len(m.dates), 0.15))
    add("15% margin that earns nothing", spread(idle, cost_rule(m, main), main, PARTS))
    c = Costs(metal_bps=ETF_ONE_WAY)
    for t in SWITCH_FUNDS:
        add(f"holder of {t}", spread(etf_market(m, t, settings), cost_rule(m, c), c, PARTS))
    s = load_market("silver", settings)
    add("silver", spread(s, cost_rule(s, main), main, PARTS))
    return rows, pd.DataFrame(steps)


# ---------------------------------------------------------------- trades
def book_line(b: pd.DataFrame, seed: int, n_rep: int = 2000, col: str = "net") -> dict:
    if b.empty:
        return {"trades": 0}
    months = pd.DatetimeIndex(b["date"]).to_period("M").astype(str)
    boot = mean_boot(b[col].to_numpy(float), months, n_rep, seed)[:, 0]
    (lo, hi), (lo3, hi3) = ci(boot), ci(boot, THREE_TESTS)
    total = b.sort_values("exit")[col].cumsum()
    span = pd.PeriodIndex(months, freq="M")
    years = ((span.max() - span.min()).n + 1) / 12
    return {
        "trades": len(b), "months": pd.Index(months).nunique(), "before_costs": (b["price_gain"] + b["interest"]).mean(),
        "cost": b["cost"].mean(), "net": b[col].mean(), "lo": lo, "hi": hi, "lo_983": lo3, "hi_983": hi3,
        "won": (b[col] > 0).mean(), "median": b[col].median(), "trades_a_year": len(b) / years, "total": b[col].sum(),
        "worst_fall": float((total - total.cummax().clip(lower=0)).min()),
    }  # fmt: skip


def difference(a: pd.DataFrame, b: pd.DataFrame, seed: int, n_rep: int = 2000) -> dict:
    """Mean of `a` minus mean of `b`; the same draws of calendar months for both books (H-SELECT)."""
    from esw.evaluation.bootstrap import month_counts

    both = pd.concat([a.assign(book=0), b.assign(book=1)])
    counts, codes = month_counts(pd.DatetimeIndex(both["date"]).to_period("M").astype(str), n_rep, seed)
    k, means = counts.shape[1], []
    for j in (0, 1):
        on = both["book"].eq(j).to_numpy()
        total = np.bincount(codes[on], both["net"].to_numpy(float)[on], k)
        n = np.bincount(codes[on], minlength=k)
        with np.errstate(invalid="ignore", divide="ignore"):
            means.append((counts @ total) / (counts @ n))
    d = means[0] - means[1]
    (lo, hi), (lo3, hi3) = ci(d), ci(d, THREE_TESTS)
    return {"net": a["net"].mean() - b["net"].mean(), "lo": lo, "hi": hi, "lo_983": lo3, "hi_983": hi3}


def dear(size: str, settings: Settings, start: pd.Timestamp) -> tuple[list[dict], pd.DataFrame]:
    """H-TRADE, H-SIMPLE and H-SELECT for one order size."""
    seed, days, rows = settings.params.SEED, fund_days(size, METALS, settings), []

    def book(rule):
        b = trades(days, rule)
        return b[b["date"].ge(start)].reset_index(drop=True)

    def add(test, case, b, **kw):
        rows.append({"test": test, "case": case, "order": size} | book_line(b, seed, **kw))

    main = book(DearRule())
    sides = {k: book(replace(EVERY, side=k)) for k in (1, -1)}
    every = pd.concat([sides[1], sides[-1]], ignore_index=True)
    add("H-TRADE", "main rule", main)
    for metal, g in (("gold", "IN_GOLD"), ("silver", "IN_SILVER")):
        add("H-TRADE", f"main rule, {metal}", main[main["group"].eq(g)])
    for y in sorted(main["date"].dt.year.unique()):
        add("H-TRADE", f"main rule, {y}", main[main["date"].dt.year.eq(y)])
    for k, on in periods(main["date"]).items():
        add("H-TRADE", f"main rule, {k}", main[on])
        add("H-TRADE", f"main rule, gold, {k}", main[on & main["group"].eq("IN_GOLD")])
    for k, on in periods(every["date"]).items():
        add("H-SIMPLE", f"every gap of 2%, {k}", every[on])
    add("H-TRADE", "costs doubled", main.assign(net=main["net"] - main["cost"]))
    add("H-TRADE", "funds costing 10 bps or less", book(DearRule(max_cost_bps=10)))
    once = main.assign(net=main["net"] + main["cost"] / 2)
    add("H-TRADE", "changes once and does not go back (half the cost)", once)
    if size == "Rs 10 lakh":
        add("H-TRADE", "high cost case", at_high_cost(main, days, settings))
    for h in (5, 10):
        add("H-TRADE", f"back after {h} days", book(DearRule(hold=h)))
    add("H-SIMPLE", "every gap of 2%, both sides", every)
    add("H-SIMPLE", "dear side", sides[1])
    add("H-SIMPLE", "cheap side", sides[-1])
    seen = [pd.Period(m, "M") for m in SEEN]
    less = [b[~b["date"].dt.to_period("M").isin(seen)] for b in (main, every)]
    pairs = {"main rule minus every gap": (main, every)}
    if len(less[1]) < len(every):
        pairs[f"main rule minus every gap, {WITHOUT}"] = less
    for case, (one, two) in pairs.items():
        if len(one) and len(two):
            row = {"test": "H-SELECT", "case": case, "order": size, "trades": len(one)}
            rows.append(row | difference(one, two, seed))
    kept = pd.concat([main.assign(book="main rule"), every.assign(book="every gap")])
    return rows, kept.assign(order=size)


def at_high_cost(book: pd.DataFrame, days: list[dict], settings: Settings) -> pd.DataFrame:
    """The same trades, with the ETF's trading cost at the 90th percentile of its error range (`stress_10L`)."""
    dear_etf.CONTRACTS[HIGH] = ("stress_10L", *dear_etf.CONTRACTS["Rs 10 lakh"][1:])
    high = {f["fund"]: pd.Series(f["one_way"], f["date"]) for f in fund_days(HIGH, METALS, settings)}
    usual = {f["fund"]: pd.Series(f["one_way"], f["date"]) for f in days}
    more = [2 * (high[f][d] - usual[f][d]) for f, d in zip(book["fund"], book["date"], strict=True)]
    return book.assign(cost=book["cost"] + more, net=book["net"] - more)


def buyer_tables(settings: Settings, start: pd.Timestamp) -> pd.DataFrame:
    """B4: cheapest fund of the day, and waiting when a fund is dear. Reported, not tested."""
    w, seed, rows = buyers.wide_panel(settings), settings.params.SEED, []

    def add(row, y):
        rows.append(row | buyers.describe_saving(y, seed))
        part = periods(y["date"])
        if WITHOUT in part:
            less = buyers.describe_saving(y[part[WITHOUT]], seed)
            rows.append(row | {"case": f"{row['case']}, {WITHOUT}"} | less)

    for hold in (20, 60, 250):
        x = buyers.cheapest(w, hold, start=start)
        for least in (0, 100):
            y = x[x["fund"].ne(buyers.REFERENCE) & x["quoted"].ge(least)]
            if len(y):
                case = f"cheapest fund instead of GOLDBEES, at least {least} bps cheaper, held {hold} days"
                add({"case": case, "days_offered": len(y) / len(x)}, y)
    b = pd.read_parquet(settings.path("derived") / "basis" / "basis_daily.parquet")
    spot = b[b["underlying"].eq("mcx_gold")].set_index("date")["S"]
    for limit in (100, 200, 300):
        for hold in (5, 20):
            x = buyers.waiting(w, spot, limit, hold)
            x = x[x["date"].ge(start)]
            if len(x):
                add({"case": f"wait {hold} days when {limit} bps dear"}, x)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- run
def run(settings: Settings, run_dir: Path, start: pd.Timestamp) -> dict[str, pd.DataFrame]:
    from esw.evaluation.lockbox import start_worker

    with ProcessPoolExecutor(3, initializer=start_worker, initargs=(settings,)) as pool:
        sizes = [pool.submit(dear, s, settings, start) for s in ("Rs 1 lakh", "Rs 10 lakh")]
        c, f = pool.submit(carry, settings, start), pool.submit(fund, settings, start)
        b = pool.submit(buyer_tables, settings, start)
        sizes, (carry_rows, out), (fund_rows, months), b = (
            [s.result() for s in sizes],
            c.result(),
            f.result(),
            b.result(),
        )
    out["gold_months"] = out["gold_months"].join(months, how="outer").rename_axis("month").reset_index()
    out["money"] = pd.DataFrame(carry_rows + fund_rows)
    out["trades"] = pd.DataFrame([r for s in sizes for r in s[0]])
    out["trade_rows"] = pd.concat([s[1] for s in sizes], ignore_index=True)
    out["buyers"] = b
    for k, x in out.items():
        x.to_csv(run_dir / f"{k}.csv", index=False, float_format="%.6g")
    return out
