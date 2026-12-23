"""Runs the tests of config/contra_rule.md: `python -m esw.contra.run choice` (2015 to 2023), then `... second` (2024 to 2026, once), then
`... units` (part B). Cases go to the run folder and to `data/derived/contra/`; `esw.contra.report` writes the page."""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.contra import trade as T
from esw.contra import units as U
from esw.contra.check import future_tables
from esw.evaluation.prereg import text_sha256
from esw.runlog import RunContext

RULE_FILE = "config/contra_rule.md"
RULE_HASH = "e95c3b57c943ac1a2a95e32b224f96d796d151ecd08ecde1dd9a63e4cffea5c2"  # D-089
PERIOD = {"choice": ("2015-05-01", "2023-12-31"), "second": ("2024-01-01", "2026-11-16")}
SIZES = ("Rs 1 lakh", "Rs 10 lakh")
STORE = "in_all"


def _limit() -> None:
    os.environ["OMP_NUM_THREADS"] = "2"


def store(period: str):
    """Choice: the normal store, which ends on 31 December 2023 for Indian funds. Second look: the opened copy (D-066)."""
    from esw.evaluation import held_out

    s = get_settings() if period == "choice" else held_out.settings_for(STORE, get_settings())
    fut = pd.read_parquet(s.path("curated") / "futures_daily.parquet")
    fut = fut[fut["date"].le(PERIOD[period][1])]
    return s, fut, future_tables(s, fut=fut)


def part(period: str, size: str) -> pd.DataFrame:
    s, fut, tables = store(period)
    funds = T.markets(size, s, tables, fut)
    days = pd.DatetimeIndex(np.unique(np.concatenate([f["date"] for f in funds])))
    out = []
    for name, rule in T.RULES.items():
        kinds = {"main": {}} if size != SIZES[0] else {"main": {}, "opening ratio": {"clock": "open"}, "night ratio": {"clock": "night"}, "future 0.3% dearer": {"dearer_future": 30.0}, "H-TRADE prices": {"clock": "true_night"}}  # fmt: skip
        for kind, kw in kinds.items():
            o = T.trades(funds, rule, **kw)
            o = o[o["date"].between(*PERIOD[period])]
            if kind == "main":
                o = T.add_other_fund(o, funds)
            out.append(T.with_events(o, days).assign(rule=name, kind=kind, size=size, period=period))
    if (
        size == SIZES[0]
    ):  # added after the review (D-091): half of the day's money instead of 35% in the closing half hour
        half = T.markets(size, s, tables, fut, share=0.5)
        for name in ("B", "C"):
            o = T.trades(half, T.RULES[name])
            o = T.with_events(o[o["date"].between(*PERIOD[period])], days)
            out.append(o.assign(rule=name, kind="closing half hour 50%", size=size, period=period))
    return pd.concat(out, ignore_index=True)


def main(what: str) -> None:
    s = get_settings()
    if text_sha256(s.root / RULE_FILE) != RULE_HASH:
        raise RuntimeError("the rule file is not the one that was committed before the tests")
    d = s.path("derived") / "contra"
    d.mkdir(parents=True, exist_ok=True)
    with RunContext(phase="P24", purpose="evaluate", slug=f"contra_{what}") as run:
        if what == "units":
            st, fut, tables = store("second")
            p = U.day_table(st, tables, fut)
            keep = [
                c
                for c in p
                if c not in ("group", "b_bps", "s_bps", "z", "band_lo_bps", "band_hi_bps", "ret_nav", "valid")
            ]
            p[keep].to_parquet(d / "units_days.parquet", index=False)
            U.signal_days(p, 50.0)[keep].to_csv(run.dir / "units_signal_days.csv", index=False)
            n = U.units_needed(p)
            n.to_csv(run.dir / "units_needed.csv", index=False)
            n.to_parquet(d / "units_needed.parquet", index=False)
            run.log_metrics(
                {"signal days": len(U.signal_days(p)), "dear Mirae days": len(n), "rule": RULE_HASH}
            )
            return
        with ProcessPoolExecutor(2, initializer=_limit) as pool:
            o = pd.concat(pool.map(part, [what] * 2, SIZES), ignore_index=True)
        o.to_parquet(d / f"cases_{what}.parquet", index=False)
        o.to_csv(run.dir / "cases.csv", index=False)
        run.log_metrics({"cases": len(o), "rule": RULE_HASH})


if __name__ == "__main__":
    main(sys.argv[1])
