"""Runs `config/screen_rule.md`: `python -m esw.screen.run`. First the choice on 2016 to 2023, then 2024 to 2026 once."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings, use_settings
from esw.evaluation.prereg import text_sha256
from esw.evaluation.splits import market_days
from esw.runlog import RunContext
from esw.screen import after, alarm_versions, cases, correct, judge, relearn

RULE_FILE = "config/screen_rule.md"
RULE_HASH = "2411abd6ef8362f28309fc87e816c043011fe096bc8975767d347fbd201755c6"  # D-095
CHOICE = ("2016-01-01", "2023-12-31")
SECOND = "2024-01-01"
METHODS = ("p", "correction", "card again", "metals apart", "size and age")


def choose(x: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    """The version with the smallest log error on evenings at WATCH or HIGH in 2016 to 2023; all versions on the same cases."""
    d = x[x["date"].between(*CHOICE) & x["level"].ne("NORMAL")].copy()
    rows = []
    for n, rule in {"frozen card": None, **correct.CANDIDATES}.items():
        d["q"] = d["p"] if rule is None else correct.known_on_the_day(d, x, rule)
        sq, lg = judge.losses(d, "q")
        rows.append({"version": n, "cases": len(d), "said": 100 * d["q"].mean(), "true": 100 * d["y"].mean(), "squared error x 1000": 1000 * sq.mean(), "log error x 1000": 1000 * lg.mean()})  # fmt: skip
    t = pd.DataFrame(rows)
    own = t[t["version"].ne("frozen card")]
    return own.loc[own["log error x 1000"].idxmin(), "version"], t


def marks(x: pd.DataFrame, every: pd.DataFrame, b: pd.DataFrame, chance: str, days, high: float, seed: int, y: str = "y") -> dict:  # fmt: skip
    """The three marks for one version of the chance (column `chance` of both tables) against the frozen card."""
    out = {}
    h = x[x["level"].eq("HIGH")]
    out["said_true"] = judge.said_true(h, chance, ["metal", "tense"], days, seed, y)
    calm = x[~x["storm"]]
    out["today"], out["new"] = (judge.false_alarms(calm, calm[c] >= high, days, y) for c in ("p", chance))
    s = b[cases.in_storm(b["onset"])]
    e = every.assign(old_on=every["p"] >= high, new_on=every[chance] >= high)
    w = s.assign(today=judge.warned(s, e, "old_on", days), new=judge.warned(s, e, "new_on", days))
    out["storm_breakdowns"] = w
    lost = (w["today"] > 0) & (w["new"] == 0)
    m1 = bool(out["said_true"]["off_by"].abs().le(5).all())
    m2 = 2 * out["new"]["false"] <= out["today"]["false"] and 2 * out["new"]["false_spells"] <= out["today"]["false_spells"]  # fmt: skip
    out["met"] = {"honest": m1, "half the false alarms": bool(m2), "no warning lost": bool((w["new"] > 0).sum() >= (w["today"] > 0).sum()), "lost": w.loc[lost, "fund"].tolist()}  # fmt: skip
    return out


def beats(x: pd.DataFrame, a: str, b: str, seed: int) -> dict:
    """Part C of the rule: is `a` better than `b` in gold, in silver, in both storms, and firmly so in all?"""
    parts = {"gold": x["metal"].eq("gold"), "silver": x["metal"].eq("silver"), **{n: x["date"].between(*p) for n, p in cases.STORMS.items()}, "all": x["y"].notna()}  # fmt: skip
    r = {n: judge.difference(x[i], a, b, seed) for n, i in parts.items()}
    return {"better": all(v[0] < 0 for v in r.values()) and r["all"][2] < 0, **{n: v for n, v in r.items()}}


def tables(settings: Settings) -> dict:
    s = cases.store(settings)
    use_settings(s)
    days, seed = market_days("IN", s), s.params.SEED
    high = cases.limits(settings)[1]
    x, every, b = cases.load(settings, days), cases.every_evening(settings, days), cases.breakdowns(s)
    name, choice = choose(x)
    rule, whole = correct.CANDIDATES[name], x
    out: dict = {"chosen": name, "choice": choice}
    late = every["date"].ge("2016-01-01")
    every = every[late].copy()
    every["corrected"] = correct.known_on_the_day(every, x, rule)
    x = x[x["date"].ge("2016-01-01")].merge(every[[*cases.KEY, "corrected"]], on=cases.KEY)
    new = x[x["date"].ge(SECOND)].copy()
    out["day"] = marks(new, every, b, "corrected", days, high, seed)
    out["before"] = _elsewhere(x[x["date"].lt(SECOND)], every, b, "corrected", days, high)
    lo = relearn.left_out(s, whole, days, rule)
    out["left"] = {}
    for m in METHODS[1:]:
        ev = every.merge(lo[[*cases.KEY, m]], on=cases.KEY)  # both chances on the same evenings
        out["left"][m] = marks(lo, ev, b, m, days, high, seed)
        if m != "correction":
            out["left"][m]["against correction"] = beats(lo, m, "correction", seed)
        out["left"][m]["against today"] = beats(lo, m, "p", seed)
    out["alarm"] = alarm_versions.count(pd.read_parquet(settings.path("derived") / "value" / "stages.parquet"))  # fmt: skip
    out |= {
        "cases": new,
        "left_cases": lo,
        "cases_all": whole,
        "every": every,
        "breakdowns": b,
        "all_cases": x,
    }
    out["checks"] = checks(x, whole, every, b, rule, days, high, seed)
    out["table_now"] = correct.table(correct.window(whole, x["date"].max(), rule), rule)
    return out


def _elsewhere(x, every, b, col, days, high) -> dict:
    """What the correction costs in the years before 2024: false alarms and breakdowns warned."""
    e = every.assign(old_on=every["p"] >= high, new_on=every[col] >= high)
    y = b[b["onset"].between("2016-01-01", "2023-12-31")]
    w = y.assign(today=judge.warned(y, e, "old_on", days), new=judge.warned(y, e, "new_on", days))
    return {"today": judge.false_alarms(x, x["p"] >= high, days), "new": judge.false_alarms(x, x[col] >= high, days), "breakdowns": len(w), "warned today": int((w["today"] > 0).sum()), "warned new": int((w["new"] > 0).sum())}  # fmt: skip


def checks(x: pd.DataFrame, whole: pd.DataFrame, every: pd.DataFrame, b: pd.DataFrame, rule: correct.Rule, days, high: float, seed: int) -> pd.DataFrame:  # fmt: skip
    """The same three marks with one thing changed at a time. Any of them may make the result worse. `whole`: all cases from 2014 on, from
    which every version learns (the first run learned the side checks from 2016 on only, I-051)."""
    from dataclasses import replace

    new, rows = x[x["date"].ge(SECOND)], []

    def row(name, q_cases, q_every, h=high, y="y", bb=b):
        c, e = new.assign(q=q_cases), every.assign(q=q_every)
        m = marks(c, e, bb, "q", days, h, seed, y)
        t = m["said_true"].set_index(["metal", "tense"])["off_by"]
        rows.append({"check": name, **{f"{a} {'tense' if k else 'calm'}": t.get((a, k), np.nan) for a in ("gold", "silver") for k in (False, True)}, "false today": m["today"]["false"], "false new": m["new"]["false"],
                     "false warnings today": m["today"]["false_spells"], "false warnings new": m["new"]["false_spells"], "warned today": int((m["storm_breakdowns"]["today"] > 0).sum()), "warned new": int((m["storm_breakdowns"]["new"] > 0).sum())})  # fmt: skip

    def of(r, y="y"):
        e = correct.known_on_the_day(every, whole, r, y)
        k = every[cases.KEY].assign(q=e)
        return new[cases.KEY].merge(k, on=cases.KEY)["q"].to_numpy(), e

    row("main", new["corrected"].to_numpy(), every["corrected"].to_numpy())
    row("pull of 2 months", *of(replace(rule, pull=2.0)))
    row("pull of 10 months", *of(replace(rule, pull=10.0)))
    for n, c in correct.CANDIDATES.items():
        if c != rule:
            row(n, *of(c))
    row("three market states", *of(replace(rule, states="three")))
    row("HIGH from 10%", new["corrected"].to_numpy(), every["corrected"].to_numpy(), h=0.10)
    row("HIGH from 20%", new["corrected"].to_numpy(), every["corrected"].to_numpy(), h=0.20)
    row("without breakdowns that rest on an old NAV", *of(rule, "y_real"), y="y_real", bb=b[b["real"]])
    return pd.DataFrame(rows)


def main() -> None:
    settings = get_settings()
    if text_sha256(settings.root / RULE_FILE) != RULE_HASH:
        raise RuntimeError("the rule file is not the one that was committed before the test")
    d = settings.path("derived") / "screen"
    d.mkdir(parents=True, exist_ok=True)
    with RunContext(phase="P25", purpose="evaluate", slug="screen") as run:
        t = tables(settings)
        for n in (
            "cases_all",
            "cases",
            "left_cases",
            "every",
            "breakdowns",
            "table_now",
            "checks",
            "alarm",
            "choice",
        ):
            t[n].to_parquet(d / f"{n}.parquet", index=False)
        for n in ("breakdowns", "table_now", "checks", "alarm", "choice"):
            t[n].to_csv(run.dir / f"{n}.csv", index=False)
        flat = {"day": t["day"], **{f"left: {k}": v for k, v in t["left"].items()}}
        for n, m in flat.items():
            f = n.replace(": ", "_").replace(" ", "_")
            m["said_true"].to_csv(run.dir / f"said_true_{f}.csv", index=False)
            m["storm_breakdowns"].to_csv(run.dir / f"storm_breakdowns_{f}.csv", index=False)
        summary = {"chosen": t["chosen"], "before 2024": t["before"], "marks": {n: {k: m[k] for k in ("today", "new", "met", "against correction", "against today") if k in m} for n, m in flat.items()}}  # fmt: skip
        text = json.dumps(summary, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
        (run.dir / "summary.json").write_text(text, encoding="utf-8")
        (d / "summary.json").write_text(json.dumps({"run": run.dir.name, **json.loads(text)}, indent=1), encoding="utf-8")  # fmt: skip
        for n, v in after.tables(settings).items():  # added after the first result, no mark is judged with it
            v.to_parquet(d / f"after_{n}.parquet", index=False)
            v.to_csv(run.dir / f"after_{n}.csv", index=False)
        run.log_metrics({"cases": len(t["cases"]), "rule": RULE_HASH, "chosen": t["chosen"]})


if __name__ == "__main__":
    main()
