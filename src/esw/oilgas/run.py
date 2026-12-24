"""Runs config/oilgas_rule.md: `python -m esw.oilgas.run learn` (to 2019), then `... run exam` (2020 to 16 November 2026, once)."""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.prereg import text_sha256
from esw.oilgas import archive as AR
from esw.oilgas import curve as C
from esw.oilgas import forecast as F
from esw.oilgas import pair as P
from esw.oilgas import split as S
from esw.runlog import RunContext

RULE_FILE = "config/oilgas_rule.md"
RULE_HASH = "eb5ceff0ed598ac955ea67c6a51482dc3b2cf07a632302e802681809e7bd0d3c"  # D-093
E1_END = pd.Timestamp("2024-03-31")
FIRST = pd.Timestamp("2009-04-01")
PAIR_CHECKS = {"main": {}, "costs halved": {"cost": 0.5}, "costs doubled": {"cost": 2.0}, "borrowing halved": {"fee": 0.5}, "borrowing doubled": {"fee": 2.0}, "at NAV": {"at": "nav"}}  # fmt: skip


def exam_forecasts(s: Settings) -> pd.DataFrame:
    """Main cases of all years with their source, and what the simple methods said on them."""
    out = []
    for f in C.ROOT:
        # the simple methods learn from every finished month of the fund, also before the exam
        every = F.cases(s, f, FIRST, C.LAST_DAY, distance=pd.Series(dtype=float))
        if C.ROOT[f] in C.EIA:
            d = F.cases(s, f, FIRST, C.LAST_DAY).dropna(subset=["said"])
            d["source"] = np.where(d["date"] <= C.LEARN_END, "learn", "E1")
            out.append(F.add_simple(d[d["date"] <= E1_END], every))
        a = F.cases(s, f, pd.Timestamp("2023-08-01"), C.LAST_DAY, distance=AR.distances(s, C.ROOT[f])).dropna(subset=["said"])  # fmt: skip
        a = a[a["date"].gt(E1_END if C.ROOT[f] in C.EIA else pd.Timestamp("2023-08-01"))]
        out.append(F.add_simple(a, every).assign(source="E2"))
    return pd.concat(out, ignore_index=True)


def distance_all(s: Settings, which: str) -> pd.Series:
    """Agency, then archive copy, then rebuilt from the fund (only to decide on or off, rule C4)."""
    near, _, root = P.PAIRS[which]
    eia, arch = P.distance_from_eia(s, root, C.LAST_DAY), AR.distances(s, root)
    q = F.quoted(s, root)
    nav = C.navs(s, C.LAST_DAY)[near].dropna()
    days = q.index.intersection(nav.index)
    k = C.carry(s, C.series(s, ["ust3m"])["ust3m"], days, near).sum(axis=1)
    far = C.rebuild_next(q.reindex(days), nav.reindex(days), k, near, C.expiries(root, s))
    own = (100 * np.log(far / q.reindex(days))).dropna()
    own = own[own.index > C.EIA_END]
    d = pd.concat([eia, arch[arch.index > C.EIA_END]])
    return pd.concat([d, own[~own.index.isin(d.index)]]).sort_index()


def pairs(s: Settings, end: pd.Timestamp) -> pd.DataFrame:
    out = []
    for which in P.PAIRS:
        dist = (
            P.distance_from_eia(s, P.PAIRS[which][2], end) if end <= C.LEARN_END else distance_all(s, which)
        )
        for name, rule in P.RULES.items():
            for check, kw in PAIR_CHECKS.items():
                t = P.months(s, which, rule, end, dist, **kw)
                out.append(t.assign(pair=which, rule=name, check=check))
    return pd.concat(out, ignore_index=True).dropna(subset=["net"])


def main(what: str) -> None:
    s = get_settings()
    if text_sha256(s.root / RULE_FILE) != RULE_HASH:
        raise RuntimeError("the rule file is not the one that was committed before the exam")
    d = s.path("derived") / "oilgas"
    d.mkdir(parents=True, exist_ok=True)
    with RunContext(phase="P26", purpose="evaluate", slug=f"oilgas_{what}") as run:
        if what == "learn":
            p = pairs(s, C.LEARN_END)
            p.to_parquet(d / "pairs_learn.parquet", index=False)
            p.to_csv(run.dir / "pairs.csv", index=False)
            run.log_metrics({"pair months": len(p), "rule": RULE_HASH})
            return
        x = exam_forecasts(s)
        x.to_parquet(d / "forecasts.parquet", index=False)
        x.to_csv(run.dir / "forecasts.csv", index=False)
        e = pd.concat([F.cases(s, f, FIRST, C.EIA_END, every_day=True, horizon=h).dropna(subset=["said"]).assign(horizon=h) for f in ("USO", "UNG") for h in (20, 60)])  # fmt: skip
        e.to_parquet(d / "forecasts_every_day.parquet", index=False)
        p = pairs(s, C.LAST_DAY)
        p.to_parquet(d / "pairs_all.parquet", index=False)
        p.to_csv(run.dir / "pairs.csv", index=False)
        t = S.table(s, C.LAST_DAY)
        t.to_parquet(d / "split_daily.parquet", index=False)
        run.log_metrics({"forecast cases": len(x), "every day": len(e), "pair months": len(p), "split days": len(t), "rule": RULE_HASH})  # fmt: skip


if __name__ == "__main__":
    main(sys.argv[1])
