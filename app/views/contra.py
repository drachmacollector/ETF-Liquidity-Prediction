"""The contra trade: "this ETF is dear, I sell it, buy the future and change back. What is my possible earning?" (P24, D-091)."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import added, figures, logs
from esw.config import get_settings

STEP = {"gap": "Gap on the evening of the signal", "gap_closed": "Of it gone while the trade is open", "rest": "Future against the metal in the fund", "interest": "T-bill interest on the cash", "cost": "All trading costs", "net": "Left"}  # fmt: skip


def _range(r: pd.Series) -> str:
    return "too few cases" if pd.isna(r["low"]) else f"{r['low']:+,.0f} to {r['high']:+,.0f}"


def _row(name: str, r: pd.Series) -> list:
    return [name, int(r["episodes"]), int(r["positive"]), f"{r['rupees']:+,.0f}", _range(r), f"{r['worst episode']:+,.0f}"]  # fmt: skip


HEAD = [
    "Years",
    "Episodes",
    "With a gain",
    "Average, Rs on Rs 1 lakh",
    "Could also have been",
    "Worst episode",
]
RIGHT = (1, 2, 3, 4, 5)


def page() -> None:
    ui.title("Sell the dear ETF, buy the future: does it pay?")
    if not ui.tables_there():
        return
    ui.quiet("This page does not follow the evening chosen on the left.")
    t = added.contra()
    a, b = t[("A", "choice", "all")], t[("A", "second", "all")]
    ui.write(f'<p class="lead">Not when the trade comes a day after the signal. On Rs 1 lakh {added.rs(a["rupees"])} on average in 2015 to 2023 and {added.rs(b["rupees"])} since 2024. That is not reliably above zero.</p>')  # fmt: skip
    ui.quiet("The question: you hold a gold or silver ETF that stands 2% above its usual premium in the evening. You sell it at the next close, buy the MCX future, keep the cash in T-bills, and change back after 20 trading days. All costs are in, tax is not. The price of the future at 3:15 PM is an estimate from world prices (usually within 0.1 to 0.2%). Signals of one metal close together count as one episode.")  # fmt: skip
    rows = [_row("2015 to 2023", a), _row("2015 to 2023, gold", t[("A", "choice", "gold")]), _row("2015 to 2023, silver", t[("A", "choice", "silver")]), _row("2024 to 2026", b),
            _row("2024 to 2026, without the three storm months", t[("A", "second", "without the three storm months")]), _row("Since April 2026", t[("A", "second", "since 1 April 2026")])]  # fmt: skip
    ui.table(rows, HEAD, right=RIGHT)

    st.header("Where the money goes")
    p = added.contra_parts()
    left, right = st.columns([3, 2], gap="large")
    with left:
        ui.table([[f"<b>{STEP[k]}</b>" if k == "net" else STEP[k], *[f"{v:+,.0f}" for v in p.loc[k]]] for k in p.index], ["Rs on Rs 1 lakh", *[added.YEARS[k] for k in p.columns]], right=(1, 2), own=(len(p) - 1,))  # fmt: skip
    with right:
        q = p["choice"].drop("gap")
        names = {"gap_closed": "Gap that goes", "rest": "Future", "interest": "Interest", "cost": "Costs", "net": "Left"}  # fmt: skip
        ui.chart(figures.columns([names[k] for k in q.index], q.to_numpy(), "Rs on Rs 1 lakh", 260, ("Left",)), "contra_parts")  # fmt: skip
        ui.quiet("2015 to 2023.")
    ui.write(f"Of a gap of Rs {p.loc['gap', 'choice']:,.0f} only Rs {p.loc['gap_closed', 'choice']:,.0f} goes away while the trade is open: part of it is gone before one can sell, and a dear fund often stays a little dear. The future takes back what the cash earns. Trading costs take Rs {-p.loc['cost', 'choice']:,.0f}.")  # fmt: skip

    st.header("And on the same day?")
    x, y, z = t[("B", "choice", "2021 to 2023")], t[("B", "second", "since 1 April 2026")], t[("B", "second", "without the three best episodes, without the storms")]  # fmt: skip
    ui.write(f"Selling at the close of the same afternoon did better on paper in the older years, but it is not firm and <b>we do not recommend it</b>. In 2021 to 2023 it left {added.rs(x['rupees'])} on average, and since April 2026 there was a gain in {int(y['positive'])} of {int(y['episodes'])} episodes. For 2024 to 2026, outside the storms and without its three best episodes, it is {added.rs(z['rupees'])}.")  # fmt: skip
    with st.expander("For the quant: the same-day trade in full"):
        rows = [_row(n, t[("B", *k)]) for n, k in (("2015 to 2023", ("choice", "all")), ("2015 to 2020", ("choice", "2015 to 2020")), ("2021 to 2023", ("choice", "2021 to 2023")), ("2015 to 2023, without the three best episodes", ("choice", "without the three best episodes")), ("2015 to 2023, future 0.3% dearer", ("choice", "check: future 0.3% dearer")),
                ("2024 to 2026", ("second", "all")), ("2024 to 2026, without the three storm months", ("second", "without the three storm months")), ("the same, also without the three best episodes", ("second", "without the three best episodes, without the storms")), ("Since April 2026", ("second", "since 1 April 2026")))]  # fmt: skip
        ui.table(rows, HEAD, right=RIGHT)
        ui.quiet("It met its written mark only after two faults had been repaired with the results already seen, and small changes bring its range back below zero. An extra try, so its range is wider (98.3% instead of 95%). Rules: config/contra_rule.md; all tests: reports/contra/contra_tests.md.")  # fmt: skip

    st.header("The paper log")
    log = logs.read("paper", get_settings())
    st.write("Since 24 December 2026 the same-day trade is written down every trading day, without money and without orders. Only this can show whether there is something in it. First judgement after 10 episodes, which can take a year or more.")  # fmt: skip
    if log.empty:
        st.write("No line yet: the first one comes with the morning run after 24 December 2026.")
    else:
        last = log[log["date"].isin(sorted(log["date"].unique())[-5:])].iloc[::-1]
        ui.table([[r["date"], r["metal"], ui.esc(r["text"])] for _, r in last.iterrows()], ["Day", "Metal", "Line"])  # fmt: skip

    st.header("What helps instead")
    st.write("**A buyer** takes another fund. " + added.afternoon_sentence())
    st.write(f"**A holder** can switch into another gold ETF, a candidate only for those who pay little or no tax on the sale: after costs {added.rs(added.holder(ui.data()['value'])['rupees on 1 lakh'])} on Rs 1 lakh per episode since 2024* (page Money).")  # fmt: skip
    st.write("**The fund house** can create units: page Units needed.")
    ui.footer()
