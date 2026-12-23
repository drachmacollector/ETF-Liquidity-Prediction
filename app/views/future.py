"""Should a gold fund hold metal or the MCX future (G5)? Daily signal, and how far the futures are from fair value."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import exam, figures

SPANS = {"One year": 365, "Three years": 1096, "Since 2015": 5000}


def page() -> None:
    d, e = ui.data(), ui.current()
    g = e["gold"]
    ui.title("Metal or future?", f"{g['title']}." if g else "No gold signal for this evening.")
    ui.evening_note(e)
    if g:
        st.write(g["text"])
        ui.table([[ui.esc(x)] for x in g["reasons"]], ["Why"])
        ui.table([["<b>Record</b>", ui.esc(g["record"])], ["<b>Past case</b>", ui.esc(g["case"])], ["<b>Risk</b>", ui.esc(g["risk"])]], ["", ""])  # fmt: skip

    st.header("The signal over time")
    span = st.segmented_control("Span", list(SPANS), default="Three years", label_visibility="collapsed") or "Three years"  # fmt: skip
    x = d["gold"]
    enter = _limit(d)
    ui.chart(
        figures.gold_signal(x, enter, e["day"] - pd.Timedelta(days=SPANS[span]), e["day"]), "gold_signal"
    )
    ui.quiet("Average of ten days: what a holder saves until the contract ends if the money sits in T-bills meanwhile. Above the dashed line a change into the future pays its cost. Until autumn 2025 the future was often the cheaper way to hold gold; since December 2025 it has mostly been the dearer one, and the signal stepped aside in time.")  # fmt: skip
    b = d["gold_book"]
    b = b[b["known"].le(e["day"]) & b["start"].ge("2024-01-01")].sort_values("start", ascending=False)
    rows = [[ev.date(r.start), r.signal, f"{r.future:+,.0f}", "yes" if (r.future < 0) == (r.signal == "metal") else "no"] for r in b.itertuples() if r.signal in ("metal", "futures")]  # fmt: skip
    if rows:
        st.subheader("Every contract change since 2024")
        ui.table(rows, ["Contract change", "Signal", "Future against metal, Rs lakh on Rs 100 crore", "Signal right"], right=(2,))  # fmt: skip
    _exam()

    st.header("How far are the futures from fair value?")
    rows = [[x["name"] + (f" (price of {ev.date(x['date'])})" if x["old"] else ""), f"{x['ends']:%b %Y}", ui.num(x["over_metal"]) + "%", f"{x['interest']:.1f}%", ui.num(x["off_fair"] / 100) + "%", ui.num(x["usual"] / 100) + "%", x["state"]] for x in e["futures"]]  # fmt: skip
    ui.table(rows, ["Nearest future", "Ends", "Over metal", "T-bill interest", "Off fair value", "Usual", "State"], right=(2, 3, 4, 5))  # fmt: skip
    a, c = st.columns(2, gap="large")
    with a:
        st.subheader("MCX gold")
        ui.chart(figures.off_fair(d["basis"], "mcx_gold", e["day"]), "fair_gold")
    with c:
        st.subheader("MCX silver")
        ui.chart(figures.off_fair(d["basis"], "mcx_silver", e["day"]), "fair_silver")
    ui.quiet("Fair value = metal plus T-bill interest until the contract ends. Shaded: usual range. The future settles at night, metal is priced in the afternoon, so single wild days say little. Trading this gap lost money after costs in the exam years; it is shown to explain, not to trade.")  # fmt: skip
    ui.footer(star=False)


def _limit(d: dict) -> float:
    """Cost of one change in and one change out, in bps, from the log's own threshold."""
    from esw.monitors.log import log_path, read_log

    x = read_log(log_path())
    x = pd.to_numeric(x.loc[x["monitor"].eq("metal_or_future"), "threshold"], errors="coerce").dropna()
    return float(x.iloc[-1]) if len(x) else 36.5


def _exam() -> None:
    f = exam.gold_rule()
    ui.quiet(f"Exam, {f['months']} full months from January 2024: {f['rule']:+.1f}% a year against metal (range {f['low']:.1f} to {f['high']:.1f}), so no gain is proven. Always holding the future: {f['always']:+.1f}% a year. The use of the signal is to know when to stay away from futures.")  # fmt: skip
