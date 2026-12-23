"""Every gold and silver ETF on one evening, and the last thirty evenings as a map."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import figures

COLUMNS = {
    "fund": st.column_config.TextColumn("Fund"),
    "close": st.column_config.NumberColumn("Price, Rs", format="%.2f"),
    "nav": st.column_config.NumberColumn("NAV, Rs", format="%.2f"),
    "prem": st.column_config.NumberColumn("Against NAV, %", format="%+.2f"),
    "usual": st.column_config.NumberColumn("Usual, %", format="%+.2f"),
    "dearer": st.column_config.NumberColumn("Dearer than usual, %", format="%+.2f"),
    "said_1": st.column_config.TextColumn("Should go in 1 day"),
    "said_3": st.column_config.TextColumn("3 days"),
    "said_5": st.column_config.TextColumn("5 days"),
    "level_5": st.column_config.TextColumn("Breakdown risk"),
    "p_5": st.column_config.NumberColumn("Chance in 5 days, %", format="%.1f"),
    "crore": st.column_config.NumberColumn("Traded, Rs crore", format="%.1f"),
    "cost": st.column_config.NumberColumn(
        "Buy and sell, %", format="%.2f", help="Measured cost of one purchase and one sale of Rs 1 lakh"
    ),
}


def _table(f: pd.DataFrame) -> pd.DataFrame:
    x = f.assign(prem=f["prem_bps"] / 100, usual=f["b_bps"] / 100, dearer=f["gap_bps"] / 100, p_5=100 * f["p_5"], cost=f["cost_bps"] / 100)  # fmt: skip
    for h in (1, 3, 5):
        x[f"said_{h}"] = [
            f"{v / 100:.1f}" if c else "" for v, c in zip(f[f"said_{h}"], f["call"], strict=True)
        ]
    x["fund"] = x["fund"] + x["mirae"].map({True: " (Mirae)", False: ""})
    return x[[c for c in COLUMNS if f["call"].any() or not c.startswith("said_")]]


def _metal(d: dict, e: dict, metal: str) -> None:
    f = e["funds"][e["funds"]["metal"].eq(metal)]
    ui.chart(figures.strip(f, ev.OWN[metal]), "strip_" + metal)
    best = ev.cheapest(e["funds"], metal)
    if best is not None:
        st.write(f"Cheapest to own after trading costs, among funds with Rs 1 crore a day: **{best['fund']}**, {best['prem_bps'] / 100:+.1f}% against NAV.")  # fmt: skip
    st.dataframe(_table(f), hide_index=True, width="stretch", column_config=COLUMNS, height=min(38 + 35 * len(f), 520))  # fmt: skip


def page() -> None:
    d, e = ui.data(), ui.current()
    ui.title("All gold and silver ETFs", e["headline"])
    ui.evening_note(e)
    gold, silver = st.tabs(["Gold", "Silver"])
    with gold:
        _metal(d, e, "gold")
    with silver:
        _metal(d, e, "silver")
    ui.quiet("Dot = one fund, distance from its own usual level; orange = Mirae. Forecasts only for funds that are unusually dear by 1% or more. Everything smaller comes and goes.")  # fmt: skip

    st.header("Signals of this evening")
    if not e["signals"]:
        st.write("None. No fund is unusually dear and the market alarm is off.")
    for i, c in enumerate(e["signals"]):
        ui.signal_card(c, f"all{i}")
    ui.afterwards(d, e)

    st.header("The last thirty evenings")
    metal = st.segmented_control("Metal", ["gold", "silver"], default="gold", format_func=str.capitalize, label_visibility="collapsed") or "gold"  # fmt: skip
    x = d["funds"]
    x = x[x["metal"].eq(metal) & x["date"].le(e["day"]) & x["gap_bps"].notna()]
    last = sorted(x["date"].unique())[-30:]
    x = x[x["date"].isin(last)]
    order = x.groupby("fund")["usual_crore"].last().sort_values(ascending=False).index.tolist()
    order = [ev.OWN[metal], *[f for f in order if f != ev.OWN[metal]]]
    ui.chart(figures.heat(x, order), "heat")
    ui.quiet("Red: dearer than usual. Blue: less dear. Mirae first, then by trading. A whole red column is market-wide stress; one red row is a problem of one fund.")  # fmt: skip
    ui.footer()
