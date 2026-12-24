"""The daily brief: one page (HTML and Markdown), the signal sheet with reasons and records, and a table for desks (CSV).

    outputs/briefs/brief_IN_<day>.html, .md      one page
    outputs/briefs/sheet_IN_<day>.html           points card, reasons, record, past case and risk of every signal
    outputs/signals/signals_IN_<day>.csv         the same signals as a table

Every figure comes from `esw.brief.evening`; the templates hold words only."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

from esw.brief import dates, look
from esw.brief import evening as ev
from esw.config import Settings, get_settings
from esw.explain.reasons import percent
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.value import price_chain as ch

HERE = Path(__file__).with_name("templates")
FULL_CARDS = (
    2  # full cards of other funds in the signal sheet; the rest in one table (everything is in the CSV)
)
CALL_ROWS = 5  # more than this go to the signal sheet, so that the brief stays on one page
MARKET = "IN"


@lru_cache(1)
def _env() -> Environment:
    e = Environment(loader=FileSystemLoader(HERE), autoescape=True, undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)  # fmt: skip
    e.globals |= {
        "d": ev.date, "up": ev._upper, "dearer": ev.dearer, "pct": ev.pct, "rs": ev.rupees, "percent": percent, "sign": _sign, "links": list(ch.NAMES), "rounded": ev.rounded,
        "chip": lambda *a: Markup(look.chip(*a)), "meter": lambda *a: Markup(look.meter_svg(*a)), "share": lambda v: "n/a" if not np.isfinite(v) else f"{100 if v >= 1 else min(round(100 * v), 99)}%",
        "price": price_line, "risk": lambda r: Markup(risk_text(r, True)), "against": against, "chance": lambda c: percent(c["chance"][2]) if c["chance"] else "n/a",
        "pc": ev.signed, "isnan": lambda v: not np.isfinite(v), "past": past_text, "disclaimer": DISCLAIMER, "points": lambda x: f"{x:+.0f}" if abs(x) >= 0.5 else "0",
    }  # fmt: skip
    return e


def _sign(x: float) -> str:
    """One decimal with its sign; nothing smaller than 0.05 is shown as a move."""
    return "0.0" if abs(x) < 0.05 else f"{x:+.1f}"


def level_of(r) -> str:
    return "RUNNING" if r["running"] is True or r["running"] == 1 else str(r["level_5"])


def risk_text(r, chips: bool = False) -> str:
    if not isinstance(r["level_5"], str):
        return "not enough data"
    if level_of(r) == "RUNNING":
        return (look.chip("RUNNING", "running already") if chips else "running already") + "."
    word = look.chip(r["level_5"]) if chips else r["level_5"]
    return f"{word}, {percent(r['p_5'])}."


def past_text(m: dict) -> str:
    """How often a warning of this level was followed by a breakdown in funds of the same metal, up to this evening."""
    r, p = m["row"], m["past"]
    if not p or p["n"] < 20:
        return ""
    share = lambda k: f"{100 * p[k + 'hits'] / p[k + 'n']:.0f}%"  # noqa: E731
    late = f", in the last three years {share('late_')}" if p["late_n"] >= 20 else ""
    return f"After earlier {r['level_5']} evenings of {r['metal']} ETFs one followed in {share('')} of {p['n']:,} cases{late}."  # fmt: skip


def against(m: dict) -> str:
    """`against`: rupees of metal that Rs 1 lakh buys more in Mirae's fund."""
    if not np.isfinite(m["against"]):
        return f"No comparison with {m['rival']} for this evening."

    def word(v):
        x = round(v, -1)
        return "as much" if x == 0 else f"Rs {abs(x):,.0f} {'more' if x > 0 else 'less'}"

    x, u = word(m["against"]), m["usual_against"]
    typical = f" (typical day: {word(u)})" if np.isfinite(u) else ""
    return f"Rs 1 lakh buys {x} metal {'as in' if x == 'as much' else 'than in'} {m['rival']}{typical}."


def price_line(r) -> str:
    if not np.isfinite(r["nav"]):
        return f"Price Rs {r['close']:.2f}. No NAV for this evening, so no premium."
    return f"Price Rs {r['close']:.2f}, NAV Rs {r['nav']:.2f}: {ev.signed(r['prem_bps'])}, usual {ev.signed(r['b_bps'])}."


