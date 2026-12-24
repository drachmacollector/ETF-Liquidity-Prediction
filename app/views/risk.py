"""The risk screen as pitched on slide 14, with real figures: chance of a lasting breakdown, premium with band, reasons, closest incident."""

import numpy as np
import pandas as pd
import streamlit as st
import ui

from esw.brief import added, figures, records, render
from esw.brief import evening as ev
from esw.config import get_settings
from esw.screen import record as screen_record


def _record(d: dict, e: dict, level: str, metal: str) -> str:
    v2 = get_settings().params_v2
    r = records.breakdown(d, e["day"], pd.DatetimeIndex(d["days"]["date"]), level, (v2.THR_WATCH["IN"][5], v2.THR_HIGH["IN"][5]), metal)  # fmt: skip
    if r["n"] < 20:
        return "Too few earlier cases to give a record."
    share = lambda a, b: f"{100 * a / b:.1f}%" if a / b < 0.1 else f"{100 * a / b:.0f}%"  # noqa: E731
    kind = {"gold": "Indian gold ETFs", "silver": "Indian silver ETFs"}[metal]
    return f"{kind} since 2014: of {r['n']:,} earlier cases at {level} (one fund on one evening), {r['hits']:,} ({share(r['hits'], r['n'])}) were followed by a lasting breakdown within 5 trading days. All cases together: {share(r['all_hits'], r['all_n'])}."  # fmt: skip


def _reading() -> None:
    """The reading of P25 with its gain, its price and the counts behind it (D-096)."""
    f = added.screen()
    c, o = f["cells"], f["outside"]
    ui.write("<b>Silver:</b> take HIGH seriously only while the whole silver ETF market is tense (market alarm* at PRESSURE or ALARM). <b>Gold:</b> HIGH has meant little since 2024, in a calm and in a tense market.")  # fmt: skip
    rows = []
    for m in ("silver", "gold"):
        for k, name in (("calm", "calm"), ("tense", "tense")):
            (n, y, r), (n2, y2, _) = c[(m, "HIGH", k)], o[(m, "HIGH", k)]
            rows.append([m.capitalize(), name, f"{y} of {n}", f"{y2} of {n2}", f"{r} of {n}"])
    ui.table(rows, ["ETFs at HIGH", "Whole market", "Breakdown followed", "Outside the storms", "Without old NAVs"], right=(2, 3, 4))  # fmt: skip
    ui.quiet("One case is one fund on one evening, January 2024 to 3 November 2026. Storms: October 2025, January and February 2026. Without old NAVs: breakdowns that last three days only because one day had an old NAV are left out. A count, not a forecast: nearly every silver case that came true lies in two storms. "
        f"Evenings on which a breakdown was running or had just ended are not counted: {f['judged']} of the {f['shown']} evenings at HIGH are.")  # fmt: skip
    st.write(added.reading_price(f))
    ui.quiet("The level and the chance above are unchanged. A trial log writes both down every evening: page Track record.")  # fmt: skip


