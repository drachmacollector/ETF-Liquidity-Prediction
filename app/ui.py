"""Shared parts of the dashboard: data, the evening everything is shown for, and the building blocks of the pages."""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from esw.brief import added, desk, look, now, render
from esw.brief import evening as ev
from esw.config import get_settings
from esw.reporting.wording import DISCLAIMER
from esw.value import report

SHOW = {
    "2024-07-22": "22 Jul 2024: before the Budget",
    "2025-09-23": "23 Sep 2025: silver alarm on",
    "2025-10-08": "8 Oct 2025: silver breaks away",
    "2025-10-14": "14 Oct 2025: SILVERAG at HIGH",
    "2026-01-16": "16 Jan 2026: gold and silver warned",
    "2026-01-21": "21 Jan 2026: the gold rush",
    "2026-01-30": "30 Jan 2026: the crash",
    "2026-11-26": "26 Nov 2026: silver funds dear",
}
CSS = """
<style>
.block-container { max-width: 1160px; padding-top: 2.6rem; padding-bottom: 3rem; }
h1 { font-size: 1.9rem !important; letter-spacing: -.01em; padding-bottom: .2rem !important; }
h2 { font-size: 1.28rem !important; padding: 1.1rem 0 .2rem !important; }
h3 { font-size: 1.05rem !important; padding: .4rem 0 .1rem !important; }
.lead { font-size: 1.18rem !important; line-height: 1.45; font-weight: 600 !important; margin: .1rem 0 .8rem !important; }
.big { font-size: 1.6rem !important; font-weight: 700 !important; line-height: 1.2; margin: 0 0 .35rem !important; }
.who { font-weight: 700; }
.quiet { color: #666; font-size: .92rem !important; line-height: 1.45; }
.chip { white-space: nowrap; font-weight: 600; }
.mark { display: inline-block; min-width: 1.25em; height: 1.25em; line-height: 1.25em; border-radius: .65em; text-align: center; font-size: .82em; font-weight: 700; margin-right: .35em; }
.past { background: #fff6e0; padding: .55rem .8rem; border-radius: 6px; margin-bottom: .8rem; font-size: .95rem; }
.foot { border-top: 1px solid #d9d9d9; margin-top: 2rem; padding-top: .7rem; color: #666; font-size: .86rem; }
table.plain { border-collapse: collapse; width: 100%; font-size: .95rem; margin: .2rem 0 .6rem; }
table.plain th, table.plain td { border-left: 0 !important; border-right: 0 !important; border-top: 0 !important; }
table.plain thead:has(th:only-child:empty), table.plain thead.none { display: none; }
table.plain th { text-align: left; color: #666; font-weight: 600; border-bottom: 1px solid #c2c2c2; padding: .3rem .8rem .3rem 0; vertical-align: bottom; }
table.plain td { border-bottom: 1px solid #ececec; padding: .36rem .8rem .36rem 0; vertical-align: top; }
table.plain .n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
table.plain tr.own td { font-weight: 600; }
.stat { border-top: 2px solid #191919; padding-top: .45rem; margin-bottom: .6rem; }
.stat .v { font-size: 1.9rem; font-weight: 700; line-height: 1.15; }
.stat .l { color: #191919; font-size: .95rem; line-height: 1.35; }
.scroll { overflow-x: auto; }
</style>
"""


# ---------------------------------------------------------------- data
def stamp() -> float:
    return (desk.folder(get_settings()) / "meta.json").stat().st_mtime


@st.cache_resource(show_spinner="Loading the figures", max_entries=2)
def _desk(stamp_: float) -> dict:
    return desk.load(get_settings())


def data() -> dict:
    return _desk(stamp())


@st.cache_data(max_entries=4)
def _facts(stamp_: float) -> dict:
    return report.facts(data()["value"])


def facts() -> dict:
    """The numbers of the one page (`esw.value.report.facts`). No figure of the exam is written by hand on any page."""
    return _facts(stamp())


@st.cache_data(max_entries=64, show_spinner=False)
def _evening(stamp_: float, day: str) -> dict:
    return ev.evening(data(), day)


# ---------------------------------------------------------------- the evening
def _go(day: str) -> None:
    st.session_state["evening"] = pd.Timestamp(day).date()


def snap(day, days: pd.DatetimeIndex) -> pd.Timestamp:
    """The last evening with figures on or before `day`."""
    x = days[days <= pd.Timestamp(day)]
    return x[-1] if len(x) else days[0]


