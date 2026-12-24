"""One scorecard over all five live logs (P27): `reports/forward/all_logs.md`. `python -m esw.brief.together` writes it.

| log | file in `outputs/forward_log/` | a line counts when written before |
|---|---|---|
| evening | `monitors.csv` | 8:00 AM of the next trading day; its line on metal or future waits for MCX's file of the next morning and is counted apart |
| afternoon | `afternoon.csv` | 2:45 PM of the same day |
| paper | `contra_paper.csv` | 3:30 PM of the next trading day |
| oil and gas | `oilgas.csv` | the next US opening (9:30 AM New York) |
| corrected chances | `screen.csv` | 8:00 AM of the next trading day |

The logs themselves are only read. Results come from the single scorecards of each log and the files beside them; nothing is judged here
anew. A day counts as "in time" when both metals (or all three US funds) were answered in time, as "partly" when only some were. Counts stand beside "enough to judge", so that nobody takes a count for a result."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

from esw.brief import now as nw
from esw.brief import scorecard
from esw.config import Settings, get_settings
from esw.monitors.log import log_path, read_log
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.value.metals import event_id

NAMES = {
    "evening": "Evening signals",
    "future": "Evening: metal or future",
    "afternoon": "Afternoon signal",
    "paper": "Paper log: dear ETF against future",
    "oilgas": "US oil and gas ETFs",
    "screen": "Corrected chances (on trial)",
}
FILES = {"afternoon": "afternoon.csv", "paper": "contra_paper.csv", "oilgas": "oilgas.csv", "screen": "screen.csv"}  # fmt: skip
SINGLE = {"evening": "scorecard.md", "afternoon": "afternoon_scorecard.md", "paper": "contra_paper_scorecard.md", "oilgas": "oilgas_scorecard.md", "screen": "screen_scorecard.md"}  # fmt: skip
FIRST = {
    "evening": scorecard.START,
    "future": scorecard.START,
    **dict.fromkeys(FILES, pd.Timestamp("2026-12-24")),
}
ENOUGH = 10  # episodes, afternoon and paper log
UNITS = {"afternoon": ("metal", ("gold", "silver")), "paper": ("metal", ("gold", "silver")), "oilgas": ("fund", ("USO", "BNO", "UNG")), "screen": ("fund", ("GOLDETF", "SILVERAG"))}  # what must be there every day  # fmt: skip
SCREEN_ENOUGH = "5 tense spells or 20 warnings in a calm market"


def deadline(name: str, day: pd.Timestamp, days: pd.DatetimeIndex) -> pd.Timestamp:
    """India time, without a zone, up to which a line for `day` counts."""
    if name == "afternoon":
        return day + pd.Timedelta(hours=14, minutes=45)
    nxt = days[days.searchsorted(day, side="right")]
    if name == "oilgas":
        t = (nxt + pd.Timedelta(hours=9, minutes=30)).tz_localize("America/New_York")
        return t.tz_convert("Asia/Kolkata").tz_localize(None)
    return nxt + (pd.Timedelta(hours=15, minutes=30) if name == "paper" else pd.Timedelta(hours=8))


def read(name: str, settings: Settings) -> pd.DataFrame:
    p = settings.root / "outputs" / "forward_log" / FILES[name]
    return pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame(columns=["date", "in_time", "text"])  # fmt: skip


def day_state(good: list[bool], late: list[bool]) -> str:
    """One day from its units (metals, funds). `good`: answered and in time. `late`: answered, but late."""
    return "in time" if all(good) else "partly" if any(good) else "late" if any(late) else "not possible"


def written(name: str, x: pd.DataFrame) -> dict[pd.Timestamp, str]:
    """Day -> "in time", "partly", "late" or "not possible". `x`: the lines of one log. Lines beyond the units that must be there every day (other
    funds of the corrected chances) do not matter."""
    out, (by, need) = {}, UNITS[name]
    for d, g in x.groupby("date"):
        no = g["kind"].eq("not possible") if "kind" in g else g["text"].str.contains(": not possible,")
        ok = g["in_time"].astype(str).eq("True")
        q = {u: g[by].eq(u) for u in need}
        out[pd.Timestamp(d)] = day_state([bool((m & ok & ~no).any()) for m in q.values()], [bool((m & ~ok & ~no).any()) for m in q.values()])  # fmt: skip
    return out


def day_states(name: str, got: dict[pd.Timestamp, str], days: pd.DatetimeIndex, now: dt.datetime) -> pd.DataFrame:  # fmt: skip
    """Every trading day since the log began. "missing": no line although its time is over; "open": the line may still come."""
    rows = []
    for d in days[(days >= FIRST[name]) & (days <= pd.Timestamp(now))]:
        state = got.get(d) or ("missing" if pd.Timestamp(now) >= deadline(name, d, days) else "open")
        rows.append({"date": d, "state": state})
    return pd.DataFrame(rows, columns=["date", "state"])


def in_a_row(t: pd.DataFrame) -> int:
    """Longest run of days written in time, fully or partly answered; days that are still open do not break it."""
    best = run = 0
    for s in t.loc[t["state"].ne("open"), "state"]:
        run = run + 1 if s in ("in time", "partly") else 0
        best = max(best, run)
    return best


def states(settings: Settings, india: pd.DatetimeIndex, us: pd.DatetimeIndex, now: dt.datetime) -> dict[str, pd.DataFrame]:  # fmt: skip
    x = scorecard.judged_lines(read_log(log_path(settings)))
    out = {}
    for n, monitor, need in (("evening", "market_alarm", ("gold", "silver")), ("future", "metal_or_future", (None,))):  # fmt: skip
        got = {}
        for d, g in x[x["monitor"].eq(monitor)].groupby("date"):
            q = [g if u is None else g[g["id"].eq(u)] for u in need]
            got[d] = day_state([bool(len(v) and v["on_time"].all()) for v in q], [bool(len(v)) for v in q])
        out[n] = day_states(n, got, india, now)
    for n in FILES:
        out[n] = day_states(n, written(n, read(n, settings)), us if n == "oilgas" else india, now)
    return out


def calendars(settings: Settings) -> tuple[pd.DatetimeIndex, pd.DatetimeIndex]:
    from esw.monitors.live import live_settings

    c = pd.read_parquet(live_settings(settings).path("curated") / "calendar.parquet")
    c = c[c["is_trading"].astype(bool)].assign(date=lambda t: pd.to_datetime(t["date"]))
    return tuple(pd.DatetimeIndex(c.loc[c["market"].eq(m), "date"].sort_values()) for m in ("XNSE", "XNYS"))


# ---------------------------------------------------------------- what the lines said and what became of it
def _results(settings: Settings, name: str) -> pd.DataFrame | None:
    p = settings.path("reports") / "forward" / name
    return pd.read_csv(p) if p.exists() else None


def _episodes(x: pd.DataFrame | None, metal: str, col: str) -> pd.Series:
    if x is None or x.empty:
        return pd.Series(dtype=float)
    y = x[x["metal"].eq(metal) & x[col].notna()]
    if "in_time" in y:
        y = y[y["in_time"].astype(str).eq("True")]
    return y.groupby("event")[col].mean()


def outcomes(settings: Settings, evening: dict, days: pd.DatetimeIndex) -> pd.DataFrame:
    """One line per signal of every log. Only lines written in time."""
    rows = []

    def add(log, signal, said, judged, right, result, needed, enough):
        rows.append({"log": NAMES[log], "signal": signal, "said": said, "judged": judged, "right": right, "result": result, "first judgement after": needed, "enough": "yes" if enough else "too early"})  # fmt: skip

    need = {"Premium call": "20 calls in 5 events", "Market alarm*": "5 times on", "Another gold ETF*": "10 episodes", "Another silver ETF*": "10 episodes", "Metal or future": "no limit set, counts only"}  # fmt: skip
    for _, r in scorecard.summary(evening, True).iterrows():
        add("evening", r["signal"], r["said"], r["judged"], r["right"], r["result"], need[r["signal"]], r["enough"])  # fmt: skip
    for name, kind, file, col, word in (("afternoon", "dear", "afternoon_results.csv", "gain", "another"), ("paper", "paper trade", "contra_paper_results.csv", "net", "future instead of a dear")):  # fmt: skip
        x, res = read(name, settings), _results(settings, file)
        x = x[x["in_time"].eq("True") & x["kind"].eq(kind)] if len(x) else x
        if name == "afternoon" and len(x):
            x = x[x["other"].ne("")]  # without another fund there is nothing to compare
        x = x.assign(event=event_id(pd.to_datetime(x["date"]), x["metal"], days) if len(x) else "")
        for m in ("gold", "silver"):
            e = _episodes(res, m, col)
            said = x.loc[x["metal"].eq(m), "event"].nunique() if len(x) else 0
            add(name, f"{word[0].upper()}{word[1:]} {m} ETF", said, len(e), int((e > 0).sum()), f"{'-' if e.mean() < 0 else '+'}Rs {abs(10 * e.mean()):,.0f} on Rs 1 lakh" if len(e) else "", f"{ENOUGH} episodes", len(e) >= ENOUGH)  # fmt: skip
    x, res = read("oilgas", settings), _results(settings, "oilgas_results.csv")
    for f in ("USO", "BNO", "UNG"):
        said = int((x["fund"].eq(f) & x["in_time"].eq("True") & x["said_pct"].ne("")).sum()) if len(x) else 0
        g = res[res["fund"].eq(f) & res["in_time"].astype(str).eq("True")] if res is not None else pd.DataFrame()  # fmt: skip
        miss = (g["behind"] - g["said"]).abs().mean() if len(g) else np.nan
        add("oilgas", f"{f}: how far behind in 20 trading days", said, len(g), "", f"said {g['said'].mean():+.1f}, came {g['behind'].mean():+.1f}, average miss {miss:.1f} points" if len(g) else "", "20 lines are about one case; counts only", False)  # fmt: skip
    x, res = read("screen", settings), _results(settings, "screen_results.csv")
    high = x[x["in_time"].eq("True") & x["level"].eq("HIGH")] if len(x) else x
    for m in ("gold", "silver"):
        for k in ("calm", "tense"):
            said = int((high["metal"].eq(m) & high["market"].eq(k)).sum()) if len(high) else 0
            g = res[res["metal"].eq(m) & res["market"].eq(k) & res["level"].eq("HIGH")] if res is not None else pd.DataFrame()  # fmt: skip
            add("screen", f"{m.capitalize()} at HIGH, {k} market", said, len(g), int(g["y"].sum()) if len(g) else 0, f"a breakdown followed in {int(g['y'].sum())} of {len(g)} cases" if len(g) else "", SCREEN_ENOUGH, False)  # fmt: skip
    return pd.DataFrame(rows)


def build(d: dict, settings: Settings | None = None, now: dt.datetime | None = None) -> dict:
    """`d`: the desk tables. `now`: India time without a zone."""
    s, now = settings or get_settings(), now or nw.clock_now()
    india, us = calendars(s)
    t = states(s, india, us, now)
    return {"now": now, "states": t, "outcomes": outcomes(s, scorecard.build(d, s), india), "values": nw.value_check(read("afternoon", s), d["funds"])}  # fmt: skip


def counts(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for n, x in t.items():
        v = x["state"].value_counts()
        rows.append({"log": NAMES[n], "since": f"{FIRST[n].day} {FIRST[n]:%b %Y}", "in time": int(v.get("in time", 0)), "partly": int(v.get("partly", 0)), "late": int(v.get("late", 0)), "not possible": int(v.get("not possible", 0)), "missing": int(v.get("missing", 0)), "still to come": int(v.get("open", 0)), "most in a row": in_a_row(x)})  # fmt: skip
    return pd.DataFrame(rows)


WORD = {"partly": "partly answered", "not possible": "no answer possible"}


def gaps(t: dict[str, pd.DataFrame]) -> str:
    """The days that were not in time, by name."""
    out = []
    for n, x in t.items():
        y = x[x["state"].isin(["missing", "late", "not possible", "partly"])]
        if len(y):
            out.append(f"{NAMES[n]}: " + ", ".join(f"{r.date.day} {r.date:%b %Y} ({WORD.get(r.state, r.state)})" for r in y.itertuples()))  # fmt: skip
    return ". ".join(out) + "." if out else "No day is missing, late or without an answer."


def one_line(t: dict[str, pd.DataFrame]) -> str:
    """The state of all logs in one sentence."""
    c = counts(t).set_index("log")
    said = ", ".join(f"{n[0].lower() + n[1:] if not n.startswith('US') else n} {r['in time']} of {r['in time'] + r['partly'] + r['late'] + r['not possible'] + r['missing']}" for n, r in c.iterrows())  # fmt: skip
    return f"Days written in time, of those whose time is over: {said}. {gaps(t)}"


def value_sentence(v: pd.DataFrame) -> str:
    """How NSE's live fund value and our own estimate compare with the NAV of the same day, so far."""
    if v.empty:
        return "No afternoon yet."
    out, known = [], v[v["live_off"].notna()]
    for f, g in known.groupby("fund"):
        a = g["live_off"].abs()
        out.append(f"{f}: {len(g)} afternoon{'' if len(g) == 1 else 's'}, NSE's live value {'' if len(g) == 1 else 'in the middle '}{a.median():.2f}% away from the NAV of the day" + ("" if len(g) == 1 else f", at most {a.max():.2f}%"))  # fmt: skip
    wait = v[v["nav"].isna()]["date"].nunique()
    empty, n = int(v["estimate"].isna().sum()), len(v)
    none = int((v["live"].isna() & v["nav"].notna()).sum())
    text = "; ".join(out) + "." if out else "The NAVs of the first afternoon are not out yet." if wait else "NSE has shown no live value yet that could be compared."  # fmt: skip
    if none:
        text += f" NSE showed no live value in {none} case{'' if none == 1 else 's'}."
    if out and wait:
        text += f" {wait} afternoon{'' if wait == 1 else 's'} still without a NAV."
    return text + f" Our own estimate was empty in {empty} of {n} cases."