def page() -> None:
    d, e = ui.data(), ui.current()
    f = ev.fund_rows(d, e["day"])
    f = f[
        f["p_5"].notna() & f["metal"].isin(ev.METALS)
    ]  # overseas ETFs: watched on the first page, nothing is forecast
    ui.title("Risk screen")
    ui.evening_note(e)
    names = f["fund"].tolist()
    if not names:
        st.write("No fund has enough data on this evening.")
        return
    if st.session_state.get("risk_fund") not in names:
        st.session_state["risk_fund"] = ev.OWN["silver"] if ev.OWN["silver"] in names else names[0]
    pick = st.selectbox("Fund", names, key="risk_fund")
    r = f[f["fund"].eq(pick)].iloc[0]
    q = d["risk"][d["risk"]["date"].eq(e["day"]) & d["risk"]["instrument_id"].eq(r["instrument_id"])].iloc[0]
    level, v2 = render.level_of(r), get_settings().params_v2

    ui.write(
        f'<p class="big">{pick}: {ui.chip(level, "breakdown running" if level == "RUNNING" else level)}</p>'
    )
    s = e["stage"][r["metal"]]
    if s:
        ui.write(f"The fund itself: {ui.chip(level, 'running' if level == 'RUNNING' else level)}. The whole {r['metal']} ETF market: {ui.chip(s['stage'], s['stage'] + '*')}. {s['say']}")  # fmt: skip
    # the reading was found in December 2026: on a past evening nobody knew it
    if e["is_last"] and (say := added.reading(r["metal"], level, "calm" if not s or s["stage"] == "calm" else "tense")):  # fmt: skip
        ui.write(f'<div class="past">{ui.esc(say)}</div>')
    left, right = st.columns([2, 3], gap="large")
    with left:
        ui.chart(figures.chances(q, v2.THR_WATCH["IN"], v2.THR_HIGH["IN"]), "chances")
        ui.quiet("Bars: chance of a lasting breakdown. Dotted line: WATCH begins. Full line: HIGH begins.")
    with right:
        ui.chart(figures.premium_band(render.history(d, r["instrument_id"], e["day"], 60), pick, bool(r["mirae"])), "risk_band")  # fmt: skip
        tail = "" if not np.isfinite(r["band_lo_bps"]) else f" Usual range {r['band_lo_bps'] / 100:+.1f}% to {r['band_hi_bps'] / 100:+.1f}%, tonight {r['prem_bps'] / 100:+.1f}%."  # fmt: skip
        ui.quiet("Price against NAV, last 60 evenings." + tail)
    if level == "RUNNING":
        st.write("The fund has been beyond the breakdown limit on at least 3 of the last 4 days, above or below. (The track record counts a breakdown only when the days lie on the same side.) The chance above is for a new start and means little now, and the reading of HIGH further down does not apply.")  # fmt: skip

    st.header("Why")
    from esw.models.train import read_configs

    pts = ev.points_table(q, read_configs(get_settings())["y_IN_all"])
    a, b = st.columns([3, 2], gap="large")
    with a:
        ui.table([[ui.esc(p["text"]), f"{p['points']:+.0f}" if abs(p["points"]) >= 0.5 else "0"] for p in pts], ["Points card", "Points"], right=(1,))  # fmt: skip
    with b:
        ui.chart(figures.points(pts, risk=True), "risk_points")
        ui.quiet(
            "Right: raises the risk. Left: lowers it. 20 points more turn a chance of 1 in 10 into about 2 in 10."
        )

    st.header("The chance over the last 120 evenings")
    h = d["risk"][d["risk"]["instrument_id"].eq(r["instrument_id"]) & d["risk"]["date"].le(e["day"])].sort_values("date").tail(120)  # fmt: skip
    ui.chart(figures.chance_history(h, v2.THR_WATCH["IN"][5], v2.THR_HIGH["IN"][5]), "chance_history")
    if level != "NORMAL":  # on a quiet evening there is nothing to compare
        st.header("Has this happened before?")
        if isinstance(q["incident"], str):
            close = q["incident_distance"] <= 0.5
            ui.write(f"Closest known incident: <b>{ui.esc(q['incident_name'])}</b>, from {q['incident_start']:%B %Y}." + ("" if close else " It is not really similar."))  # fmt: skip
            ui.quiet("A comparison with a list of known incidents, not a forecast.")
        else:
            st.write("No known incident before this evening.")

    st.header("How good is this warning?")
    st.write(_record(d, e, "HIGH" if level == "RUNNING" else level, r["metal"]))
    shown = "HIGH" if level == "RUNNING" else level
    c = screen_record.count(
        d, e["day"], pd.DatetimeIndex(d["days"]["date"]), r["metal"], shown, get_settings()
    )
    more = screen_record.sentence(c, r["metal"], shown, "calm" if not s or s["stage"] == "calm" else "tense")
    if more and e["is_last"]:  # the split was found in December 2026
        st.write(more)
    if r["metal"] == "gold":
        st.write("For gold ETFs the chances have been far too high. Read them as a sign of a restless market, not as a forecast. The card has been of use only in the two silver storms.")  # fmt: skip
    if ui.tables_there():
        if e["is_last"]:
            st.header("How to read HIGH")
            _reading()
        else:
            with st.expander("How we read HIGH today (not known on that evening)"):
                if more:
                    st.write(more)
                _reading()
    c = ev.chain_of(d, r["instrument_id"], e["prev"], e["day"])
    if c:
        st.header("Why the price moved on this day")
        ui.write(f"<p>{ui.esc(ev.chain_sentence(c, pick, r['metal']))}</p>")
    own = [s for s in e["signals"] if s["fund"] == pick]
    if own:
        st.header("Signals for this fund")
        for i, s in enumerate(own):
            ui.signal_card(s, f"risk{i}")
    ui.quiet("Lasting breakdown: the price stays 2% or more, and at least three usual swings, away from its usual level for three days or longer. WATCH and HIGH were set on the years to 2023, so that a fund stands at HIGH on about one evening a quarter at most, on average over all Indian funds.")  # fmt: skip
    ui.footer()