def side_bar() -> None:
    d = data()
    days = ev.evenings(d)
    last = days[-1]
    if "evening" not in st.session_state:
        asked = pd.to_datetime(st.query_params.get("day", ""), errors="coerce")
        st.session_state["evening"] = snap(asked if pd.notna(asked) else last, days).date()
    with st.sidebar:
        st.date_input("Evening", key="evening", min_value=days[0].date(), max_value=last.date(), format="DD/MM/YYYY", help="The pages under \"This evening\" show only what was known on the evening chosen here.")  # fmt: skip
        st.session_state["shown"] = snap(st.session_state["evening"], days)
        st.button(f"Last evening: {ev.date(last)}", on_click=_go, args=(str(last.date()),), width="stretch", type="primary" if st.session_state["shown"] == last else "secondary")  # fmt: skip
        st.caption("Look back")
        for day, text in SHOW.items():
            if days[0] <= pd.Timestamp(day) <= last:
                st.button(text, on_click=_go, args=(day,), width="stretch")
        built = pd.Timestamp(d["meta"]["built_utc"]).tz_convert("Asia/Kolkata")
        st.caption(f"Tables made {built:%d %b %Y}, {ev.clock(built)} India time.")


def current() -> dict:
    """The evening to show; a day without trading falls back to the evening before."""
    return _evening(stamp(), f"{st.session_state['shown']:%Y-%m-%d}")


# ---------------------------------------------------------------- building blocks
def esc(x) -> str:
    return html.escape(str(x))


def write(text: str) -> None:
    st.markdown(text, unsafe_allow_html=True)


def title(name: str, lead: str = "") -> None:
    st.title(name)
    if lead:
        write(f'<p class="lead">{esc(lead)}</p>')


def evening_note(e: dict) -> None:
    """Which evening this is; for the past, that the page was drawn up afterwards."""
    write(f'<p class="quiet">Evening of {e["day"]:%A}, {ev.date(e["day"])}, for {ev.date(e["next"])}. Closing prices and NAVs of the day.</p>')  # fmt: skip
    if not e["is_last"]:
        extra = " The rules marked * were written down on 23 Dec 2026 and did not exist yet." if e["before_rules"] else ""  # fmt: skip
        write(f'<div class="past"><b>A past evening.</b> Drawn up afterwards, only from what was known then.{extra}</div>')  # fmt: skip


def chip(word: str, text: str | None = None) -> str:
    return look.chip(word, text)


def table(rows: list[list], head: list[str], right: tuple[int, ...] = (), own: tuple[int, ...] = ()) -> None:
    """A plain table. Cells may hold HTML that was made here; texts from data go through `esc`."""
    cls = lambda j: ' class="n"' if j in right else ""  # noqa: E731
    top = "".join(f"<th{cls(j)}>{h}</th>" for j, h in enumerate(head))
    body = "".join(f'<tr{" class=own" if i in own else ""}>' + "".join(f"<td{cls(j)}>{c}</td>" for j, c in enumerate(r)) + "</tr>" for i, r in enumerate(rows))  # fmt: skip
    none = "" if any(head) else ' class="none"'
    write(f'<div class="scroll"><table class="plain"><thead{none}><tr>{top}</tr></thead><tbody>{body}</tbody></table></div>')  # fmt: skip


def num(x: float, digits: int = 1, tail: str = "", sign: bool = True) -> str:
    """A number with its sign; what rounds to zero is shown as plain zero."""
    r = round(float(x), digits) if digits >= 0 else round(float(x), digits)
    d = max(digits, 0)
    return f"{0:.{d}f}{tail}" if r == 0 else f"{r:{'+' if sign else ''},.{d}f}{tail}"


def fixed_period(what: str) -> None:
    """For pages that do not follow the chosen evening."""
    end = pd.Timestamp(data()["meta"]["research_end"])
    quiet(
        f"{what} on this page cover January 2024 to {ev.date(end)}, whatever evening is chosen on the left."
    )


def stat(value: str, label: str) -> None:
    write(f'<div class="stat"><div class="v">{esc(value)}</div><div class="l">{esc(label)}</div></div>')


@st.cache_data(max_entries=4, show_spinner=False)
def _logs(stamp_: float, minute: str, sizes: tuple) -> dict:
    from esw.brief import logs

    return logs.build(data(), get_settings(), pd.Timestamp(minute).to_pydatetime())


def live_logs() -> dict:
    """All five live logs as of this minute (`esw.brief.logs`)."""
    folder = get_settings().root / "outputs" / "forward_log"
    sizes = tuple((p.name, p.stat().st_mtime) for p in sorted(folder.glob("*.csv")))
    return _logs(stamp(), f"{now.clock_now():%Y-%m-%d %H:%M}", sizes)


