"""How the lines of the forward log did. `esw report forward` -> `reports/forward/scorecard.md`.

**What counts.** For every evening, signal and fund the last line written before 8:00 AM of the next trading day (`backfilled` = False).
A line changed after that is ignored; a signal withdrawn in time is no signal. Lines written late are judged beside them, never together:
they show what the system would have said, not what it did say.

**When a signal is judged** (D-072, D-068):

| signal | right if | known after | first judgement |
|---|---|---|---|
| `premium_call` | the premium is lower 5 trading days later | 5 trading days | 20 calls in 5 events |
| `market_alarm` | a break (middle fund 2% off) follows while it is on or within 10 trading days | 10 trading days after its last evening | 5 times on |
| `buy_other_fund` | the other fund did better over 20 trading days, after costs | 21 trading days | 10 episodes |
| `metal_or_future` | metal beat the future when it said metal, or the other way round | the next contract change | no limit set, counts only |

Below these numbers the scorecard shows counts and says that it is too early."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.monitors.log import log_path, read_log
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.value import market_alarm as ma
from esw.value import overpaid as op
from esw.value.metals import event_id

START = pd.Timestamp("2026-12-23")  # first evening of the live test (D-072)
LIMITS = {"premium_call": (20, "calls"), "market_alarm": (5, "times on"), "buy_other_fund": (10, "episodes")}
CALL_EVENTS = 5
SAID = re.compile(r"([\d.]+) points in 1 day, ([\d.]+) in 3, ([\d.]+) in 5")


def judged_lines(log: pd.DataFrame) -> pd.DataFrame:
    """One line per evening, signal and fund, with `on_time`; withdrawn signals are gone."""
    x = log[log["market"].eq("IN")].copy()
    x["date"] = pd.to_datetime(x["asof_date"])
    x["on_time"] = ~x["backfilled"].astype(str).eq("True")
    x["revision"] = pd.to_numeric(x["revision"])
    key = ["date", "monitor", "id"]
    x = x.sort_values(
        [*key, "on_time", "revision"]
    )  # the last line in time wins; without one, the last late line
    x = x.drop_duplicates(key, keep="last")
    return x[~x["text"].astype(str).str.startswith("Withdrawn")].reset_index(drop=True)


def on_time_evenings(settings: Settings | None = None) -> int:
    """Evenings since the live test began whose market alarm was written in time."""
    x = judged_lines(read_log(log_path(settings or get_settings())))
    return int(x.loc[x["monitor"].eq("market_alarm") & x["on_time"] & x["date"].ge(START), "date"].nunique())


def calls(x: pd.DataFrame, funds: pd.DataFrame, days: pd.DatetimeIndex, last: pd.Timestamp) -> pd.DataFrame:
    """Premium calls of the log with what happened, from the price tables."""
    c = x[x["monitor"].eq("premium_call")].copy()
    said = c["text"].str.extract(SAID).astype(float) * 100
    c["said_1"], c["said_3"], c["said_5"] = said[0], said[1], c["value"].astype(float)
    prem = funds.set_index(["instrument_id", "date"])["prem_bps"]
    dev = funds.set_index(["instrument_id", "date"])["dev_bps"]
    c["dearer"] = [dev.get((i, t), np.nan) for i, t in zip(c["id"], c["date"], strict=True)]
    for h in (1, 3, 5):
        at = days[np.minimum(days.searchsorted(c["date"]) + h, len(days) - 1)]
        c[f"fell_{h}"] = [prem.get((i, t), np.nan) - prem.get((i, u), np.nan) if u <= last else np.nan for i, t, u in zip(c["id"], c["date"], at, strict=True)]  # fmt: skip
    metal = funds.drop_duplicates("instrument_id").set_index("instrument_id")["metal"]
    c["metal"] = c["id"].map(metal)
    c["over"] = (
        days[np.minimum(days.searchsorted(c["date"]) + 5, len(days) - 1)] <= last
    )  # five days are over, NAV or not
    c["event"] = event_id(c["date"], c["metal"], days) if len(c) else pd.Series(dtype=object)
    return c


def alarm_spells(
    x: pd.DataFrame, stages: pd.DataFrame, days: pd.DatetimeIndex, on_time: bool
) -> pd.DataFrame:
    """The spells of the logged alarm. `false` only after ten trading days without a break."""
    a = x[x["monitor"].eq("market_alarm") & x["on_time"].eq(on_time)]
    if a.empty:
        return pd.DataFrame()
    s = stages.merge(a[["date", "id", "direction"]].rename(columns={"id": "metal"}), on=["metal", "date"], how="left")  # fmt: skip
    on = s["direction"].notna() & s["direction"].ne("calm")
    last = stages["date"].max()
    r = ma.spells(s, on, str(a["date"].min().date()), str(last.date()))
    if len(r):
        over = days.searchsorted(r["last evening"]) + ma.AHEAD <= days.searchsorted(last)
        r["outcome"] = r["outcome"].mask(r["outcome"].eq("false") & ~over, "open")
    return r


def purchase(funds: pd.DataFrame, days: pd.DatetimeIndex, date, fund: str, other: str, last) -> float:
    """Gain in bps of a buyer who took `other` instead of `fund`: both at the next close, 20 trading days, costs deducted."""
    i = days.searchsorted(date)
    b, s = days[i + 1], days[i + 1 + op.SWITCH_HOLD]
    if s > last:
        return np.nan
    p = funds[funds["fund"].isin([fund, other]) & funds["date"].between(b, s)]
    p = p.pivot(index="date", columns="fund", values=["close", "cost_bps"]).reindex(days[(days >= b) & (days <= s)])  # fmt: skip
    if p.empty or fund not in p["close"] or other not in p["close"]:
        return np.nan
    c, cost = p["close"], p["cost_bps"].iloc[0]
    end = c.ffill(limit=5).iloc[-1]
    return float(1e4 * (end[other] / c.iloc[0][other] - end[fund] / c.iloc[0][fund]) - (cost[other] - cost[fund]))  # fmt: skip


def others(x: pd.DataFrame, funds: pd.DataFrame, days: pd.DatetimeIndex, last: pd.Timestamp) -> pd.DataFrame:
    o = x[x["monitor"].eq("buy_other_fund")].copy()
    o["metal"] = o["id"].map(funds.drop_duplicates("instrument_id").set_index("instrument_id")["metal"])
    o["gain"] = [purchase(funds, days, t, f, g, last) for t, f, g in zip(o["date"], o["name"], o["direction"], strict=True)]  # fmt: skip
    o["event"] = event_id(o["date"], o["metal"], days) if len(o) else pd.Series(dtype=object)
    return o


def gold(x: pd.DataFrame, book: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    """One row per finished contract. Judged is the signal of the evening before the contract change, the last one a fund could act on."""
    g = x[x["monitor"].eq("metal_or_future")].set_index("date")
    eve = days[np.maximum(days.searchsorted(book["start"]) - 1, 0)]
    b = book.assign(evening=eve)[pd.Index(eve).isin(g.index)].copy()
    b["said"], b["on_time"] = b["evening"].map(g["direction"]), b["evening"].map(g["on_time"])
    b["right"] = np.where(b["said"].eq("metal"), b["future"] < 0, np.where(b["said"].eq("futures"), b["future"] > 0, np.nan))  # fmt: skip
    return b


def evenings(x: pd.DataFrame, days: pd.DatetimeIndex, last: pd.Timestamp) -> pd.DataFrame:
    """Every trading evening since the live test began: written in time, late, or missing."""
    d = days[(days >= START) & (days <= last)]
    a = x[x["monitor"].eq("market_alarm")].groupby("date")["on_time"].all()
    state = [("in time" if a[t] else "late") if t in a.index else "missing" for t in d]
    return pd.DataFrame({"date": d, "log": state})


def build(d: dict, settings: Settings | None = None, log: pd.DataFrame | None = None) -> dict:
    """All parts of the scorecard. `d`: the desk tables."""
    x = judged_lines(read_log(log_path(settings or get_settings())) if log is None else log)
    days, last = pd.DatetimeIndex(d["days"]["date"]), pd.Timestamp(d["meta"]["last_evening"])
    f = d["funds"][d["funds"]["metal"].isin(["gold", "silver"])]
    return {
        "lines": x, "last": last, "evenings": evenings(x, days, last), "calls": calls(x, f, days, last), "others": others(x, f, days, last),
        "alarm": {t: alarm_spells(x, d["stages"], days, t) for t in (True, False)}, "gold": gold(x, d["gold_book"], days),
    }  # fmt: skip


def summary(r: dict, on_time: bool) -> pd.DataFrame:
    """One line per signal: said, judged, right, still open, and whether it is enough for a judgement."""
    rows = []
    c = r["calls"][r["calls"]["on_time"].eq(on_time)]
    k = c[c["fell_5"].notna()]
    enough = len(k) >= LIMITS["premium_call"][0] and k["event"].nunique() >= CALL_EVENTS
    rows.append({"signal": "Premium call", "said": len(c), "judged": len(k), "right": int((k["fell_5"] > 0).sum()), "open": int((~c["over"]).sum()),
                 "result": f"{k['dearer'].mean() / 100:.1f}% dearer, {k['said_5'].mean() / 100:.1f} said, {k['fell_5'].mean() / 100:.1f} gone after 5 days" + (f"; {int((c['over'] & c['fell_5'].isna()).sum())} without a NAV on the fifth day" if (c["over"] & c["fell_5"].isna()).any() else "") if len(k) else "", "enough": enough})  # fmt: skip
    a = r["alarm"][on_time]
    j = a[a["outcome"].ne("open")] if len(a) else a
    rows.append({"signal": "Market alarm*", "said": len(a), "judged": len(j), "right": int(j["outcome"].eq("right").sum()) if len(j) else 0, "open": len(a) - len(j),
                 "result": f"{int(j['outcome'].eq('false').sum())} false, {int(j['outcome'].isin(['same day', 'after a break']).sum())} with or after a break" if len(j) else "", "enough": len(j) >= LIMITS["market_alarm"][0]})  # fmt: skip
    for m, name in (("gold", "Another gold ETF*"), ("silver", "Another silver ETF*")):
        o = r["others"]
        o = o[o["on_time"].eq(on_time) & o["metal"].eq(m)]
        e = o[o["gain"].notna()].groupby("event")["gain"].mean()
        rows.append({"signal": name, "said": o["event"].nunique(), "judged": len(e), "right": int((e > 0).sum()), "open": o["event"].nunique() - len(e),
                     "result": f"Rs {round(10 * e.mean(), -1):+,.0f} on Rs 1 lakh" if len(e) else "", "enough": len(e) >= LIMITS["buy_other_fund"][0]})  # fmt: skip
    g = (
        r["gold"][r["gold"]["on_time"].eq(on_time) & r["gold"]["right"].notna()]
        if len(r["gold"])
        else r["gold"]
    )
    n = r["lines"]
    n = n[n["monitor"].eq("metal_or_future") & n["on_time"].eq(on_time)]
    rows.append({"signal": "Metal or future", "said": len(n), "judged": len(g), "right": int(g["right"].sum()) if len(g) else 0, "open": 0,
                 "result": f"{n['direction'].value_counts().to_dict()}".strip("{}").replace("'", "") + " (evenings); judged once per contract" if len(n) else "", "enough": False})  # fmt: skip
    return pd.DataFrame(rows)


def _table(t: pd.DataFrame) -> str:
    x = t.assign(enough=t["enough"].map({True: "yes", False: "too early"})).rename(columns={"enough": "enough to judge"})  # fmt: skip
    return x.to_markdown(index=False, disable_numparse=True)


def markdown(r: dict) -> str:
    v = r["evenings"]
    n = v["log"].value_counts()
    c = r["calls"].sort_values("date")
    show = c[["date", "name", "on_time", "dearer", "said_1", "said_3", "said_5", "fell_1", "fell_3", "fell_5"]].copy()  # fmt: skip
    show["date"], show["on_time"] = show["date"].dt.strftime("%d %b %Y"), show["on_time"].map({True: "in time", False: "late"})  # fmt: skip
    for k in ("dearer", "said_1", "said_3", "said_5", "fell_1", "fell_3", "fell_5"):
        show[k] = show[k].map(lambda z: "" if pd.isna(z) else f"{z / 100:.1f}")
    show.columns = ["evening", "fund", "written", "dearer, %", "said 1 day", "said 3", "said 5", "gone 1 day", "gone 3", "gone 5"]  # fmt: skip
    missing = v.loc[v["log"].eq("missing"), "date"]
    gaps = "" if missing.empty else " Missing: " + ", ".join(f"{t:%d %b %Y}" for t in missing) + "."
    first = f"The live test began with the evening of {START:%d %B %Y}. Up to {r['last']:%d %B %Y}: {n.get('in time', 0)} evening{'' if n.get('in time', 0) == 1 else 's'} written in time, {n.get('late', 0)} late, {n.get('missing', 0)} missing.{gaps}"  # fmt: skip
    if not len(v):
        first = f"The live test begins with the evening of {START:%d %B %Y}. The last complete evening is {r['last']:%d %B %Y}, so there is nothing to judge yet."  # fmt: skip
    return f"""# Scorecard of the live log

{first}

## Written before the outcome: the evidence

{_table(summary(r, True))}

"Said": calls, times on, episodes or evenings. "Judged": the outcome is known. How each signal is judged: `src/esw/brief/scorecard.py`. First judgement after 20 calls in 5 events, 5 times on, 10 episodes; until then these are counts, not results.

## Written late: what the system would have said since 17 November 2026

No evidence, because the outcome could have been known. Rules were not chosen on these days.

{_table(summary(r, False))}

## Every premium call of the log

{show.to_markdown(index=False, disable_numparse=True) if len(show) else "None yet."}

\\* Rule found after 2024 to 2026 had been looked at.

{DISCLAIMER}
"""


def write(d: dict, settings: Settings | None = None) -> tuple[Path, dict]:
    settings = settings or get_settings()
    r = build(d, settings)
    text = markdown(r)
    assert_output_ok(text)
    p = settings.path("reports") / "forward" / "scorecard.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    return p, r
