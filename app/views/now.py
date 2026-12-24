"""The first page: what holds at this minute. The last afternoon signal with the age of its prices, the state of all live logs, and the way to
the other pages. It does not follow the evening chosen on the left."""

import pandas as pd
import streamlit as st
import ui

from esw.afternoon.live import read_log
from esw.brief import added, logs, now
from esw.brief import evening as ev
from esw.config import get_settings

EVERY = 30  # seconds between two looks at the clock


def _fund(r: pd.Series) -> None:
    x = now.own(r)
    ui.write(f'<p><span class="who">{x["fund"]}</span> (Mirae)</p><p class="big">{ev._upper(x["word"])}</p>')
    if x["price"] > 0:
        side = (
            "level with"
            if abs(x["off"]) < 0.005
            else f"{abs(x['off']):.2f}% {'above' if x['off'] > 0 else 'below'}"
        )
        value = f"The price was {side} the fund value that NSE shows live, Rs {x['value']:.2f}." if x["value"] > 0 else "NSE showed no live fund value."  # fmt: skip
        ui.write(f"Rs {x['price']:.2f} on NSE. {value}")
    if x["estimate"] > 0:
        ui.quiet(f"Our own estimate of its value at the hour of the prices: Rs {x['estimate']:.2f}.")
    else:
        ui.quiet("Our own estimate of its value is empty: no world price of that hour.")


def _signal(s: dict) -> None:
    """The dear funds of the last afternoon, or the sentence that nothing is dear."""
    r = s["rows"]
    dear = r[r["kind"].eq("dear")]
    if len(dear):
        rows = [[f"<b>{x['fund']}</b>", f"{now.number(x['dearer_pct']):.1f}%", x["other"] or "none clearly less dear", f"{now.number(x['less_dear_pct']):.1f}%" if x["other"] else ""] for _, x in dear.iterrows()]  # fmt: skip
        ui.table(rows, ["Dear against the other funds", "Dearer than usual by", "Buy candidate instead", "Less dear after costs by"], right=(1, 3), own=tuple(i for i, f in enumerate(dear["fund"]) if f in now.MIRAE.values()))  # fmt: skip
    for _, x in r.iterrows():
        st.write(x["text"])


@st.fragment(run_every=EVERY)
def _live() -> None:
    settings = get_settings()
    india, _ = logs.calendars(settings)
    s = now.state(read_log(settings), india, now.clock_now())
    ui.write(f'<p class="lead">{ui.esc(now.headline(s))}</p>')
    r = s["rows"]
    if s["price_time"] is not None:
        t = s["price_time"]
        ui.write(f"<b>Prices of {ev.clock(t)}, {ev.date(t)}: {now.age(s['minutes'])}.</b> {ui.esc(s['say'])}")
    else:
        st.write(s["say"])
    if not len(r):
        return
    for c, (_, x) in zip(st.columns(2, gap="large"), r.drop_duplicates("metal").iterrows(), strict=False):
        with c:
            _fund(x)
    if len(r[r["kind"].ne("nothing dear")]):
        st.subheader("The signal")
        _signal(s)
    if s["kind"] == "missed" and not s["today"]:
        ui.quiet("What stands above is the last afternoon with a line, not today's.")


def _evening(d: dict) -> None:
    e = ui._evening(ui.stamp(), d["meta"]["last_evening"])
    st.header("Last evening")
    ui.write(f"<b>{ev.date(e['day'])}:</b> {ui.esc(e['headline'])}")
    a, b, c = st.columns(3)
    for col, page, text in ((a, "mirae", "Mirae's funds"), (b, "funds", "All funds"), (c, "risk", "Risk screen")):  # fmt: skip
        if page in st.session_state.get("pages", {}):
            col.page_link(st.session_state["pages"][page], label=text)


def _oilgas() -> None:
    x = logs.read("oilgas", get_settings())
    st.header("US oil and gas ETFs")
    if x.empty:
        st.write("The first lines come with the morning run after the US trading day of 24 December 2026.")
        return
    last = x[x["date"].eq(x["date"].max())]
    ui.quiet(f"Settlements of {ev.date(last['date'].iloc[0])}. How far each fund should fall behind the oil or gas price in the news.")  # fmt: skip
    for t in last["text"]:
        st.write(t)


def _logs() -> None:
    r = ui.live_logs()
    st.header("Are the live logs running?")
    c = logs.counts(r["states"])
    ui.table([[ui.esc(x["log"]), x["since"], x["in time"], x["late"], x["not possible"], x["missing"], x["still to come"]] for _, x in c.iterrows()],
             ["Log", "Since", "In time", "Late", "No answer possible", "Missing", "Still to come"], right=(2, 3, 4, 5, 6))  # fmt: skip
    st.write(logs.gaps(r["states"]))
    ui.quiet(ui.esc(logs.value_sentence(r["values"])) + " What the lines said and what became of them: page Track record.")  # fmt: skip


def page() -> None:
    d = ui.data()
    ui.title("Now")
    _live()
    if ui.tables_there():
        st.header("What is this signal worth?")
        st.write(added.afternoon_sentence())
        ui.quiet("A smaller loss or a larger gain than with the dear fund, not a profit by itself. Large gaps have been rare since April 2026: on most afternoons the answer is \"nothing is dear\". Prices from Yahoo are up to 15 minutes old and for research only.")  # fmt: skip
    _evening(d)
    _oilgas()
    _logs()
    ui.footer()
