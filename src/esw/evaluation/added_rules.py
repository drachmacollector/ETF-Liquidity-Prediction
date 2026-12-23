"""The two rules added before India part 2 was opened (`config/pre_registration_added_rules.md`, D-065, D-066).

H-FUND-2: the gold rule of B2, but back to metal only when the future is dearer than metal by the cost of one change in
and one out. H-TRADE-2: the dear-ETF trade of B3 in gold only. Both are judged on signals and months from `since` on;
everything else is the frozen code.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.evaluation.bootstrap import ci, mean_boot
from esw.evaluation.splits import market_days
from esw.trading.carry_study import BLOCK, block_means, monthly_steps
from esw.trading.dear_etf import DearRule, fund_days, trades
from esw.trading.gold_switch import Costs, Market, Rule, cost_rule, load_market, simulate, spread

PART_2 = pd.Timestamp("2025-07-01")
TWO_TESTS = 1 - 0.05 / 2
DEALER = Costs(metal_bps=28.0)  # F39
PARTS, EPISODE_DAYS = 5, 5
MIN_TRADES, MIN_MONTHS = 20, 6
MIN_FOR_RANGE = 6  # months; below that the range of a yearly rate means nothing
SEEN = ("2025-10", "2026-02")  # A8: known before the freeze
WITHOUT = "without October 2025 and February 2026"


def calm_rule(m: Market, costs: Costs) -> Rule:
    r = cost_rule(m, costs)
    return Rule(r.n_days, r.enter, -r.enter)


def periods(d: pd.Series | pd.PeriodIndex) -> dict[str, np.ndarray]:
    """A7 and N4: the parts of the Indian held-out years shown beside every main figure. `d`: signal days, or months.
    A part is listed only if it leaves something out and leaves something over."""
    month = pd.PeriodIndex(d, freq="M") if not isinstance(d, pd.PeriodIndex) else d
    at = lambda m: pd.Period(m, "M")  # noqa: E731
    out = {
        "part 1 (to June 2025)": month < at("2025-07"), "part 2 (from July 2025)": month >= at("2025-07"),
        WITHOUT: ~month.isin([at(m) for m in SEEN]),
        "before the NAV change of 1 April 2026": month < at("2026-04"), "after the NAV change of 1 April 2026": month >= at("2026-04"),
        "after the price-band change of 7 September 2026": month >= at("2026-09"),
    }  # fmt: skip
    if not isinstance(d, pd.PeriodIndex):
        out["after the price-band change of 7 September 2026"] = np.asarray(
            pd.DatetimeIndex(d) >= pd.Timestamp("2026-09-07")
        )
    return {k: np.asarray(v) for k, v in out.items() if np.any(v) and not np.all(v)}


def whole_months(steps: pd.Series, days: pd.DatetimeIndex, last: pd.Timestamp) -> pd.Series:
    """Drops the last month if trading days of it lie after the last day of the data."""
    later = days[(days > last) & (days.to_period("M") == last.to_period("M"))]
    return steps[steps.index < last.to_period("M")] if len(later) else steps


def yearly(steps: pd.Series, seed: int) -> dict:
    """Percent a year with its ranges, from the same draws as `carry_study.interval`."""
    b = 1200 * block_means(steps.to_numpy(float), BLOCK, 2000, seed)
    (lo, hi), (lo2, hi2) = ci(b), ci(b, TWO_TESTS)
    if len(steps) < MIN_FOR_RANGE:
        lo = hi = lo2 = hi2 = np.nan
    return {"n": len(steps), "value": 1200 * steps.mean(), "lo": lo, "hi": hi, "lo_975": lo2, "hi_975": hi2}


def gold(settings: Settings, since: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    m, seed, rows, table = load_market("gold", settings), settings.params.SEED, [], {}
    days = market_days("IN", settings)
    for name, c in (("metal 0.10%", Costs()), ("metal 0.28%", DEALER)):
        runs = {
            "calm rule": spread(m, calm_rule(m, c), c, PARTS), "frozen rule": spread(m, cost_rule(m, c), c, PARTS),
            "always the future": simulate(m, Rule(always=True), c),
        }  # fmt: skip
        every = {k: monthly_steps(x["excess"], since) for k, x in runs.items()}
        steps = {k: whole_months(q, days, m.dates[-1]) for k, q in every.items()}
        for k, q in steps.items():
            y = runs[k].loc[since : q.index[-1].end_time]
            change = y["position"].diff().abs().sum()
            rows.append({"rule": k, "cost": name} | yearly(q, seed) | {"time_in_futures": y["position"].mean(), "changes": change})  # fmt: skip
            table[f"{k}, {name}"] = q
            part = periods(q.index)
            if WITHOUT in part:
                rows.append({"rule": f"{k}, {WITHOUT}", "cost": name} | yearly(q[part[WITHOUT]], seed))
            if len(every[k]) > len(q):
                rows.append(
                    {"rule": f"{k}, with the incomplete last month", "cost": name} | yearly(every[k], seed)
                )
        rows.append({"rule": "calm rule minus always the future", "cost": name} | yearly(steps["calm rule"] - steps["always the future"], seed))  # fmt: skip
    return pd.DataFrame(rows), pd.DataFrame(table).rename_axis("month").reset_index()


def episodes(signal: pd.Series, days: pd.DatetimeIndex) -> np.ndarray:
    """Number of the episode of each trade: a new one starts when the signal comes more than 5 trading days after the last."""
    order = np.argsort(signal.to_numpy(), kind="stable")
    pos = days.searchsorted(signal.to_numpy()[order])
    out = np.empty(len(signal), int)
    out[order] = np.cumsum(np.r_[True, np.diff(pos) > EPISODE_DAYS])
    return out


def judge_trades(b: pd.DataFrame, days: pd.DatetimeIndex, seed: int) -> dict:
    if b.empty:
        return {"n": 0, "holds": False}
    month = b["date"].dt.to_period("M").astype(str)
    d = mean_boot(b["net"].to_numpy(float), month, 2000, seed)[:, 0]
    (lo, hi), (lo2, hi2) = ci(d), ci(d, TWO_TESTS)
    ep = pd.Series(episodes(b["date"], days), index=b.index)
    rest = b[ep.ne(b["net"].groupby(ep).sum().idxmax())]["net"]
    r = {"n": len(b), "months": month.nunique(), "episodes": int(ep.max()), "value": b["net"].mean(), "lo": lo, "hi": hi,
         "lo_975": lo2, "hi_975": hi2, "without_best_episode": rest.mean() if len(rest) else np.nan}  # fmt: skip
    enough = r["n"] >= MIN_TRADES and r["months"] >= MIN_MONTHS
    return r | {"holds": bool(lo > 0 and enough and r["without_best_episode"] > 0)}


def gold_only(settings: Settings, since: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    days, rows, books = market_days("IN", settings), [], []
    for size in ("Rs 1 lakh", "Rs 10 lakh"):
        b = trades(fund_days(size, ("IN_GOLD",), settings), DearRule())
        b = b[b["date"].ge(since)].reset_index(drop=True)
        rows.append(
            {"rule": "dear ETF, gold only", "cost": size} | judge_trades(b, days, settings.params.SEED)
        )
        part = periods(b["date"]) if len(b) else {}
        if WITHOUT in part:
            rest = judge_trades(b[part[WITHOUT]].reset_index(drop=True), days, settings.params.SEED)
            rows.append({"rule": f"dear ETF, gold only, {WITHOUT}", "cost": size} | rest)
        books.append(b.assign(order=size, episode=episodes(b["date"], days) if len(b) else 0))
    return pd.DataFrame(rows), pd.concat(books, ignore_index=True)


def run(settings: Settings, run_dir, since: pd.Timestamp = PART_2) -> pd.DataFrame:
    """Writes `added_rules.csv`, `added_gold_months.csv`, `added_trade_rows.csv`; returns the first."""
    g, months = gold(settings, since)
    t, book = gold_only(settings, since)
    g["test"], t["test"] = "H-FUND-2", "H-TRADE-2"
    g["holds"] = g["lo"].gt(0) & g["rule"].eq("calm rule") & g["cost"].eq("metal 0.10%")
    out = pd.concat([g, t], ignore_index=True)
    out["judged"] = (out["rule"].eq("calm rule") & out["cost"].eq("metal 0.10%")) | (
        out["rule"].eq("dear ETF, gold only") & out["cost"].eq("Rs 1 lakh")
    )
    out["since"] = since.date()
    for name, x in (("added_rules", out), ("added_gold_months", months), ("added_trade_rows", book)):
        x.to_csv(run_dir / f"{name}.csv", index=False, float_format="%.6g")
    return out
