"""Results of the exam years that are not on the one page, read from the stored exam tables (`runs/<exam>/`)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from esw.brief.desk import EXAM_RUN
from esw.config import Settings, get_settings


def _run(settings: Settings | None) -> Path:
    return (settings or get_settings()).path("runs") / EXAM_RUN


def gold_rule(settings: Settings | None = None) -> dict:
    """The daily metal-or-future rule against holding metal, % a year, and always holding the future."""
    m = pd.read_csv(_run(settings) / "money.csv")
    m = m[m["test"].eq("H-FUND")].set_index("case")
    a, b = m.loc["main case"], m.loc["always futures"]
    return {"months": int(a["n"]), "rule": a["pct_a_year"], "low": a["lo"], "high": a["hi"], "always": b["pct_a_year"]}  # fmt: skip


def warnings(settings: Settings | None = None) -> pd.DataFrame:
    """Breakdown warnings in India, 5 days ahead: ours and the simple method, per level."""
    w = pd.read_csv(_run(settings) / "warnings.csv")
    w = w[w["market"].eq("IN") & w["horizon"].eq(5) & w["method"].isin(["final", "B3"])]
    return w[["method", "level", "breakdowns", "warned", "followed", "all_days"]].reset_index(drop=True)


def failed_trades(settings: Settings | None = None) -> dict[str, dict]:
    """The two trade tests of the exam, order of Rs 1 lakh, after costs: average per trade in Rs with its range, with and without the two
    wild months October 2025 and February 2026."""
    x = pd.read_csv(_run(settings) / "trades.csv")
    x = x[x["order"].eq("Rs 1 lakh")].set_index(["test", "case"])
    out = {}
    for test, all_months, case in (("H-TRADE", "main rule", "main rule"), ("H-SIMPLE", "every gap of 2%, both sides", "every gap of 2%")):  # fmt: skip
        for key, name in (
            (test, all_months),
            (test + " calm", case + ", without October 2025 and February 2026"),
        ):
            r = x.loc[(test, name)]
            out[key] = {"trades": int(r["trades"]), "rupees": 10 * r["net"], "low": 10 * r["lo"], "high": 10 * r["hi"]}  # fmt: skip
    return out


def own_breakdowns(d: dict, days: pd.DatetimeIndex, before: int = 5) -> list[dict]:
    """Mirae's gold and silver ETF in the exam years: every lasting breakdown with the levels of the evenings before it, and how many
    evenings the card stood at WATCH or HIGH in all."""
    f = d["funds"][d["funds"]["mirae"] & d["funds"]["metal"].isin(["gold", "silver"])]
    out = []
    for i, x in f.groupby("instrument_id"):
        r = d["risk"][d["risk"]["instrument_id"].eq(i) & d["risk"]["date"].le(pd.Timestamp(d["meta"]["research_end"]))].set_index("date")  # fmt: skip
        b = d["breakdowns"][d["breakdowns"]["instrument_id"].eq(i)]
        cases = []
        for _, e in b.iterrows():
            k = days.searchsorted(e["date"])
            w = r.reindex(days[max(0, k - before) : k])
            lead = {
                lev: [before - j for j, v in enumerate(w["level_5"]) if v == lev] for lev in ("WATCH", "HIGH")
            }
            cases.append({"first": e["date"], "last": e["end"], "largest": e["peak_dev_bps"], "evenings": w[["p_5", "level_5"]], "days_before": max([*lead["WATCH"], *lead["HIGH"]], default=0), "high_before": max(lead["HIGH"], default=0)})  # fmt: skip
        out.append({"fund": x["fund"].iloc[0], "cases": cases, "high": int(r["level_5"].eq("HIGH").sum()), "watch": int(r["level_5"].eq("WATCH").sum()), "all": len(r)})  # fmt: skip
    return out


def storm(date: pd.Series) -> pd.Series:
    """October 2025, January and February 2026: the two storms of the exam years."""
    return date.between("2025-10-01", "2025-10-31") | date.between("2026-01-01", "2026-02-28")


def high_evenings(d: dict, high: float) -> pd.DataFrame:
    """Evenings at HIGH in the exam years per metal, in the storms and outside them: how many, how many were followed by a lasting
    breakdown within five days, and the average chance that was given."""
    x = d["exam_risk"]
    x = x[x["date"].ge("2024-01-01") & x["p"].ge(high)]
    rows = []
    for metal, group in (("gold", "IN_GOLD"), ("silver", "IN_SILVER")):
        y = x[x["group"].eq(group)]
        for name, on in (("all", y["date"].notna()), ("storms", storm(y["date"])), ("outside", ~storm(y["date"]))):  # fmt: skip
            z = y[on]
            rows.append({"metal": metal, "days": name, "evenings": len(z), "followed": int(z["y"].sum()), "said": z["p"].mean(), "dates": z["date"].nunique()})  # fmt: skip
    return pd.DataFrame(rows).set_index(["metal", "days"])


def calls_without_result(calls: pd.DataFrame, end: pd.Timestamp) -> tuple[int, int, pd.Timestamp]:
    """Premium calls of the exam years whose outcome after five days does not exist: how many, and how many of them fell on the busiest day."""
    x = calls[calls["horizon"].eq(5) & calls["dev_bps"].ge(100) & calls["fell"].isna() & calls["date"].between("2024-01-01", end)]  # fmt: skip
    n = x["date"].value_counts()
    return len(x), int(n.iloc[0]) if len(n) else 0, n.index[0] if len(n) else pd.NaT


__all__ = [
    "calls_without_result",
    "failed_trades",
    "gold_rule",
    "high_evenings",
    "own_breakdowns",
    "storm",
    "warnings",
]
