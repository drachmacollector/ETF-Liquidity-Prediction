"""P19 T19.3: day-by-day replays of market incidents: what the system would have shown each evening.

Every table is read only up to `dev_end(market, settings)`, so the same functions serve the development years and the
capped copies of `esw.evaluation.held_out`. Events are placed on the local day they became known (`known_at`).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.evaluation.dataset import dev_end
from esw.evaluation.splits import market_days
from esw.explain.build import fund_names
from esw.explain.forecasts import LEVELS, full_text, levels
from esw.plotting import AXIS, DOWN, GRID, INK, MUTED, NEUTRAL, SERIES, pyplot, save
from esw.reporting.wording import DISCLAIMER, assert_output_ok

BEFORE, AFTER, MAX_ROWS, SOON = 20, 60, 40, 5
TZ = {"US": "America/New_York", "IN": "Asia/Kolkata"}
UNIT = {"US": "$", "IN": "Rs"}
EVENTS = {
    "creation_limited": "creation of new units limited", "creation_resumed": "creation of new units resumed",
    "creation_suspended": "creation of new units suspended", "fund_liquidation_announced": "closing of the fund announced",
    "industry_cap_stop": "overseas limit reached, new money stopped", "market_closure_unscheduled": "home market closed",
    "market_reopen": "home market opens again", "prospectus_risk_warning": "issuer warns of few registered units",
    "registration_effective": "new units registered", "subscription_halt_fof": "fund-of-funds stops new money",
    "subscription_resume_fof": "fund-of-funds takes new money again", "trading_halt": "trading halt in the home market",
}  # fmt: skip
CHAIN = ["wf_parity_to_spot", "wf_spot_to_nav", "wf_nav_to_price"]


class NoData(ValueError):
    """The replay cannot be written; the message is the reason."""


@dataclass
class Case:
    id: str
    name: str
    funds: list[str]
    onset: pd.Timestamp
    end: pd.Timestamp | None  # None: no end on record
    linked: bool = True
    days: pd.DatetimeIndex = field(default_factory=lambda: pd.DatetimeIndex([]))
    cut: str = ""  # why the replay stops before the end


@dataclass
class Fund:
    id: str
    name: str
    px: pd.DataFrame  # one row per day of the fund, index date
    y: pd.DataFrame  # breakdown forecasts, index date, with `lev`
    rev: pd.DataFrame  # closing forecasts, index date
    eps: pd.DataFrame  # breakdowns that touch the window
    starts: list[pd.Timestamp]
    warned: list[int | None]  # per start: highest level on the 5 evenings before, None = no forecast then
    watch: pd.Timestamp | None
    high: pd.Timestamp | None
    peak: pd.Timestamp
    judged: bool  # enough history for the breakdown rules and forecasts


# ---------------------------------------------------------------- reading
def _read(path: Path, dates: str, lo, hi, columns=None, **isin) -> pd.DataFrame:
    f = [(dates, ">=", pd.Timestamp(lo)), (dates, "<=", pd.Timestamp(hi))]
    return pd.read_parquet(path, columns=columns, filters=f + [(k, "in", list(v)) for k, v in isin.items()])


def _explained(run_dirs: list[Path], name: str, funds: list[str], lo, hi) -> pd.DataFrame:
    """Rows of an explanation table from every folder that has it; the first folder wins on a double day."""
    files = [
        p for d in run_dirs for p in (Path(d) / "explain" / f"{name}.parquet", Path(d) / f"{name}.parquet")
    ]
    files = [p for p in files if p.exists()]
    if not files:
        raise FileNotFoundError(f"{name}.parquet is in none of {[str(d) for d in run_dirs]}")
    parts = [_read(p, "date", lo, hi, instrument_id=funds) for p in files]
    parts = [p for p in parts if len(p)] or parts[:1]
    return pd.concat(parts, ignore_index=True).drop_duplicates(["instrument_id", "date"]).sort_values("date")


def _first_day(run_dirs: list[Path], name: str) -> pd.Timestamp | None:
    files = [
        p for d in run_dirs for p in (Path(d) / "explain" / f"{name}.parquet", Path(d) / f"{name}.parquet")
    ]
    first = [pd.read_parquet(p, columns=["date"])["date"].min() for p in files if p.exists()]
    return min((d for d in first if pd.notna(d)), default=None)


def _episodes(settings: Settings, market: str) -> pd.DataFrame:
    """Breakdowns that began up to the last day that may be read. A later end is not used, only that it runs on."""
    end = dev_end(market, settings)
    p = settings.path("derived") / "labels" / "episodes.parquet"
    e = pd.read_parquet(p, filters=[("market", "==", market), ("onset", "<=", end)])
    e["runs_on"], e["later"] = e["end"] >= end, e["end"] > end
    e["end"] = e["end"].clip(upper=end)
    return e


def _linked(e: pd.DataFrame, incident: str) -> pd.Series:
    return e["incident_id"].fillna("").astype(str).str.split(";").map(lambda v: incident in v).astype(bool)


def largest_unlinked(
    settings: Settings, market: str, start, n: int = 3, end: pd.Timestamp | None = None
) -> pd.DataFrame:
    """The `n` largest breakdowns that belong to no listed incident and began from `start` on. Those whose gap is probably
    only the time difference between price and NAV (`timing_suspect`) are taken only if there are not enough others. One
    that ends after the last day that may be read is left out: its size is not known yet."""
    e = _episodes(settings, market)
    e = e[e["incident_id"].fillna("").eq("") & (e["onset"] >= pd.Timestamp(start)) & ~e["later"]]
    if end is not None:
        e = e[e["onset"] <= pd.Timestamp(end)]
    e = e.assign(size=e["peak_dev_bps"].abs(), suspect=e["timing_suspect"].astype(bool))
    return (
        e.sort_values(["suspect", "size"], ascending=[True, False]).head(n).drop(columns=["size", "suspect"])
    )


# ---------------------------------------------------------------- the case and its days
def window(onset, end, days: pd.DatetimeIndex) -> tuple[pd.DatetimeIndex, str]:
    """Trading days of a replay (20 before the onset to the end, at most 60 after the onset) and why it stops early."""
    i = days.searchsorted(pd.Timestamp(onset))
    if i >= len(days):
        raise NoData(f"it begins on {_d(onset)}, after the last day of the data ({_d(days[-1])})")
    last = len(days) - 1 if end is None else max(days.searchsorted(pd.Timestamp(end), side="right") - 1, i)
    stop = min(i + AFTER, last, len(days) - 1)
    if end is None:
        why = f"The incident has no end on record. This replay stops on {_d(days[stop])}"
        cut = (
            f"{why}, {AFTER} trading days after its start."
            if stop == i + AFTER
            else f"{why}, the last day of the data."
        )
    elif stop < last:
        cut = f"The incident ran on until {_d(end)}. This replay stops on {_d(days[stop])}, {AFTER} trading days after its start."
    elif pd.Timestamp(end) >= days[-1]:
        cut = f"The incident was not over on {_d(days[stop])}, the last day of the data."
    else:
        cut = ""
    return days[max(i - BEFORE, 0) : stop + 1], cut


def _case(which: str, market: str, settings: Settings, e: pd.DataFrame) -> Case:
    c = pd.read_csv(settings.path("reference") / "incidents.csv", dtype=str).set_index("incident_id")
    if which in c.index:
        r = c.loc[which]
        if r["market"] != market:
            raise ValueError(f"{which} belongs to {r['market']}")
        end = None
        if isinstance(r["approx_end"], str):
            end = max([pd.Timestamp(r["approx_end"]), *e.loc[_linked(e, which), "end"]])
        case = Case(which, r["name"], r["instrument_ids"].split(";"), pd.Timestamp(r["approx_onset"]), end)
    else:
        m = e[e["episode_id"] == which]
        if m.empty:
            raise ValueError(f"{which}: neither a listed incident nor a breakdown of {market}")
        r = m.iloc[0]
        name = f"{fund_names(settings).get(r['instrument_id'], r['instrument_id'])}, {r['onset']:%B %Y}"
        case = Case(which, name, [r["instrument_id"]], r["onset"], r["end"], linked=False)
    days = market_days(market, settings)
    case.days, case.cut = window(case.onset, case.end, days[days <= dev_end(market, settings)])
    return case


def event_markers(events: pd.DataFrame, market: str) -> pd.DataFrame:
    """One line per piece of news: `day` = local calendar day on which it became known. The day it took effect is text only."""
    rows = []
    for r in events.itertuples(index=False):
        what = EVENTS.get(r.type, str(r.type).replace("_", " "))
        for at, text in ((r.known_at, what), (r.ended_known_at, f"end of: {what}")):
            if pd.isna(at) or (at is r.ended_known_at and (events["known_at"] == at).any()):
                continue
            t = pd.Timestamp(at)
            t = (t.tz_localize("UTC") if t.tzinfo is None else t).tz_convert(TZ[market])
            eff = "" if text != what or pd.isna(r.effective_at) else f"{pd.Timestamp(r.effective_at):{'%b %Y' if r.date_precision == 'month' else '%d %b %Y'}}"  # fmt: skip
            rows.append({"day": t.tz_localize(None).normalize(), "time": f"{t:%H:%M}", "text": text, "effective": eff,
                         "funds": r.instrument_ids})  # fmt: skip
    m = pd.DataFrame(rows, columns=["day", "time", "text", "effective", "funds"])
    return m.sort_values(["day", "time"]).drop_duplicates(["day", "text"]).reset_index(drop=True)


def _events(case: Case, market: str, settings: Settings) -> pd.DataFrame:
    e = pd.read_parquet(settings.path("curated") / "operational_event.parquet")
    ours = e["instrument_ids"].fillna("").map(lambda v: bool(set(v.split(";")) & set(case.funds)))
    m = event_markers(e[ours | e["related_incident_id"].fillna("").eq(case.id)], market)
    m = m[m["day"].between(case.days[0], case.days[-1])].reset_index(drop=True)
    m.index += 1
    return m


# ---------------------------------------------------------------- facts of one fund
def first_level(y: pd.DataFrame, level: int) -> pd.Timestamp | None:
    """First evening with this level (1 = WATCH, 2 = HIGH) or a higher one."""
    d = y.index[y["lev"] >= level]
    return d.min() if len(d) else None


def level_before(y: pd.DataFrame, start, days: pd.DatetimeIndex) -> int | None:
    """Highest level on the 5 trading evenings before `start`; None if there was no forecast on any of them."""
    i = days.searchsorted(pd.Timestamp(start))
    lev = y.loc[y.index.isin(days[max(i - SOON, 0) : i]), "lev"]
    return int(lev.max()) if len(lev) else None


def _fund(i: str, name: str, px, y, rev, e, days: pd.DatetimeIndex) -> Fund:
    one = [t[t["instrument_id"] == i].set_index("date").sort_index() for t in (px, y, rev)]
    e = e[(e["instrument_id"] == i) & (e["onset"] <= days[-1]) & (e["end"] >= days[0])].sort_values("onset")
    starts = [d for d in e["onset"] if d > days[0]]
    gap = one[0]["dev_bps"].fillna(one[0]["prem_bps"]).abs()
    return Fund(i, name, *one, e, starts, [level_before(one[1], s, days) for s in starts], first_level(one[1], 1),
                first_level(one[1], 2), gap.idxmax(), bool(one[0]["s_bps"].notna().any()))  # fmt: skip


def _size(f: Fund) -> float:
    return f.px["dev_bps"].fillna(f.px["prem_bps"]).abs().max()


def main_funds(funds: list[Fund], mirae: set[str]) -> list[Fund]:
    """The most traded fund (median of price x volume in the window) and one more: a Mirae fund with a breakdown, else the
    fund with the largest gap, those with a breakdown first."""

    def traded(f: Fund) -> float:
        v = (f.px["close"] * f.px["volume"]).median()
        return v if np.isfinite(v) else 0.0

    order = sorted(funds, key=traded, reverse=True)
    rest = sorted(order[1:], key=lambda f: (bool(f.starts), f.id in mirae and bool(f.starts), _size(f)))
    return order[:1] + rest[-1:]


# ---------------------------------------------------------------- words
def _d(x) -> str:
    return f"{pd.Timestamp(x):%d %b %Y}"


def _count(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def _chance(p: float) -> str:
    return f"{100 * p:.1f}%"


def _distance(d, ref, days: pd.DatetimeIndex) -> str:
    n = days.searchsorted(ref) - days.searchsorted(d)
    return "the same day" if n == 0 else f"{_count(abs(n), 'trading day')} {'before' if n > 0 else 'after'}"


def _gap(f: Fund, day) -> str:
    r = f.px.loc[day]
    own = f"{abs(r['prem_bps']) / 100:.1f}% {'above' if r['prem_bps'] > 0 else 'below'} NAV"
    if pd.isna(r["dev_bps"]):
        return own
    return f"{own}, which is {abs(r['dev_bps']) / 100:.1f}% {'dearer' if r['dev_bps'] > 0 else 'cheaper'} than usual"


def _what(case: Case, funds: list[Fund], need: int) -> str:
    began = [(s, f) for f in funds for s in f.starts]
    already = [f for f in funds if (f.eps["onset"] <= case.days[0]).any()]
    say = ""
    if len(funds) == 1:
        f = funds[0]
        if began:
            e = f.eps[f.eps["onset"] > case.days[0]].iloc[0]
            over = (
                "and was still running when the data end"
                if e["runs_on"]
                else f"and lasted until {_d(e['end'])}"
            )
            more = (
                f" {_count(len(began) - 1, 'more breakdown')} followed in this window." if began[1:] else ""
            )
            say = f"{f.name}: a lasting breakdown between price and NAV began on {_d(began[0][0])} {over}.{more}"
        elif not f.judged:
            say = f"{f.name}: the rules could not decide whether this was a lasting breakdown, because the fund had too little history (they need {need} days with price and NAV)."
        elif not already:
            say = f"{f.name}: no lasting breakdown between price and NAV by our definition (at least 2% and far outside the usual range, for 3 days or more)."
        say += f" The largest gap was on {_d(f.peak)}: the price was {_gap(f, f.peak)}."
    else:
        hit = len({f.id for _, f in began})
        if began:
            s, f = min(began, key=lambda b: b[0])
            say = f"{hit} of {len(funds)} funds with data had a lasting breakdown between price and NAV that began in this window ({len(began)} in all). The first began on {_d(s)} ({f.name})."
        else:
            say = (
                f"None of the {len(funds)} funds with data had a lasting breakdown that began in this window."
            )
        f = max(funds, key=_size)
        say += f" The largest gap was in {f.name} on {_d(f.peak)}: the price was {_gap(f, f.peak)}."
    if already:
        say += f" Already in a breakdown when the window opens: {', '.join(f.name for f in already)}."
    return say.strip()


def _when(case: Case, f: Fund, several: bool, first_day, need: int) -> str:
    ref, what = (f.starts[0], "its breakdown began") if f.starts else (case.onset, "the start of the incident" if case.linked else "the start")  # fmt: skip
    who = f"{f.name} (the most traded fund)" if several else f.name
    if f.y.empty:
        why = (
            f"The fund had too little history (the rules need {need} days with price and NAV)."
            if not f.judged
            else ""
        )
        if first_day is not None and first_day > case.days[-1]:
            why = f"The stored forecasts begin only on {_d(first_day)}."
        return f"{who}: the system had no breakdown forecast on any day of this window. {why}".strip()
    parts = []
    for d, name in ((f.watch, "WATCH or higher"), (f.high, "HIGH")):
        if d is None:
            parts.append(f"{name} was never shown")
        else:
            on = ", on the first evening with a forecast in this window, so it may have begun earlier" if d == f.y.index[0] else ""  # fmt: skip
            parts.append(f"{name} was first shown on {_d(d)} ({_distance(d, ref, case.days)} {what}{on})".replace("the same day its", "the day its").replace("the same day the", "the day of the"))  # fmt: skip
        if name.startswith("WATCH") and d is None:
            parts = ["neither WATCH nor HIGH was ever shown"]
            break
    return f"{who}: {'; '.join(parts)}."


def _said_before(case: Case, f: Fund, thr: tuple[float, float]) -> str:
    ref = f.starts[0] if f.starts else case.onset
    x = f.y[f.y.index < ref]
    what = f"the breakdown of {f.name} began" if f.starts else "the incident began"
    if x.empty:
        return f"Before {what} there was no forecast for this fund in this window."
    r, d = x.iloc[-1], x.index[-1]
    return (
        f"On the last evening with a forecast before {what} ({_d(d)}, {_distance(d, ref, case.days)}) the system said: "
        f"level {LEVELS[r['lev']]}, chance of a breakdown within 5 days {_chance(r['p_h5'])} (WATCH begins at "
        f"{thr[0]:.1%}, HIGH at {thr[1]:.1%})."
    )


def _verdict(funds: list[Fund]) -> str:
    w = [x for f in funds for x in f.warned]
    y = pd.concat([f.y for f in funds])
    if y.empty:
        return "Was it right? It cannot be judged: there was no breakdown forecast."
    alarm = y[y["lev"] >= 1]
    known = alarm["y"].dropna()
    say = []
    if w:
        yes, no, none = sum(bool(x) for x in w), sum(x == 0 for x in w), sum(x is None for x in w)
        if len(w) == 1:
            say.append(
                "Yes, there was a warning: WATCH or HIGH was on during the 5 evenings before the breakdown." if yes
                else "No, the breakdown came without a warning: the level was normal on the 5 evenings before it." if no
                else "It cannot be judged: there was no forecast on the 5 evenings before the breakdown."
            )  # fmt: skip
        else:
            say.append(f"Of the {len(w)} breakdowns, {yes} had WATCH or HIGH on at least one of the 5 evenings before, {no} came without a warning"
                       + (f", and {none} had no forecast on those evenings." if none else "."))  # fmt: skip
    if len(known):
        hits = int(known.sum())
        say.append(f"WATCH or HIGH was shown on {_count(len(known), 'evening')}{' (all funds together)' if len(funds) > 1 else ''}; a breakdown began within 5 days after {hits or 'none'} of them.")  # fmt: skip
    elif not w:
        say.append("No warning and no breakdown.")
    return "Was it right? " + " ".join(say)


def _closing(funds: list[Fund]) -> str:
    r = pd.concat([f.rev for f in funds])
    r = r[r["y"].notna()]
    if r.empty:
        return "Gap forecast: none with a known result in this window."
    said, was = r["p_h5"].mean(), r["y"].mean()
    fit = "about right" if abs(said - was) <= 0.1 else "too hopeful" if said > was else "too cautious"
    few = " These are few cases." if len(r) < 20 else ""
    return (
        f"Gap forecast: on {_count(len(r), 'day')} with an unusual gap{' (all funds together)' if len(funds) > 1 else ''} it gave "
        f"on average a {said:.0%} chance that half of the gap closes within 5 days. That happened on {int(r['y'].sum())} of them "
        f"({was:.0%}), so the forecast was {fit}.{few}"
    )


def _fund_table(case: Case, funds: list[Fund], missing: list[str], mirae: set[str]) -> list[str]:
    out = ["| Fund | First WATCH or higher | First HIGH | Breakdown began | First WATCH came | Highest level on the 5 evenings before | Largest gap to NAV | Day |",
           "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for f in funds:
        none = "no forecast" if f.y.empty else "-"
        s = f.starts[0] if f.starts else None
        began = _d(s) + (f" (+{len(f.starts) - 1} more)" if f.starts[1:] else "") if s else "none"
        if s is None and len(f.eps):
            began = "already running"
        elif s is None and not f.judged:
            began = "cannot tell, too little history"
        lead = _distance(f.watch, s, case.days) if s and f.watch else "-"
        lev = "-" if not s else "no forecast" if f.warned[0] is None else LEVELS[f.warned[0]]
        out.append(f"| {f.name}{' (Mirae)' if f.id in mirae else ''} | {_d(f.watch) if f.watch else none} | {_d(f.high) if f.high else none} | {began} | {lead} | {lev} "
                   f"| {f.px.loc[f.peak, 'prem_bps'] / 100:+.1f}% | {_d(f.peak)} |")  # fmt: skip
    if missing:
        out += ["", f"No price and NAV in this window: {', '.join(missing)}."]
    return out


def pick_days(days: pd.DatetimeIndex, onset, keep: list, n: int = MAX_ROWS) -> pd.DatetimeIndex:
    """All days up to 10 trading days after the onset, the days in `keep`, and an even choice of the others."""
    if len(days) <= n:
        return days
    i = days.searchsorted(pd.Timestamp(onset))
    must = set(range(min(i + 11, len(days)))) | {
        j for j in days.get_indexer(pd.DatetimeIndex(keep)) if j >= 0
    }
    rest = [j for j in range(len(days)) if j not in must]
    room = max(n - len(must), 0)
    must |= {rest[j] for j in np.linspace(0, len(rest) - 1, min(room, len(rest))).round().astype(int)}
    return days[sorted(must)]


def _underlying(settings: Settings, fund: str) -> str | None:
    i = pd.read_parquet(
        settings.path("curated") / "instrument.parquet", columns=["instrument_id", "group", "underlying"]
    )
    i = i[i["instrument_id"] == fund]
    if i.empty:
        return None
    g, u = i.iloc[0]["group"], str(i.iloc[0]["underlying"]).lower()
    if g in ("IN_GOLD", "IN_SILVER"):
        return f"mcx_{g[3:].lower()}"
    if g == "US_COMM_PHYS":
        return next((f"comex_{m}" for m in ("gold", "silver") if f"physical {m}" in u), None)
    return {"US:USO": "nymex_wti", "US:UNG": "nymex_natgas"}.get(fund)


def _day_table(case: Case, f: Fund, ev: pd.DataFrame, market: str, settings: Settings) -> list[str]:
    lo, hi = case.days[0], case.days[-1]
    und = _underlying(settings, f.id)
    x = f.px.copy()
    head = ["Date", f"Close ({UNIT[market]})", f"NAV ({UNIT[market]})", "Gap to NAV, %", "Chance of a breakdown in 1 / 3 / 5 days, %", "Level",
            "Chance the gap closes in 1 / 3 / 5 days, %", "Cause (a hint)"]  # fmt: skip
    if und and und.startswith("mcx"):
        w = _read(settings.path("derived") / "waterfall" / "waterfall_daily.parquet", "date", lo, hi, ["date", *CHAIN], instrument_id=[f.id])  # fmt: skip
        x = x.join(w.set_index("date"))
        head += ["Import cost to Indian spot, %", "Spot to NAV, %", "NAV to price, %"]
    if und:
        b = _read(settings.path("derived") / "basis" / "basis_daily.parquet", "date", lo, hi, ["date", "mispr_bps", "carry_spr"], underlying=[und])  # fmt: skip
        x = x.join(b.set_index("date"))
        head += ["Future against fair value, %", "Interest rate in the future minus T-bill rate, % a year"]
    note: dict = {}

    def add(day, text):
        i = case.days.searchsorted(pd.Timestamp(day))
        i = x.index.searchsorted(case.days[min(i, len(case.days) - 1)])
        if i < len(x):
            note.setdefault(x.index[i], []).append(text)

    if case.linked:
        add(case.onset, "incident starts")
    for r in f.eps.itertuples():
        if r.onset >= lo:
            add(r.onset, "breakdown begins")
        if r.end <= hi and not r.runs_on:
            add(r.end, "breakdown ends")
    add(f.peak, "largest gap")
    for k, r in ev.iterrows():
        add(r["day"], f"event {k} known")
    if f.high is not None:
        add(f.high, "first HIGH")
    rows = pick_days(x.index, case.onset, list(note))
    from esw.explain.reasons import templates

    tags, out = (
        templates()["tags"],
        ["| " + " | ".join([*head, "Note"]) + " |", "|" + "---|" * (len(head) + 1)],
    )

    def num(v, k=100.0, s="+.2f"):
        return "-" if pd.isna(v) else f"{v / k:{s}}"

    def three(t, d):
        return " / ".join(f"{100 * v:.1f}" for v in t.loc[d, ["p_h1", "p_h3", "p_h5"]]) if d in t.index else "-"  # fmt: skip

    for d in rows:
        r = x.loc[d]
        t = next((q.loc[d, "tag"] for q in (f.y, f.rev) if d in q.index), None)
        lev = LEVELS[f.y.loc[d, "lev"]] if d in f.y.index else "-"
        cells = [f"{d:%d %b %y}", num(r["close"], 1, ",.2f"), num(r["nav"], 1, ",.2f"), num(r["prem_bps"]), three(f.y, d), lev,
                 three(f.rev, d), tags.get(t, "-") if t != "NONE" else "none stands out"]  # fmt: skip
        cells += [num(r[c]) for c in (*CHAIN, "mispr_bps") if c in x] + (
            [num(r["carry_spr"], 1)] if und else []
        )
        n = note.get(d, []) + (["price locked at its limit"] if r["lock_class"] == "confirmed_locked" else [] if r["valid"] else ["price or NAV not usable"])  # fmt: skip
        out.append("| " + " | ".join([*cells, "; ".join(n)]) + " |")
    if len(rows) < len(x):
        out += ["", f"{len(rows)} of {len(x)} days are shown: all days up to 10 trading days after the start, days with a note, and an even choice of the later ones."]  # fmt: skip
    return out


def _quote(text: str) -> list[str]:
    out, was = [], False
    for t in text.split("\n"):
        bullet = t.startswith("- ")
        if out and not (bullet and was):
            out.append(">")
        out.append(f"> {t}")
        was = bullet
    return out


def _texts(case: Case, f: Fund, chain: pd.DataFrame) -> list[str]:
    ref = f.starts[0] if f.starts else case.onset
    i = f.px.index.searchsorted(ref)
    what = "breakdown began" if f.starts else "incident began" if case.linked else "start"
    picks: dict = {}
    if i:
        picks.setdefault(f.px.index[i - 1], []).append(f"the evening before the {what}")
    if f.high is not None:
        picks.setdefault(f.high, []).append("the first evening with HIGH")
    picks.setdefault(f.peak, []).append("the day of the largest gap")
    out = []
    for d in sorted(picks):
        out += ["", f"**{f.name}, {_d(d)}: {' and '.join(picks[d])}**", ""]
        texts = []
        for t in (f.y, f.rev):
            if d in t.index:
                r = t.loc[d]
                texts.append(
                    full_text(SimpleNamespace(**{k: None if pd.isna(v) else v for k, v in r.items()}))
                )
        if d not in f.y.index:
            texts.insert(0, "No breakdown forecast on this day.")
        w = chain[(chain["instrument_id"] == f.id) & (chain["date"] == d)]
        texts += [str(v) for v in w["text"].dropna()]
        for k, t in enumerate(texts):
            out += (["", "<!-- -->", ""] if k else []) + _quote(t)
    if f.high is None and len(f.y):
        out += [
            "",
            f"{f.name}: HIGH was never shown in this window, so there is no text for a first HIGH evening.",
        ]
    return out


# ---------------------------------------------------------------- figure
def _figure(case: Case, funds: list[Fund], ev: pd.DataFrame, market: str, thr, path: Path) -> None:
    plt = pyplot()
    from matplotlib.dates import AutoDateLocator, DateFormatter
    from matplotlib.ticker import FuncFormatter

    n = len(funds)
    fig, axes = plt.subplots(3, n, figsize=(11 if n == 1 else 17, 9.5), sharex=True, squeeze=False, height_ratios=(1.1, 1.2, 1.2))  # fmt: skip
    for (a, b, c), f in zip(axes.T, funds, strict=True):
        x, y, r = f.px, f.y.reindex(f.px.index), f.rev.reindex(f.px.index)
        a.plot(x.index, x["close"], color=SERIES[0], label="Price")
        a.plot(x.index, x["nav"], color=SERIES[1], lw=1.5, label="NAV")
        a.set_title(f"{f.name}: price and NAV", pad=20)
        a.set_ylabel(UNIT[market])
        b.fill_between(
            x.index, x["band_lo_bps"] / 100, x["band_hi_bps"] / 100, color=GRID, label="Usual range", lw=0
        )
        b.plot(x.index, x["b_bps"] / 100, color=NEUTRAL, lw=1.2, ls="--", label="Usual level")
        b.plot(
            x.index, x["prem_bps"] / 100, color=SERIES[0], marker="o", ms=2.5, label="Gap of the price to NAV"
        )
        b.axhline(0, color=AXIS, lw=0.8)
        b.set_title("Gap to NAV (above 0 = the price is higher)")
        b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}%"))
        c.plot(y.index, y["p_h5"], color=SERIES[0], marker="o", ms=3, label="A lasting breakdown begins")
        c.plot(
            r.index,
            r["p_h5"],
            color=SERIES[2],
            marker="s",
            ms=4,
            ls="none",
            label="Half of the unusual gap closes",
        )
        for v, name in zip(thr, LEVELS[1:], strict=True):
            c.axhline(v, color=DOWN, lw=1, ls=":" if name == "WATCH" else "--", label=f"{name} from {v:.1%}")
        c.set_yscale("function", functions=(lambda v: np.sqrt(np.clip(v, 0, None)), np.square))
        c.set_ylim(0, 1.06)
        c.set_yticks([0, 0.01, 0.05, 0.15, 0.3, 0.5, 0.75, 1])
        c.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0%}"))
        c.set_title("Forecast chances within 5 trading days (scale stretched near 0)")
        if y["p_h5"].isna().all() and r["p_h5"].isna().all():
            c.text(0.5, 0.6, "No forecasts in this window", transform=c.transAxes, ha="center", color=MUTED)
        for ax in (a, b, c):
            for j, e in enumerate(f.eps.itertuples()):
                ax.axvspan(max(e.onset, case.days[0]), min(e.end, case.days[-1]), color=DOWN, alpha=0.09, lw=0,
                           label="Lasting breakdown (known afterwards)" if j == 0 else None)  # fmt: skip
            for d in ev["day"].unique():
                ax.axvline(d, color=INK, lw=1, ls=(0, (4, 3)))
        for d, g in ev.groupby("day"):
            a.annotate(",".join(map(str, g.index)), (d, 1.02), xycoords=("data", "axes fraction"), ha="center",
                       fontsize=8.5, fontweight="bold")  # fmt: skip
        loc = AutoDateLocator(minticks=4, maxticks=7)
        c.xaxis.set_major_locator(loc)
        c.xaxis.set_major_formatter(DateFormatter("%d %b %y"))
        pad = pd.Timedelta(days=1)
        c.set_xlim(case.days[0] - pad, case.days[-1] + pad)
    for row in axes:  # one legend per row, right of the panels
        found = {k: h for ax in row for h, k in zip(*ax.get_legend_handles_labels(), strict=True)}
        row[-1].legend(
            found.values(), found.keys(), fontsize=8.5, loc="upper left", bbox_to_anchor=(1.0, 1.0)
        )
    save(fig, path)


# ---------------------------------------------------------------- the file
def _load(case: Case, market: str, settings: Settings, run_dirs: list[Path], e: pd.DataFrame, thr) -> tuple[list[Fund], list[str]]:  # fmt: skip
    lo, hi, names = case.days[0], case.days[-1], fund_names(settings)
    cols = ["instrument_id", "date", "close", "volume", "nav", "valid", "lock_class", "prem_bps", "b_bps", "s_bps", "dev_bps", "band_lo_bps", "band_hi_bps"]  # fmt: skip
    px = _read(settings.path("derived") / "pricing" / "pricing_panel.parquet", "date", lo, hi, cols, instrument_id=case.funds)  # fmt: skip
    usable = px[px["prem_bps"].notna()].groupby("instrument_id")["date"].max()
    ids = [i for i in case.funds if i in usable.index and usable[i] >= case.onset]
    missing = [names.get(i, i) for i in case.funds if i not in ids]
    if not ids:
        raise NoData(
            f"none of its funds has a price and a NAV between {_d(case.onset)} and {_d(hi)}: {', '.join(missing)}"
        )
    y = _explained(run_dirs, f"y_{market}_all", ids, lo, hi)
    y["lev"] = levels(y["p_h5"].to_numpy(float), *thr)
    rev = pd.concat([_explained(run_dirs, f"rev_{market}_{t}", ids, lo, hi) for t in ("core", "other")])
    return [_fund(i, names.get(i, i), px, y, rev, e, case.days) for i in ids], missing


def _write(
    case: Case, market: str, settings: Settings, run_dirs: list[Path], out_dir: Path, e: pd.DataFrame
) -> Path:
    v = settings.params_v2
    thr = (v.THR_WATCH[market][5], v.THR_HIGH[market][5])
    funds, missing = _load(case, market, settings, run_dirs, e, thr)
    inst = pd.read_parquet(
        settings.path("curated") / "instrument.parquet", columns=["instrument_id", "is_mirae"]
    )
    mirae = set(inst.loc[inst["is_mirae"].fillna(False).astype(bool), "instrument_id"])
    shown = main_funds(funds, mirae)
    ev, several = _events(case, market, settings), len(funds) > 1
    first_day, need = _first_day(run_dirs, f"y_{market}_all"), settings.params.SCALE_MIN
    stem = re.sub(r"[^A-Za-z0-9-]+", "-", case.id)
    out_dir = Path(out_dir)
    _figure(case, shown, ev, market, thr, out_dir / f"{stem}.png")

    lines = [_what(case, funds, need), _when(case, shown[0], several, first_day, need), _said_before(case, shown[0], thr), _verdict(funds), _closing(funds)]  # fmt: skip
    if shown[0].y.empty:
        del lines[2]
    notes = [case.cut] if case.cut else []
    suspect = [f.name for f in funds if f.eps["timing_suspect"].astype(bool).any()]
    if suspect:
        notes.append(f"Caution for {', '.join(suspect)}: in at least one breakdown most of the gap disappears against the NAV of the next day, so it may come from the time difference between price and NAV.")  # fmt: skip
    notes.append(
        "A day has no breakdown forecast (shown as \"-\") while a breakdown is running, in the 5 days after it, when price or NAV is missing on the day or on the days needed to check the outcome, or when the fund has too little history. "
        "That a breakdown is running is certain only after its third day, so in live use a forecast would still have been shown on its first days."
    )  # fmt: skip
    out = [f"# Replay: {case.name}", "", DISCLAIMER, "",
           f"{'Incident' if case.linked else 'Breakdown outside the incident list'} `{case.id}`, start {_d(case.onset)}. Days shown: {_d(case.days[0])} to {_d(case.days[-1])}. "
           "Forecasts are those made each evening after the close, with the information of that evening.", "",
           "## In short", "", *[f"- {t}" for t in lines], "", "Notes:", "", *[f"- {t}" for t in notes]]  # fmt: skip
    if several:
        out += ["", "## All funds", "", *_fund_table(case, funds, missing, mirae), "",
                f"The figure and the day table show {' and '.join(f.name for f in shown)}: the most traded fund, and next to it a Mirae fund with a breakdown or, if there is none, the fund with the largest gap (funds with a breakdown first). This choice was made knowing what happened; the table above has every fund."]  # fmt: skip
    elif missing:
        out += ["", f"No price and NAV in this window: {', '.join(missing)}."]
    out += ["", "## Figure", "", f"![{case.name}]({stem}.png)", "",
            "Red area: the lasting breakdown, which was known only afterwards. Dashed vertical lines: events, on the day they became known; the numbers are in the next table."]  # fmt: skip
    out += ["", "## Events", ""]
    if len(ev):
        names = fund_names(settings)
        out += [
            "| No. | Became known | Local time | Event | In force from | Funds |",
            "|---|---|---|---|---|---|",
        ]
        for k, r in ev.iterrows():
            who = ", ".join(names.get(i, i) for i in str(r["funds"]).split(";"))
            out.append(
                f"| {k} | {_d(r['day'])} | {r['time']} | {r['text']} | {r['effective'] or '-'} | {who} |"
            )
    else:
        out.append("No operational event of these funds became known in this window.")
    for f in shown:
        out += ["", f"## Day by day: {f.name}", "", *_day_table(case, f, ev, market, settings)]
    ids = [f.id for f in shown]
    chain = pd.DataFrame(columns=["instrument_id", "date", "text"])
    if market == "IN":
        chain = _explained(run_dirs, "waterfall", ids, case.days[0], case.days[-1])
    out += ["", "## What the system said, in full"]
    for f in shown:
        out += _texts(case, f, chain)
    text = "\n".join([*out, "", DISCLAIMER, ""])
    assert_output_ok(text)
    path = out_dir / f"{stem}.md"
    path.write_text(text, encoding="utf-8")
    return path


def write_replay(
    incident_id_or_episode: str, market: str, settings: Settings, run_dirs: list[Path], out_dir: Path
) -> Path:
    """`<out_dir>/<id>.md` and `.png` for a listed incident or an `episode_id`. Raises `NoData` with the reason if there is
    nothing to show."""
    e = _episodes(settings, market)
    case = _case(incident_id_or_episode, market, settings, e)
    return _write(case, market, settings, run_dirs, out_dir, e)


def write_all(
    market: str, settings: Settings, run_dirs: list[Path], start, end, out_dir: Path, n: int = 3
) -> pd.DataFrame:
    """One replay per listed incident of the period and for the `n` largest other breakdowns. Table: id, file, reason."""
    c = pd.read_csv(settings.path("reference") / "incidents.csv")
    on = pd.to_datetime(c["approx_onset"])
    c = c[c["market"].eq(market) & c["include_in_validation"].eq("y") & on.between(pd.Timestamp(start), pd.Timestamp(end))]  # fmt: skip
    ids = [*c["incident_id"], *largest_unlinked(settings, market, start, n, end)["episode_id"]]
    rows = []
    for i in ids:
        try:
            rows.append(
                {"id": i, "file": str(write_replay(i, market, settings, run_dirs, out_dir)), "reason": ""}
            )
        except NoData as x:
            rows.append({"id": i, "file": None, "reason": str(x)})
    return pd.DataFrame(rows, columns=["id", "file", "reason"])