def duty_note(day: pd.Timestamp, settings: Settings) -> str:
    x = dates.duty_changes(settings)
    x = x[x["from"] <= day]
    return f"Import duty on gold changed {len(x)} times since 2012, {int((~x['budget']).sum())} of them without a Budget. No price shows that in advance."  # fmt: skip


def overseas_text(e: dict) -> str:
    out = []
    for r in e["overseas"]:
        if not np.isfinite(r["prem_bps"]):
            out.append(f"{r['fund']} no NAV for this evening")
        else:
            out.append(f"{r['fund']} {ev.signed(r['prem_bps'], 0)} to NAV (usual {ev.signed(r['b_bps'], 0)})")
    return ", ".join(out)


def history(d: dict, fund_id: str, day: pd.Timestamp, n: int = 60) -> pd.DataFrame:
    x = d["funds"]
    x = x[x["instrument_id"].eq(fund_id) & x["date"].le(day) & x["prem_bps"].notna()].sort_values("date")
    return x.tail(n)


def with_points(cards: list[dict], settings: Settings) -> list[dict]:
    """Adds the full points card to every premium call."""
    from esw.models.train import read_configs

    c = read_configs(settings)["rev_IN_core"]
    return [x | {"points": ev.points_table(x["row"], c)} if "row" in x else x for x in cards]


def watch_list(d: dict, e: dict) -> list[dict]:
    f = e["funds"]
    f = f[f["level_5"].isin(["WATCH", "HIGH"])].sort_values("p_5", ascending=False)
    r = d["risk"][d["risk"]["date"].eq(e["day"])].set_index("instrument_id")
    return [{"fund": x["fund"], "level": level_of(x), "p_1": x["p_1"], "p_3": x["p_3"], "p_5": x["p_5"], "reason": r.at[x["instrument_id"], "reason_1"]} for _, x in f.iterrows()]  # fmt: skip


def live_note(settings: Settings) -> str:
    """How many evenings the live log holds that were written before the outcome."""
    from esw.brief.scorecard import on_time_evenings

    n = on_time_evenings(settings)
    return f" ({ev._plural(n, 'evening')} so far)"


# ---------------------------------------------------------------- the texts
def lines_of(e: dict) -> float:
    """About how many lines the changing parts of the brief take: headline, notes, dear funds, actions, long rows of Mirae's box."""
    calls = sum(c["kind"] == "premium_call" for c in e["signals"])
    n = (
        np.ceil(len(e["headline"]) / 105) * 1.4
        + 1.5 * bool(e["before_rules"])
        + sum(np.ceil(len(w) / 118) for _, w in e["todo"])
    )
    n += min(calls, CALL_ROWS) + 2 * bool(calls) + (calls > CALL_ROWS)
    n += max(
        (np.ceil(len(against(m) + past_text(m)) / 42) + 2 * bool(m["row"]["call"]) for m in e["mirae"]),
        default=0,
    )
    if e["afternoon"]:
        n += 1.5 + np.ceil(len(" ".join(e["afternoon"])) / 125)
    return float(n + len(e["dates"]) / 2)


def size_class(e: dict) -> str:
    """Print size of the brief, so that it stays on one page (tested on the fullest evenings since 2024)."""
    n = lines_of(e)
    if e["afternoon"] and n > 29:
        return "packed"
    return "" if n <= 13 else "busy" if n <= 17 else "full" if n <= 23 else "crowded"


def brief_html(d: dict, e: dict, settings: Settings) -> str:
    env = _env()
    strip = {m: Markup(look.strip_svg(e["funds"][e["funds"]["metal"].eq(m)], ev.OWN[m])) for m in ev.METALS}
    band = {m["row"]["fund"]: Markup(look.band_svg(history(d, m["row"]["instrument_id"], e["day"]), 170, 80)) for m in e["mirae"]}  # fmt: skip
    return env.get_template("brief.html.j2").render(
        e=e, size=size_class(e), css=Markup((HERE / "base.css").read_text(encoding="utf-8")), strip=strip, band=band, calls=[c for c in e["signals"] if c["kind"] == "premium_call"],
        rows=CALL_ROWS, duty_note=duty_note(e["day"], settings), overseas=overseas_text(e), live=live_note(settings),
    )  # fmt: skip


