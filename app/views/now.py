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
    t = pd.to_datetime(r["written_at"], format="%Y-%m-%d %I:%M:%S %p", errors="coerce")
    asked = "that hour" if pd.isna(t) else ev.clock(t)
    ui.write(f'<p><span class="who">{x["fund"]}</span> (Mirae)</p><p class="big">{ev._upper(x["word"])}</p>')
    if x["price"] > 0:
        side = (
            "level with"
            if abs(x["off"]) < 0.005
            else f"{abs(x['off']):.2f}% {'above' if x['off'] > 0 else 'below'}"
        )
        value = f"The price was {side} the fund value that NSE shows live, Rs {x['value']:.2f}." if x["value"] > 0 else "NSE showed no live fund value."  # fmt: skip
        ui.write(f"At {asked} NSE showed Rs {x['price']:.2f}. {value}")
    if x["estimate"] > 0:
        ui.quiet(f"Our own estimate of its value at the hour of the prices: Rs {x['estimate']:.2f}.")
    elif r["kind"] != "not possible":
        ui.quiet("Our own estimate of its value is empty: no world price of that hour.")


def _other(x: pd.Series) -> str:
    """The fund to take instead; in silver this is not proven."""
    if not x["other"]:
        return "none clearly less dear"
    return x["other"] + ("" if x["metal"] == "gold" else " (information only, not proven in silver)")


def _signal(s: dict) -> None:
    """The dear funds of the last afternoon, or the sentence that nothing is dear."""
    r = s["rows"]
    dear = r[r["kind"].eq("dear")]
    if len(dear):
        rows = [[f"<b>{x['fund']}</b>", f"{now.number(x['dearer_pct']):.1f}%", _other(x), f"{now.number(x['less_dear_pct']):.1f}%" if x["other"] else ""] for _, x in dear.iterrows()]  # fmt: skip
        ui.table(rows, ["Dear against the other funds", "Dearer than usual by", "Candidate instead", "Less dear after costs by"], right=(1, 3), own=tuple(i for i, f in enumerate(dear["fund"]) if f in now.MIRAE.values()))  # fmt: skip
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
        ui.write(
            f"<b>Compared at prices of {ev.clock(t)}, {ev.date(t)}: {now.age(s['minutes'])}.</b> {ui.esc(s['say'])}"
        )
        if s["kind"] == "closed" and len(r[r["kind"].eq("dear") & r["metal"].eq("gold")]):
            f = added.afternoon()
            st.write(f"Bought a day later another gold ETF was still worth about {added.hundred(f['day_later'])} on Rs 1 lakh in the test years.")  # fmt: skip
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
    ui.write(logs.one_line(r["states"]))
    ui.quiet("Day by day, what the lines said and what became of them: page Track record.")


def _shown() -> None:
    """What the system has shown so far, in three figures (G7)."""
    f = ui.facts()
    o = f["ours"]
    st.header("What the system has shown since January 2024")
    a, b, c = st.columns(3, gap="large")
    with a:
        ui.stat(f"{round(f['right'] * f['calls'])} of {f['calls']}", "dear gold and silver ETFs were less dear 5 trading days later, as called")  # fmt: skip
    with b:
        ui.stat(f"{f['october']} trading days", f"the silver alarm* had been on when silver ETFs broke away in October 2025; {o['false']} of {o['times on']} alarms were false")  # fmt: skip
    with c:
        ui.stat(f"Rs {round(f['overpaid'], -2):,.0f} crore", f"paid too much by buyers of these ETFs, {100 * f['storm_share']:.0f}% of it in two storms")  # fmt: skip
    ui.quiet("To 16 November 2026. Proof and limits: pages Track record, Market alarm and Money.")


def page() -> None:
    d = ui.data()
    ui.title("Now")
    _live()
    if ui.tables_there():
        st.header("What is this signal worth?")
        st.write(added.afternoon_sentence())
        st.write("Dear means: at least 1.5% dearer than usual against the other funds of the same metal.")
        ui.quiet(added.afternoon_limit() + " The sentence of a dear gold fund counts the gold episodes alone. Prices from Yahoo come up to 15 minutes late and are for research only.")  # fmt: skip
    _evening(d)
    _shown()
    _oilgas()
    _logs()
    ui.footer()
