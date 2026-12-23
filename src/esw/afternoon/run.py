"""Runs the tests of config/afternoon_rule.md: `python -m esw.afternoon.run`. Tables go to the run folder and to
`data/derived/afternoon/`; the text is written by `esw.afternoon.report`."""

from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import pandas as pd

from esw.afternoon import study as S
from esw.afternoon.rule import FROZEN
from esw.config import get_settings
from esw.runlog import RunContext, sha256_file

RULE_FILE = "config/afternoon_rule.md"
RULE_HASH = "8248287e03ce60e953a814943db7fc0369c66f48a5ab7e29f717b2744af716b4"  # D-086
OLD, NEW = ("2010-01-01", "2023-12-31"), ("2024-01-01", "2026-11-16")
LAST_HALF_HOUR = {
    "E1 less 20% at the close": 0.2,
    "E1 less 35% at the close": 0.35,
}  # added after the result (D-087)
PARTS = [(k, m) for k in (*LAST_HALF_HOUR, "E1", "E1 opening price", "E1 Rs 1 crore", "E1 first look", "hours", "hours first look", "hours first look, nothing left out") for m in ("gold", "silver")]  # fmt: skip


def _limit() -> None:
    os.environ["OMP_NUM_THREADS"] = "2"


def part(what: str, metal: str) -> pd.DataFrame:
    from esw.evaluation import held_out
    from esw.trading.spread import load_model
    from esw.value.study import STORE

    s = held_out.settings_for(STORE, get_settings())
    old = what.startswith("E1")
    p = S.panel(s, "2009-06-01" if old else "2023-06-01")
    p = p[p["metal"].eq(metal)]
    if old:  # nothing after 2023 may enter, only the 21 trading days in which the last cases end
        p = p[p["date"] <= "2024-02-15"]
    floor = 1e6 if old and "crore" not in what else 1e7
    m = S.Market(p, metal, load_model(s), replace(FROZEN, floor=floor))
    if old:
        price, buy = (m.open if "opening" in what else m.avg), m.close
        if (
            what in LAST_HALF_HOUR
        ):  # the average price without the closing half hour, if that was this share of the money
            share = LAST_HALF_HOUR[what]
            price = (m.avg - share * m.close) / (1 - share)
    else:
        price, buy = S.hour_prices(pd.read_parquet(S_hours(s)), metal)
    span = OLD if old else NEW
    if "first look" in what:
        o = S.first_look(m, price, buy, *span, drift_guard="nothing" not in what)
    else:
        o = S.outcomes(m, S.signals(m, price, *span), buy)
    if o.empty:
        return pd.DataFrame()
    t = [min(m.trades.at[d, f], m.trades.at[d, a]) for d, f, a in zip(o["date"], o["fund"], o["other"], strict=True)]  # fmt: skip
    o = S.add_events(o.assign(trades=t), m.close.index)
    return odd_days(o, p, s).assign(test=what)


def odd_days(o: pd.DataFrame, p: pd.DataFrame, s) -> pd.DataFrame:
    """Marks found necessary by the review (D-087): `special` = evening session or other special day without a normal afternoon;
    `split` = unit split of one of the funds in the week before; `at_limit` = one of them touched its price limit that day (within 0.3%)."""
    c = pd.read_parquet(s.path("curated") / "calendar.parquet")
    special = c.loc[c["market"].eq("XNSE") & c["session_type"].eq("special"), "date"]
    a = pd.read_parquet(s.path("curated") / "corporate_action.parquet")
    a = a[a["type"].eq("unit_split")].merge(p[["instrument_id", "fund"]].drop_duplicates(), on="instrument_id")  # fmt: skip
    q = p.sort_values("date")
    n2 = q.groupby("instrument_id")["nav"].shift(2)  # the exchange allowed 20% around this NAV
    lim = (q["high"] >= 0.997 * 1.2 * n2) | (q["low"] <= 1.003 * 0.8 * n2)
    lim = set(zip(q["date"][lim], q["fund"][lim], strict=True))
    splits = [any(r.date - pd.Timedelta(days=7) <= e <= r.date for e in a.loc[a["fund"].isin([r.fund, r.other]), "ex_date"]) for r in o.itertuples()]  # fmt: skip
    return o.assign(special=o["date"].isin(special), split=splits, at_limit=[(r.date, r.fund) in lim or (r.date, r.other) in lim for r in o.itertuples()])  # fmt: skip


def S_hours(s) -> str:
    from esw.ingest.yf_hours import store_dir

    return str(store_dir(get_settings()) / "in_hours.parquet")


def main() -> pd.DataFrame:
    s = get_settings()
    if sha256_file(s.root / RULE_FILE) != RULE_HASH:
        raise RuntimeError("the rule file is not the one that was committed before the tests")
    with RunContext(phase="P23", purpose="evaluate", slug="afternoon") as run:
        with ProcessPoolExecutor(4, initializer=_limit) as pool:
            o = pd.concat(pool.map(part, *zip(*PARTS, strict=True)), ignore_index=True)
        for c in o.columns:
            if c.startswith(("now", "next", "big_", "holder", "gross", "open_", "avg_")):
                o[c] = pd.to_numeric(o[c], errors="coerce")
        d = s.path("derived") / "afternoon"
        d.mkdir(parents=True, exist_ok=True)
        o.to_parquet(d / "cases.parquet", index=False)
        o.to_csv(run.dir / "cases.csv", index=False)
        run.log_metrics({"cases": len(o), "rule": RULE_HASH})
    return o


if __name__ == "__main__":
    main()