def sheet_html(d: dict, e: dict, settings: Settings) -> str:
    first = [c for c in e["signals"] if c["mirae"] or c["kind"] == "market_alarm"]
    others = [c for c in e["signals"] if c not in first]
    show = others[:FULL_CARDS] if len(others) > FULL_CARDS + 1 else others
    cards = with_points([*first, *show], settings) + ([e["gold"]] if e["gold"] else [])
    note = "Most warnings are not followed by a breakdown. For gold ETFs the chances have been far too high: read them as a sign of a restless market, not as a forecast."
    return _env().get_template("sheet.html.j2").render(
        e=e, css=Markup((HERE / "base.css").read_text(encoding="utf-8")), cards=cards, rest=[c for c in others if c not in show], watch=watch_list(d, e), watch_note=note
    )  # fmt: skip


def brief_md(e: dict, settings: Settings) -> str:
    """The same page as text, for the phone and for the log."""
    s = lambda t: t.replace("*", "\\*")  # noqa: E731
    rows = [f"# Gold and silver ETFs in India, {ev.date(e['day'])}", "", f"**{e['headline']}**", ""]
    if e["before_rules"]:
        rows += ["*Drawn up afterwards, from what was known on that evening. The rules marked \\* were written down on 23 Dec 2026.*", ""]  # fmt: skip
    rows += ["| Mirae | Price, NAV | Against usual | Expected to go in 1, 3, 5 days | Lasting breakdown within 5 days |", "|---|---|---|---|---|"]  # fmt: skip
    for m in e["mirae"]:
        r = m["row"]
        gone = (
            " / ".join(f"{r[f'said_{h}'] / 100:.1f}" for h in (1, 3, 5)) + " points"
            if r["call"]
            else "no call"
        )
        rows.append(f"| **{r['fund']}** | {price_line(r)} | {ev.dearer(r['gap_bps'])} | {gone} | {risk_text(r)} {past_text(m)} |")  # fmt: skip
    rows += ["", " ".join(f"{m['row']['fund']}: {against(m)}" for m in e["mirae"]), "", "| Market alarm\\* | State | Why |", "|---|---|---|"]  # fmt: skip
    rows += [
        f"| {k.capitalize()} | {x['stage']} | {' '.join(x['reasons'])} |" for k, x in e["stage"].items() if x
    ]
    calls = [c for c in e["signals"] if c["kind"] == "premium_call"]
    if calls:
        rows += ["", "| Unusually dear | Dearer than usual | More on metal worth Rs 1 lakh | Expected to go in 1, 3, 5 days, points |", "|---|---|---|---|"]  # fmt: skip
        rows += [f"| {c['fund']}{' (Mirae)' if c['mirae'] else ''} | {ev.pct(c['value'])} | {ev.rupees(c['value'])} | {' / '.join(f'{x / 100:.1f}' for x in c['said'])} |" for c in calls[:CALL_ROWS]]  # fmt: skip
        if len(calls) > CALL_ROWS:
            rows += ["", f"And {len(calls) - CALL_ROWS} more: see the signal sheet."]
    rows += ["", "**What to do**", ""] + [f"- **{who}:** {s(what)}" for who, what in e["todo"]]
    if e["afternoon"]:
        rows += ["", "**What the afternoon said, and what became of it**", ""] + [f"- {x}" for x in e["afternoon"]]  # fmt: skip
    rows += ["", "**Why the price moved**", ""] + [f"- {c['text']}" for c in e["chain"]]
    rows += [
        "",
        'World price: New York close of the evening before; later moves appear under "price in India".',
    ]
    if e["gold"]:
        rows += ["", f"**{e['gold']['title']}.** {e['gold']['text']}"]
    if len(e["dates"]):
        rows += ["", "**Coming dates:** " + ", ".join(f"{ev.date(x.date)} {x.name}{' (expected, not announced yet)' if x.status == 'expected' else ''}" for x in e["dates"].rename(columns={"name": "label"}).assign(name=lambda z: z["label"]).itertuples(index=False)) + ". " + duty_note(e["day"], settings)]  # fmt: skip
    if overseas_text(e):
        rows += ["", f"**Mirae's overseas ETFs** (watched, nothing forecast): {overseas_text(e)}."]
    t = e["record_text"]
    rows += ["", "| Record up to this evening | |", "|---|---|", f"| Premium calls | {t['calls']} Mirae's two funds: {t['mirae']} {e['last_call']} |", f"| Market alarm\\* | {t['alarm']} |", f"| Another gold ETF\\* | {t['other']} |"]  # fmt: skip
    rows += ["", f"\\* Rule found after 2024 to 2026 had been looked at; its proof is the live log since 23 Dec 2026{live_note(settings)}.", "", DISCLAIMER, ""]  # fmt: skip
    return "\n".join(rows)


