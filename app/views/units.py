"""How many new units would have calmed Mirae's two funds (P24 part B, F108). For the product head."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import added
from esw.brief import evening as ev
from esw.config import get_settings

WHO = {"block": "Size of a block", "who": "Who may deal directly", "price": "At which price", "charges": "Charges", "when_not": "When not", "arrival": "When the units arrive", "cut_off": "Cut-off time"}  # fmt: skip


def _span(a: float, b: float, digits: int = 0) -> str:
    x, y = f"{a:,.{digits}f}", f"{b:,.{digits}f}"
    return x if x == y else f"{x} to {y}"


def _facts(n: pd.DataFrame, fund: str) -> None:
    f = added.units_facts(n, fund)
    w = f["worst"]
    metal = "gold" if fund == "GOLDETF" else "silver"
    a, b, c = st.columns(3, gap="large")
    with a:
        ui.stat(f"{f['one']} of {f['quiet']}", f"dear days up to the end of 2024 on which one block ({f['block_kg']} kg of {metal}) was enough. Since 2025: {f['late_one'] or 'none'} of {f['late']}")  # fmt: skip
    with b:
        ui.stat(f"{f['days']} days", f"on which {fund} closed 1% or more above its value. The last one: {ev.date(f['last'])}")  # fmt: skip
    with c:
        ui.stat(f"{_span(w['kg_least'], w['kg_most'])} kg", f"needed on the worst day, {ev.date(w['date'])}, when the price stood {w['gap'] / 100:.1f}% above value: Rs {_span(w['crore_least'], w['crore_most'], 1 if w['crore_most'] < 10 else 0)} crore")  # fmt: skip


def page() -> None:
    ui.title("Units needed", "Up to 2024 one block of new units would mostly have brought Mirae's funds to within 0.5% of their value. Since 2025 one block was never enough.")  # fmt: skip
    if not ui.tables_there():
        return
    ui.quiet("This page does not follow the evening chosen on the left.")
    ui.quiet("For every day on which the fund closed 1% or more above its value (the dearer of NAV and metal), this is the new metal that would have brought the gap down to 0.5%. Two rough ways, the order book and a whole day's trading, give a lower and an upper figure. A crowd that goes on buying needs more.")  # fmt: skip
    n = added.units()
    fund = st.radio("Fund", ["GOLDETF", "SILVERAG"], horizontal=True, key="units_fund", label_visibility="collapsed")  # fmt: skip
    _facts(n, fund)
    x = n[n["fund"].eq(fund)].sort_values("date", ascending=False)
    st.header("Month by month")
    rows = []
    for m, g in sorted(x.groupby(x["date"].dt.to_period("M")), reverse=True):
        w = g.loc[g["gap"].idxmax()]
        rows.append([f"{m.to_timestamp():%b} {m.year}".replace(" ", "&nbsp;"), len(g), f"{w['date'].day} {w['date']:%b}: {w['gap'] / 100:.1f}%", _span(w["kg_least"], w["kg_most"]), _span(g["kg_least"].median(), g["kg_most"].median()), _span(g["crore_least"].median(), g["crore_most"].median(), 1), f"{g['crore'].sum():,.1f}"])  # fmt: skip
    ui.table(rows, ["Month", "Dear days", "Worst day", "Kg, worst day", "Kg, middle day", "Rs crore, middle day", "Traded, Rs crore"], right=(1, 2, 3, 4, 5, 6))  # fmt: skip
    f = added.units_facts(n, fund)
    ui.write(f"<b>What it says.</b> Up to 2024 the gap was mostly smaller than one block. But on {f['thin']} of those {f['one']} days the whole day's trading in the fund was worth less than one block, so a dealer would have been left with most of it. That may be why nobody closed such small gaps. In a storm many blocks are needed, and metal can be hard to get.")  # fmt: skip
    ui.quiet("On 23 July 2024 the import duty was cut during the day, so price and value of that day do not describe the same moment. Worst day: price above value. Traded: on the dear days together. The table ends on 16 November 2026.")  # fmt: skip
    with st.expander("Every dear day"):
        ui.table([[ev.date(r["date"]), f"{r['close']:.2f}", f"{r['gap'] / 100:.1f}%", _span(r["kg_least"], r["kg_most"]), _span(r["crore_least"], r["crore_most"], 1), f"{r['crore']:,.1f}"] for _, r in x.iterrows()],
                 ["Day", "Closing price, Rs", "Above value", "Kg", "Rs crore", "Traded that day, Rs crore"], right=(1, 2, 3, 4, 5))  # fmt: skip

    st.header("Can a market maker earn by it?")
    u = added.units_paper()
    ui.write(f"Not reliably, on public prices. A gap seen before 3:00 PM is mostly gone at the close: in 2015 to 2023 on average {added.rs(u['rupees'])} on Rs 1 lakh <b>before</b> all costs, and it could also have been {u['low']:+,.0f} to {u['high']:+,.0f}. A dealer who sees both prices live may do better; we cannot show it.")  # fmt: skip

    st.header("The rules for new units")
    r = pd.read_csv(get_settings().path("reference") / "creation_rules_in.csv")
    r = r[r["fund"].eq(fund) & r["topic"].isin(WHO)]
    ui.table([[f"<b>{WHO[x['topic']]}</b>", ui.esc(x["rule"]), pd.Timestamp(x["document_date"]).strftime("%b %Y")] for _, x in r.iterrows()], ["", "What the scheme document says", "As of"])  # fmt: skip
    ui.footer(star=False)
