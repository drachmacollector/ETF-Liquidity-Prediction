"""The risk screen as pitched on slide 14, with real figures: chance of a lasting breakdown, premium with band, reasons, closest incident."""

import numpy as np
import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import figures, records, render
from esw.config import get_settings


def _record(d: dict, e: dict, level: str) -> str:
    v2 = get_settings().params_v2
    r = records.breakdown(d, e["day"], pd.DatetimeIndex(d["days"]["date"]), level, (v2.THR_WATCH["IN"][5], v2.THR_HIGH["IN"][5]))  # fmt: skip
    if r["n"] < 20:
        return "Too few earlier cases to give a record."
    return f"Of {r['n']:,} earlier evenings at {level}, {r['hits']:,} ({100 * r['hits'] / r['n']:.0f}%) were followed by a lasting breakdown within 5 trading days. All evenings together: {100 * r['all_hits'] / r['all_n']:.1f}%. All Indian ETFs since 2014."  # fmt: skip


def page() -> None:
    d, e = ui.data(), ui.current()
    f = ev.fund_rows(d, e["day"])
    f = f[f["p_5"].notna()]
    ui.title("Risk screen")
    ui.evening_note(e)
    names = f["fund"].tolist()
    if not names:
        st.write("No fund has enough data on this evening.")
        return
    want = st.session_state.get("risk_fund", ev.OWN["silver"])
    pick = st.selectbox("Fund", names, index=names.index(want) if want in names else 0)
    st.session_state["risk_fund"] = pick
    r = f[f["fund"].eq(pick)].iloc[0]
    q = d["risk"][d["risk"]["date"].eq(e["day"]) & d["risk"]["instrument_id"].eq(r["instrument_id"])].iloc[0]
    level, v2 = render.level_of(r), get_settings().params_v2

    ui.write(
        f'<p class="big">{pick}: {ui.chip(level, "breakdown running" if level == "RUNNING" else level)}</p>'
    )
    left, right = st.columns([2, 3], gap="large")
    with left:
        ui.chart(figures.chances(q, v2.THR_WATCH["IN"], v2.THR_HIGH["IN"]), "chances")
        ui.quiet("Bars: chance of a lasting breakdown. Dotted line: WATCH begins. Full line: HIGH begins.")
    with right:
        ui.chart(figures.premium_band(render.history(d, r["instrument_id"], e["day"], 60), pick, bool(r["mirae"])), "risk_band")  # fmt: skip
        tail = "" if not np.isfinite(r["band_lo_bps"]) else f" Usual range {r['band_lo_bps'] / 100:+.1f}% to {r['band_hi_bps'] / 100:+.1f}%, tonight {r['prem_bps'] / 100:+.1f}%."  # fmt: skip
        ui.quiet("Price against NAV, last 60 evenings." + tail)
    if level == "RUNNING":
        st.write("The fund has been beyond the breakdown limit on at least 3 of the last 4 days. The chance above is for a new start and means little now.")  # fmt: skip

    st.header("Why")
    from esw.models.train import read_configs

    pts = ev.points_table(q, read_configs(get_settings())["y_IN_all"])
    a, b = st.columns([3, 2], gap="large")
    with a:
        ui.table([[ui.esc(p["text"]), f"{p['points']:+.0f}" if abs(p["points"]) >= 0.5 else "0"] for p in pts], ["Points card", "Points"], right=(1,))  # fmt: skip
    with b:
        ui.chart(figures.points(pts, risk=True), "risk_points")
        ui.quiet("Right: raises the risk. Left: lowers it. 20 points double the odds.")

    st.header("Has this happened before?")
    if isinstance(q["incident"], str):
        close = q["incident_distance"] <= 0.5
        ui.write(f"Closest known incident: <b>{ui.esc(q['incident_name'])}</b>, from {q['incident_start']:%B %Y}." + ("" if close else " It is not really similar."))  # fmt: skip
        ui.quiet("A comparison with a list of known incidents, not a forecast.")
    else:
        st.write("No known incident before this evening.")

    st.header("How good is this warning?")
    st.write(_record(d, e, "HIGH" if level == "RUNNING" else level))
    if r["metal"] == "gold":
        st.write("For gold ETFs alone the card is no better than a simple look at the size of the gap. Its strength is silver.")  # fmt: skip
    if r["metal"] == "overseas":
        st.write("Overseas ETFs stand far above NAV for years. The card only looks at jumps from that level.")
    c = ev.chain_of(d, r["instrument_id"], e["prev"], e["day"]) if r["metal"] != "overseas" else None
    if c:
        st.header("Where does the gap sit?")
        ui.write(f"<p>{ui.esc(ev.chain_sentence(c, pick, r['metal']))}</p>")
    own = [s for s in e["signals"] if s["fund"] == pick]
    if own:
        st.header("Signals for this fund")
        for i, s in enumerate(own):
            ui.signal_card(s, f"risk{i}")
    ui.quiet("Lasting breakdown: the price stays 2% or more, and at least three usual swings, away from its usual level for three days or longer. WATCH and HIGH were set on the years to 2023, so that a fund shows about one false HIGH a quarter at most.")  # fmt: skip
    ui.footer(star=False)
