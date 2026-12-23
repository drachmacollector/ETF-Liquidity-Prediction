"""Every gold and silver ETF on one evening, and the last thirty evenings as a map."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import figures, render

COLUMNS = {
    "fund": st.column_config.TextColumn("Fund"),
    "close": st.column_config.NumberColumn("Price, Rs", width="small", format="%.2f"),
    "nav": st.column_config.NumberColumn("NAV, Rs", width="small", format="%.2f"),
    "prem": st.column_config.NumberColumn("To NAV, %", width="small", format="%+.2f"),
    "usual": st.column_config.NumberColumn("Usual, %", width="small", format="%+.2f"),
    "dearer": st.column_config.NumberColumn("From usual, %", width="small", format="%+.2f"),
    "said_1": st.column_config.TextColumn("To go in 1 day", width="small"),
    "said_3": st.column_config.TextColumn("3 days", width="small"),
    "said_5": st.column_config.TextColumn("5 days", width="small"),
    "risk": st.column_config.TextColumn("Breakdown risk, 5 days"),
    "crore": st.column_config.NumberColumn("Rs crore", width="small", format="%.1f"),
    "cost": st.column_config.NumberColumn(
        "Cost, %",
        width="small",
        format="%.2f",
        help="Estimated cost of one purchase and one sale of Rs 1 lakh, from NSE's cost figures (the last we have are of December 2023) and the fund's trading since",
    ),
}


def _table(f: pd.DataFrame) -> pd.DataFrame:
    x = f.assign(
        prem=f["prem_bps"] / 100, usual=f["b_bps"] / 100, dearer=f["gap_bps"] / 100, cost=f["cost_bps"] / 100
    )
    for h in (1, 3, 5):
        x[f"said_{h}"] = [
            f"{v / 100:.1f}" if c else "" for v, c in zip(f[f"said_{h}"], f["call"], strict=True)
        ]
    x["risk"] = [f"{render.level_of(r)}, {ev.percent(r['p_5'])}" if isinstance(r["level_5"], str) else "too new" for _, r in f.iterrows()]  # fmt: skip
    x["fund"] = x["fund"] + x["mirae"].map({True: " (Mirae)", False: ""})
    return x[[c for c in COLUMNS if f["call"].any() or not c.startswith("said_")]]


def _signals(e: dict, metal: str) -> None:
    """All signals of one metal as a table; the full card of one of them below it."""
    cards = [c for c in e["signals"] if c["metal"] == metal]
    st.header(f"Signals for {metal}")
    if not cards:
        st.write(f"None. No {metal} ETF is unusually dear and the alarm is off.")
        return
    calls = [c for c in cards if c["kind"] == "premium_call"]
    other = {c["fund"]: c for c in cards if c["kind"] == "buy_other_fund"}
    for c in cards:
        if c["kind"] == "market_alarm":
            ui.signal_card(c, f"alarm_{metal}")
    if calls:
        rows = []
        for c in calls:
            o = other.get(c["fund"])
            name = c["fund"] + (" (Mirae)" if c["mirae"] else " (hardly traded)" if c["thin"] else "")
            rows.append([name, ev.pct(c["value"]), *[f"{x / 100:.1f}" for x in c["said"]], ev.percent(c["chance"][2]) if c["chance"] else "", f"{o['level']}, {ev.pct(o['value'])} less" if o else ""])  # fmt: skip
        last = "Buy candidate instead*" if metal == "gold" else "Costs less tonight* (information only)"
        ui.table(rows, ["Fund", "Dearer than usual", "Expected to go in 1 day, points", "3 days", "5 days", "Half gone in 5 days: chance", last], right=(1, 2, 3, 4, 5), own=tuple(i for i, c in enumerate(calls) if c["mirae"]))  # fmt: skip
        care = next((c["care"] for c in calls if c["care"]), "")
        if care:
            ui.write(f"<p><b>{ui.esc(care)}</b></p>")
        pick = st.selectbox(
            "Show reasons, record and past case of", [c["fund"] for c in calls], key=f"card_{metal}"
        )
        c = next(c for c in calls if c["fund"] == pick)
        ui.signal_card(c, f"call_{metal}", open_=True)
        if pick in other:
            ui.signal_card(other[pick], f"other_{metal}")


def page() -> None:
    d, e = ui.data(), ui.current()
    ui.title("All gold and silver ETFs", e["headline"])
    ui.evening_note(e)
    count = {m: sum(c["metal"] == m for c in e["signals"]) for m in ev.METALS}
    busy = max(ev.METALS, key=lambda m: count[m])  # open on the metal with more to say
    metal = st.segmented_control("Metal", list(ev.METALS), default=busy, format_func=str.capitalize, label_visibility="collapsed", key=f"metal_{e['day']:%Y%m%d}") or busy  # fmt: skip
    f = e["funds"][e["funds"]["metal"].eq(metal)]
    ui.chart(figures.strip(f, ev.OWN[metal]), "strip")
    best = ev.cheapest(e["funds"], metal)
    if best is not None:
        st.write(f"Lowest price tonight, trading costs included, among funds with Rs 1 crore a day: **{best['fund']}**, {ev.signed(best['prem_bps'])} to NAV{ev.level_with(e['funds'], best)}.")  # fmt: skip
    st.dataframe(_table(f), hide_index=True, width="stretch", column_config=COLUMNS, height=38 + 35 * len(f))
    ui.quiet("Dot = one fund, distance from its own usual level; orange = Mirae. Forecasts only for funds that are unusually dear by 1% or more. Everything smaller comes and goes." + ("" if e["is_last"] else " Prices of funds that split later are shown in today's units."))  # fmt: skip
    _signals(e, metal)
    ui.afterwards(d, e)

    st.header("The last thirty evenings")
    x = d["funds"]
    x = x[x["metal"].eq(metal) & x["date"].le(e["day"]) & x["gap_bps"].notna()]
    last = sorted(x["date"].unique())[-30:]
    x = x[x["date"].isin(last)]
    order = x.groupby("fund")["usual_crore"].last().sort_values(ascending=False).index.tolist()
    order = [ev.OWN[metal], *[f for f in order if f != ev.OWN[metal]]]
    ui.chart(figures.heat(x, order), "heat")
    ui.quiet("Red: dearer than usual. Blue: below its usual level. Mirae first, then by trading. A whole red column is market-wide stress; one red row is a problem of one fund.")  # fmt: skip
    ui.footer()