def tables_there() -> bool:
    """The tables of P23 to P26; on a new computer they must be made once."""
    if gone := added.missing():
        st.error("Some tables of the later studies are missing: " + ", ".join(gone) + ". How to make them: docs/operations/RUNBOOK.md.")  # fmt: skip
    return not gone


def chart(fig, key: str) -> None:
    st.plotly_chart(fig, key=key, width="stretch", config={"displayModeBar": False, "scrollZoom": False})


def numbers(df: pd.DataFrame, name: str = "The numbers", digits: int = 2) -> None:
    """The table behind a chart."""
    with st.expander(name):
        st.dataframe(df, hide_index=True, width="stretch", column_config={c: st.column_config.NumberColumn(format=f"%.{digits}f") for c in df.select_dtypes("float").columns})  # fmt: skip


def quiet(text: str) -> None:
    write(f'<p class="quiet">{text}</p>')


def signal_card(c: dict, key: str, open_: bool = False) -> None:
    """One signal with its reasons, points, record, past case and risk (G6)."""
    from esw.brief import figures

    c = render.with_points([c], get_settings())[0]
    with st.expander(
        c["title"] + ("*" if c["star"] else "") + (" (Mirae)" if c["mirae"] else ""), expanded=open_
    ):
        write(f"{esc(c['text'])}" + (f" <b>{esc(c['care'])}</b>" if c["care"] else ""))
        if c["chance"]:
            p = [ev.percent(x) for x in c["chance"]]
            write(f"Chance that at least half of the gap is gone: <b>{p[0]}</b> in 1 day, <b>{p[1]}</b> in 3, <b>{p[2]}</b> in 5.")  # fmt: skip
        if c["points"]:
            left, right = st.columns([3, 2])
            with left:
                table([[esc(p["text"]), f"{p['points']:+.0f}" if abs(p["points"]) >= 0.5 else "0"] for p in c["points"]], ["Points card", "Points"], right=(1,))  # fmt: skip
            with right:
                chart(figures.points(c["points"]), key + "_points")
                quiet(
                    "Right: speaks for a quick close. Left: against. 20 points more turn a chance of 1 in 10 into about 2 in 10, or 1 in 2 into 2 in 3."
                )
        elif c["reasons"]:
            write("<ul>" + "".join(f"<li>{esc(r)}</li>" for r in c["reasons"]) + "</ul>")
        rows = [
            ["Horizon", c["horizon"]],
            ["Record", c["record"]],
            ["Past case", c["case"]],
            ["Risk", c["risk"]],
        ]
        table([[f"<b>{a}</b>", esc(b)] for a, b in rows if b], ["", ""])


def afterwards(d: dict, e: dict) -> None:
    """What happened after a past evening, apart from what was known on it."""
    if e["is_last"]:
        return
    a = ev.aftermath(d, e)
    with st.expander("What happened next"):
        for m in ev.METALS:
            x = a[m]
            if x["break"] is not None:
                st.write(f"{m.capitalize()} ETFs: a break came on {ev.date(x['break'])}, the middle fund was up to {x['largest'] / 100:.1f}% off within ten trading days.")  # fmt: skip
            elif pd.notna(x["largest"]):
                st.write(f"{m.capitalize()} ETFs: no break within ten trading days{'' if x['over'] else ' so far'}, the middle fund was up to {x['largest'] / 100:.1f}% off.")  # fmt: skip
        c = a["calls"]
        if len(c):
            one = lambda v: "" if pd.isna(v) else num(v / 100, sign=False)  # noqa: E731
            went = lambda v: "no NAV" if pd.isna(v) else one(v) if v >= 0 else f"{one(-v)} dearer"  # noqa: E731
            c = c.sort_values("dearer", ascending=False)
            table([[r["fund"], one(r["dearer"]), *[f"{one(r[f'said_{h}'])} / {went(r[f'fell_{h}'])}" for h in (1, 3, 5)]] for _, r in c.iterrows()],
                  ["Fund", "Dearer than usual, %", "Points said / gone after 1 day", "3 days", "5 days"], right=(1, 2, 3, 4))  # fmt: skip


def footer(star: bool = True) -> None:
    text = "* Rule found after 2024 to 2026 had been looked at; its proof is the live log since 23 December 2026. " if star else ""  # fmt: skip
    write(f'<div class="foot">{text}{DISCLAIMER}</div>')
