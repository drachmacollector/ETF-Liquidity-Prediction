"""The market alarm (G2): state tonight, every time it was on, every break, and what it cannot do."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import dates, figures, records
from esw.brief import evening as ev
from esw.config import get_settings

WORDS = {"right": "right: a break followed", "false": "false", "same day": "break on the same day", "after a break": "after an earlier break", "open": "still open"}  # fmt: skip
SPANS = {
    "Since 2024": ("2024-01-01", None),
    "October 2025": ("2025-09-01", "2025-11-14"),
    "January and February 2026": ("2025-12-15", "2026-02-27"),
    "Since 2014": ("2014-01-01", None),
}


def page() -> None:
    d, e, f = ui.data(), ui.current(), ui.facts()
    ui.title("Market alarm*", "Is the whole gold or silver ETF market about to come apart?")
    ui.evening_note(e)
    for c, (metal, s) in zip(st.columns(2, gap="large"), e["stage"].items(), strict=True):
        with c:
            if s:
                ui.write(f'<p class="big">{metal.capitalize()}: {ui.chip(s["stage"])}</p><p>{s["say"]}</p>')
                ui.write("<ul>" + "".join(f"<li>{ui.esc(r)}</li>" for r in s["reasons"]) + "</ul>")
    ui.write("<b>PRESSURE</b>: trading and the price of the metal in India are both higher than on 90% of all evenings since 2010. <b>ALARM</b>: half of the funds are at HIGH on the breakdown card. <b>Break</b>: the middle fund stands 2% or more from its usual premium.")  # fmt: skip

    last = ev.last_evening(d)
    st.header("What it said before the two storms")
    ui.quiet(f"From here on the page shows everything up to {ev.date(last)}, whatever evening is chosen.")
    a, b, c = st.columns(3, gap="large")
    with a:
        ui.stat(
            f"{f['october']} trading days",
            "the alarm had been on when silver ETFs broke away on 8 October 2025",
        )
    with b:
        ui.stat(f"{f['january']} of {f['january_of']} evenings", "with the alarm on before they broke away again on 20 January 2026, ahead of the crash of 30 January")  # fmt: skip
    with c:
        o = f["ours"]
        ui.stat(f"{o['times on']} times on", f"January 2024 to 16 November 2026: {o['right']} right (two of them the same storm), {o['false']} false, {o['same day'] + o['after a break']} with or after a break")  # fmt: skip
    span = st.segmented_control("Span", list(SPANS), default="Since 2024", label_visibility="collapsed") or "Since 2024"  # fmt: skip
    lo, hi = SPANS[span]
    for metal in ("silver", "gold"):
        st.subheader(f"{metal.capitalize()} ETFs")
        ui.chart(figures.alarm(d["stages"], metal, lo, hi or last), "alarm_" + metal)

    st.header("Every time it was on since 2024")
    days, end = pd.DatetimeIndex(d["days"]["date"]), pd.Timestamp(d["meta"]["research_end"])  # fmt: skip
    s = records.spells(d["stages"], last, days).sort_values("first evening", ascending=False)
    rows = [[ev.date(r["first evening"]), ev.date(r["last evening"]), r["metal"], r["evenings on"], WORDS[r["outcome"]], "" if pd.isna(r["days to the break"]) else f"{r['days to the break']:.0f}", f"{r['largest middle gap'] / 100:.1f}%", "exam years" if r["first evening"] <= end else "later days"] for _, r in s.iterrows()]  # fmt: skip
    ui.table(rows, ["First evening", "Last evening", "Metal", "Evenings on", "Outcome", "Trading days to the break", "Largest gap", "Period"], right=(3, 5, 6))  # fmt: skip
    st.header("Every break since 2024, and whether the alarm was on before")
    rows = [[ev.date(r["first day"]), r["metal"], f"{r['largest middle gap'] / 100:.1f}%", f"{r['days at 2% or more']}", f"yes, on {r['evenings on before']} of the 10 evenings before" if r["evenings on before"] else "no"] for _, r in f["breaks"].sort_values("first day", ascending=False).iterrows()]  # fmt: skip
    ui.table(rows, ["First day", "Metal", "Largest gap of the middle fund", "Days at 2% or more", "Warned before?"], right=(2, 3))  # fmt: skip

    st.header("What it cannot do")
    old, simple = f["ours_old"], f["simple"]
    ui.write(f"""<ul>
<li><b>It is young.</b> The pressure stage was found after both storms had been seen. In 2014 to 2023 it came on {old["times on"]} times and warned of none of {old["breaks"]} breaks.</li>
<li><b>A plain alarm on the gap itself</b> came on {simple["times on"]} times since 2024 and was right {simple["right"]} time. In the older years it warned of more breaks, with many more false alarms.</li>
<li><b>Breaks of a single day come without warning.</b> A change of the import duty cannot be seen in prices. Known dates are named in the brief.</li></ul>""")  # fmt: skip
    x = pd.concat([dates.duty_changes(get_settings(), m) for m in ("gold", "silver")]).sort_values("from", ascending=False)  # fmt: skip
    rows = [[ev.date(r["from"]), r["metal"], "fixed amount" if pd.isna(r["before"]) else f"{r['before']:g}%", f"{r['after']:g}%", "with a Budget" if r["budget"] else "without a Budget"] for _, r in x.iterrows()]  # fmt: skip
    with st.expander("Every change of the import duty since 2012"):
        ui.table(rows, ["In force from", "Metal", "Before", "After", "With a Budget?"], right=(2, 3))
    ui.footer()