def markdown(r: dict) -> str:
    n = r["now"]
    v = r["values"].tail(20)
    p = lambda x, k: "" if pd.isna(x) else f"{x:{k}}"  # noqa: E731
    rows = [{"afternoon": f"{x.date.day} {x.date:%b %Y}", "fund": x.fund, "price on NSE": p(x.price, ".2f"), "NSE's live value": p(x.live, ".2f"), "our estimate": p(x.estimate, ".2f") or "empty", "NAV of the day": p(x.nav, ".2f") or "not out yet", "live value off by, %": p(x.live_off, "+.2f"), "estimate off by, %": p(x.estimate_off, "+.2f")} for x in v.itertuples()]  # fmt: skip
    text = f"""# All five live logs in one place

As of {n.day} {n:%B %Y}, {f"{n:%I:%M %p}".lstrip("0")}. A line counts only when it was written before its outcome could be known: before the deadline in the text below the table. Lines are added, never changed.

## Were they written in time?

{counts(r["states"]).to_markdown(index=False, disable_numparse=True)}

{gaps(r["states"])} Deadlines: evening and corrected chances 8:00 AM of the next trading day; afternoon 2:45 PM; paper log 3:30 PM of the next trading day (its rule leaves no choice, its result comes 20 trading days later); oil and gas the next US opening. "Partly": only one metal or some of the funds were answered in time. "Still to come": the time for that day is not over. "Most in a row": trading days in time one after the other.

## What they said, and what became of it

{r["outcomes"].to_markdown(index=False, disable_numparse=True)}

Only lines in time. "Said": calls, times on, evenings; for another fund and the paper log episodes (signals of one metal close together count once); for oil and gas and the corrected chances single lines. "Judged": the outcome is known. "Right": the premium came down (premium call), a break followed (alarm), the other fund or the future did better after costs (episodes), a lasting breakdown followed (corrected chances: a count, not a score). Until "enough" says yes these are counts, not results.

## NSE's live fund value in the afternoon

{value_sentence(r["values"])} Part of the difference is the metal's own move between 2:32 PM and the hour of the NAV.

{pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True) if rows else ""}

Single scorecards beside this file: {", ".join(f"`{x}`" for x in SINGLE.values())}. \\* Rule found after 2024 to 2026 had been looked at. The paper log and the corrected chances are trials and recommend nothing.

{DISCLAIMER}
"""
    assert_output_ok(text)
    return text


def write(d: dict, settings: Settings | None = None, now: dt.datetime | None = None) -> Path:
    s = settings or get_settings()
    p = s.path("reports") / "forward" / "all_logs.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(markdown(build(d, s, now)), encoding="utf-8", newline="\n")
    return p