SIGNAL_COLUMNS = [
    "asof", "for", "signal", "fund", "metal", "mirae", "state", "text", "value", "unit", "expected_gone_1d_bps", "expected_gone_3d_bps",
    "expected_gone_5d_bps", "horizon", "record", "reasons", "past_case", "risk", "rule_found_after_2024_2026", "disclaimer",
]  # fmt: skip


def signals_table(d: dict, e: dict) -> pd.DataFrame:
    """One line per signal for desks, with horizon, record, reasons and risk."""
    rows = []
    for c in [*e["signals"], *([e["gold"]] if e["gold"] else [])]:
        said = c["said"] or [np.nan] * 3
        rows.append(
            {
                "asof": f"{e['day']:%Y-%m-%d}", "for": f"{e['next']:%Y-%m-%d}", "signal": c["kind"], "fund": c["fund"], "metal": c["metal"], "mirae": c["mirae"], "state": c["level"],
                "text": f"{c['title']}. {c['text']} {c['care']}".strip(), "value": round(float(c["value"]), 1), "unit": "% of funds at HIGH" if c["kind"] == "market_alarm" else "bps",
                **{f"expected_gone_{h}d_bps": round(float(s), 1) if np.isfinite(s) else np.nan for h, s in zip((1, 3, 5), said, strict=True)},
                "horizon": c["horizon"], "record": c["record"], "reasons": " ".join(c["reasons"]), "past_case": c["case"], "risk": c["risk"],
                "rule_found_after_2024_2026": c["star"], "disclaimer": DISCLAIMER,
            }
        )  # fmt: skip
    for w in watch_list(d, e):
        rows.append({"asof": f"{e['day']:%Y-%m-%d}", "for": f"{e['next']:%Y-%m-%d}", "signal": "breakdown_level", "fund": w["fund"], "state": w["level"], "value": round(100 * w["p_5"], 1), "unit": "% chance within 5 days",
                     "text": f"{w['fund']}: {w['level']} for a lasting breakdown.", "horizon": "5 trading days", "reasons": w["reason"], "risk": "Most warnings are not followed by a breakdown.", "disclaimer": DISCLAIMER})  # fmt: skip
    return pd.DataFrame(rows).reindex(columns=SIGNAL_COLUMNS)


def write(d: dict, day=None, since=None, settings: Settings | None = None, folder: Path | None = None) -> dict[str, Path]:  # fmt: skip
    """Brief, signal sheet and signal table of one evening. Raises if a text breaks the wording rules."""
    settings = settings or get_settings()
    e = ev.evening(d, day, since, settings)
    briefs = folder or settings.path("outputs") / "briefs"
    signals = folder or settings.path("outputs") / "signals"
    texts = {"brief": (".html", brief_html(d, e, settings)), "text": (".md", brief_md(e, settings)), "sheet": (".html", sheet_html(d, e, settings))}  # fmt: skip
    out = {}
    for name, (ending, text) in texts.items():
        assert_output_ok(text)
        p = briefs / f"{'sheet' if name == 'sheet' else 'brief'}_{MARKET}_{e['day']:%Y-%m-%d}{ending}"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
        out[name] = p
    t = signals_table(d, e)
    assert_output_ok(" ".join(t["text"]) + " " + DISCLAIMER)
    p = signals / f"signals_{MARKET}_{e['day']:%Y-%m-%d}.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(p, index=False, encoding="utf-8", lineterminator="\n")
    return out | {"signals": p}
