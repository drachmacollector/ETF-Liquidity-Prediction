"""Scorecard of the afternoon log: `reports/forward/afternoon_scorecard.md`. Only lines written before 2:45 PM count.

A line that names another fund is judged like the test: both funds bought between 2:45 and 3:30 PM (average of the 5-minute bars,
weighted by units), sold at the close 20 trading days later, trading costs of a Rs 1 lakh order taken off. First judgement after 10
episodes."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.afternoon.live import FIRST_DAY, read_log, trading_days
from esw.config import Settings, get_settings
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.value.metals import event_id

HOLD, ENOUGH = 20, 10
RESULTS = (
    "afternoon_results.csv"  # beside the scorecard: every signal that names another fund, with its result
)
BUY_FROM = "14:45"


def days_table(log: pd.DataFrame, days: pd.DatetimeIndex, last: pd.Timestamp) -> pd.DataFrame:
    """Every trading day since the first live day: in time, late, not possible or missing."""
    d = days[(days >= FIRST_DAY) & (days <= last)]
    state = []
    for t in d:
        x = log[log["date"].eq(str(t.date()))]
        ok = len(x) and x["in_time"].eq("True").all()
        state.append("missing" if x.empty else "not possible" if x["kind"].eq("not possible").all() else "in time" if ok else "late")  # fmt: skip
    return pd.DataFrame({"date": d, "state": state})


def purchase_price(minutes: pd.DataFrame, day: pd.Timestamp, fund: str) -> float:
    x = minutes[minutes["date"].eq(day) & minutes["fund"].eq(fund) & minutes["hm"].ge(BUY_FROM) & minutes["volume"].gt(0)]  # fmt: skip
    if x.empty:
        return np.nan
    mid = (x["high"] + x["low"] + x["close"]) / 3
    return float(np.average(mid, weights=x["volume"]))


def judge(log: pd.DataFrame, minutes: pd.DataFrame, px: pd.DataFrame, cost, days: pd.DatetimeIndex) -> pd.DataFrame:  # fmt: skip
    """`px`: columns date, fund, close (unit size of today). `cost(fund, day)`: one way in bps."""
    x = log[log["kind"].eq("dear") & log["other"].ne("")].copy()
    x["date"] = pd.to_datetime(x["date"])
    close = px.pivot(index="date", columns="fund", values="close").sort_index()
    out, until = [], []
    for r in x.itertuples():
        i = days.get_loc(r.date)
        end = days[i + HOLD] if i + HOLD < len(days) else pd.NaT
        g = np.nan
        if pd.notna(end) and end <= close.index.max():
            sell = close.loc[:end].ffill(limit=5).iloc[-1]
            b = {f: purchase_price(minutes, r.date, f) for f in (r.fund, r.other)}
            g = 1e4 * (sell[r.other] / b[r.other] - sell[r.fund] / b[r.fund]) - 2 * (cost(r.other, r.date) - cost(r.fund, r.date))  # fmt: skip
        out.append(g)
        until.append(end)
    x["gain"], x["until"] = (
        np.array(out, dtype=float),
        pd.to_datetime(pd.Series(until, x.index, dtype=object)),
    )
    x["event"] = event_id(x["date"], x["metal"], days) if len(x) else pd.Series(dtype=object)
    return x


def markdown(v: pd.DataFrame, j: pd.DataFrame) -> str:
    n = v["state"].value_counts()
    miss = v.loc[v["state"].isin(["missing", "late", "not possible"])]
    rows = []
    good = j[j["in_time"].eq("True")]
    for m in ("gold", "silver"):
        y = good[good["metal"].eq(m)]
        e = y[y["gain"].notna()].groupby("event")["gain"].mean()
        rows.append({"metal": m, "signals": len(y), "episodes": y["event"].nunique(), "judged": len(e), "other fund better": int((e > 0).sum()),
                     "on Rs 1 lakh": f"Rs {10 * e.mean():+,.0f}" if len(e) else "", "enough to judge": "yes" if len(e) >= ENOUGH else "too early"})  # fmt: skip
    head = f"Since {FIRST_DAY:%d %B %Y}: {n.get('in time', 0)} afternoon{'' if n.get('in time', 0) == 1 else 's'} written in time, {len(miss)} not." if len(v) else f"The first afternoon is {FIRST_DAY:%d %B %Y}."  # fmt: skip
    gaps = " Not in time: " + ", ".join(f"{t.date:%d %b %Y} ({t.state})" for t in miss.itertuples()) + "." if len(miss) else ""  # fmt: skip
    text = f"""# Scorecard of the afternoon signal

{head}{gaps}

{pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True)}

Counted are lines written before 2:45 PM. Purchase between 2:45 and 3:30 PM, sale at the close 20 trading days later, after trading costs. First judgement after {ENOUGH} episodes; large gaps are rare, so this can take years. Rule: `config/afternoon_rule.md`. The evening signals have their own scorecard (`scorecard.md`).

{DISCLAIMER}
"""
    assert_output_ok(text)
    return text


def write(settings: Settings | None = None) -> Path:
    from esw.evaluation import held_out
    from esw.ingest.yf_hours import build
    from esw.monitors.live import live_settings
    from esw.value.live import _cost_model
    from esw.value.study import STORE

    s = settings or get_settings()
    live = live_settings(s)
    log, days = read_log(s), trading_days(live)
    p = s.path("reports") / "forward" / "afternoon_scorecard.md"
    minutes = build(s, live)["in_minutes"]
    i = pd.read_parquet(live.path("curated") / "instrument.parquet").set_index("instrument_id")["ticker"]
    px = pd.read_parquet(live.path("curated") / "px_daily.parquet", columns=["instrument_id", "date", "close"])  # fmt: skip
    px = px.assign(fund=px["instrument_id"].map(i))
    px = px[px["fund"].isin(minutes["fund"].unique())]
    ids = px.drop_duplicates("fund").set_index("fund")["instrument_id"]
    model = _cost_model(held_out.settings_for(STORE, s), live, pd.Timestamp(s.params.DATA_CUTOFF))
    cost = lambda f, d: float(model.estimate([ids[f]], [d], 1e5)["central"].iloc[0])  # noqa: E731
    last = pd.Timestamp(log["date"].max()) if len(log) else FIRST_DAY - pd.Timedelta(days=1)
    j = judge(log, minutes, px, cost, days)
    p.write_text(markdown(days_table(log, days, last), j), encoding="utf-8", newline="\n")
    cols = [
        "date",
        "in_time",
        "metal",
        "fund",
        "dearer_pct",
        "other",
        "less_dear_pct",
        "until",
        "event",
        "gain",
    ]
    j[cols].to_csv(p.with_name(RESULTS), index=False, date_format="%Y-%m-%d", float_format="%.2f", lineterminator="\n")  # fmt: skip
    return p


if __name__ == "__main__":
    print(write())
