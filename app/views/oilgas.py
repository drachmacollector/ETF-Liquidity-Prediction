"""US oil and gas ETFs: why USO, BNO and UNG do not follow the price in the news, and how far they should fall behind (P26, D-094)."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import added, figures, logs
from esw.brief import evening as ev
from esw.config import get_settings
from esw.oilgas import now, split
from esw.oilgas.live import WHAT

NEWS = {"USO": "oil", "BNO": "Brent oil", "UNG": "gas"}
MEANING = {
    "oil": "The price in the news: the futures contract that ends next.",
    "contracts_change": "Every month the fund leaves the ending contract for the next one. If the next one is dearer, the price in the news jumps up to it and the fund does not. If it is cheaper, the fund runs ahead.",
    "interest": "The fund keeps its money in US T-bills and earns their interest.",
    "fee": "Fee and costs of the fund.",
    "rest": "What nobody can explain. Known only where prices of the single contracts exist.",
    "gap": "The ETF's own premium, and the hour and a half between the settlement (2:30 PM in New York) and the close.",
}  # fmt: skip
PRESETS = {
    "This year": ("USO", None, None),
    "USO, 2009": ("USO", "2009-01-02", "2009-12-31"),
    "USO, early 2016": ("USO", "2016-02-08", "2016-03-08"),
    "UNG, 2020": ("UNG", "2019-12-31", "2020-12-31"),
    "UNG, autumn 2024": ("UNG", "2024-10-15", "2024-11-12"),
}


@st.cache_data(max_entries=2, show_spinner=False)
def _table(changed: float) -> pd.DataFrame:
    return now.load(get_settings())


def _data() -> pd.DataFrame:
    p = get_settings().root / now.FILE
    return _table(p.stat().st_mtime if p.exists() else 0.0)


def _set(fund: str, a, b) -> None:
    st.session_state["og_fund"] = fund
    st.session_state["og_from"], st.session_state["og_to"] = pd.Timestamp(a).date(), pd.Timestamp(b).date()


def _split(x: pd.DataFrame) -> None:
    st.header("Any two dates")
    first, last = x["date"].min(), x["date"].max()
    year = pd.Timestamp(f"{last.year - 1}-12-31")
    if "og_from" not in st.session_state:
        _set("USO", year, last)
    a, b, c = st.columns([2, 1, 1])
    fund = a.selectbox("Fund", list(WHAT), key="og_fund", format_func=lambda f: f"{f}: {WHAT[f]}")
    b.date_input("From", key="og_from", min_value=first.date(), max_value=last.date(), format="DD/MM/YYYY")
    c.date_input("To", key="og_to", min_value=first.date(), max_value=last.date(), format="DD/MM/YYYY")
    for col, (text, (f, p, q)) in zip(st.columns(len(PRESETS)), PRESETS.items(), strict=True):
        col.button(text, on_click=_set, args=(fund if p is None else f, p or year, q or last), width="stretch")  # fmt: skip
    d = x[x["fund"].eq(fund)].set_index("date").sort_index()
    lo, hi = (d.index[d.index <= pd.Timestamp(st.session_state[k])] for k in ("og_from", "og_to"))
    if not len(lo) or not len(hi):
        st.warning(f"{fund} has complete prices only from {ev.date(d.index[0])} on.")
        return
    lo, hi = lo[-1], hi[-1]
    if lo >= hi:
        st.warning("The first day must lie before the last day.")
        return
    t = split.split(d, lo, hi)
    v, end = split.printed(t)
    known = t.attrs["from_prices"] > 0.9
    if not known:
        v["contracts_change"] = round(v["contracts_change"] + v.pop("rest"), 1)
    word = lambda z: f"{'rose' if z >= 0 else 'fell'} {abs(z):.1f}%"  # noqa: E731
    ui.write(f'<p class="big">{NEWS[fund].capitalize()} in the news {word(t["pct"].iloc[0])}. {fund} {word(end)}.</p>')  # fmt: skip
    ui.quiet(f"$100 in {fund}, {ev.date(lo)} to {ev.date(hi)}.")
    names = split.NAMES | {"oil": "Price in the news"}
    short = {"oil": "Price in<br>the news", "contracts_change": "Change of<br>contracts", "interest": "Interest", "fee": "Fee", "rest": "Rest", "gap": "Price against<br>value"}  # fmt: skip
    ui.chart(figures.money_steps([short[k] for k in v], list(v.values()), end), "oilgas_split")
    rows = [[f"<b>{names[k]}</b>", ui.num(m), MEANING[k]] for k, m in v.items()]
    rows.append([f"<b>{fund}</b>", f"<b>{ui.num(end)}</b>", "Sum of the steps: the ETF's own closing prices."])  # fmt: skip
    ui.table(rows, ["Step", "Dollars on $100", "What it means"], right=(1,), own=(len(rows) - 1,))
    how = "The change of contracts is computed from the prices of the single contracts." if known else "For these days there are no free prices of the single contracts, or the fund held several months at once. The change of contracts is then what the fund's NAV leaves after price, interest and fee, so there is no rest."  # fmt: skip
    ui.quiet(how + " The steps are taken one after the other, so the size of a step depends on what came before it. Rounded so that the steps add up.")  # fmt: skip


def _lines() -> None:
    st.header("How far will it fall behind in the next 20 trading days?")
    x = logs.read("oilgas", get_settings())
    if x.empty:
        st.write("The first lines come with the morning run after the US trading day of 24 December 2026.")
    else:
        last = x[x["date"].eq(x["date"].max())]
        rows = [[f"<b>{r['fund']}</b>", r["near_price"] or "none", r["then_price"] or "none", f"{float(r['said_pct']):+.1f}" if r["said_pct"] else "not possible", ui.esc(r["text"])] for _, r in last.iterrows()]  # fmt: skip
        ui.table(rows, ["Fund", "Contract in the news now, $", "Contract in the news then, $", "Falls behind by, points", "In words"], right=(1, 2, 3))  # fmt: skip
        ui.quiet(f"Settlements of {ev.date(last['date'].iloc[0])}. A minus means: does better than the price in the news. No order and no buy or sell signal.")  # fmt: skip
    ui.quiet("Points of log percent, close to normal percent for small figures. Nothing is estimated: the distance between two contracts today, less interest, plus the fee. It does not say where oil or gas goes.")  # fmt: skip

    st.header("How good is this forecast?")
    f, done = added.oilgas(), added.oilgas_already()
    g2 = f[("UNG", "E2")]
    g, u1, u2, b = f[("UNG", "E1")], f[("USO", "E1")], f[("USO", "E2")], f[("BNO", "E2")]
    row = lambda name, r, note: [name, r["cases"], f"{r['error']:.2f}", f"{r['simple error']:.2f}", note]  # noqa: E731, E501
    rows = [
        row("<b>UNG</b>, January 2020 to March 2024", g, f"When it said 1% or more, the fund fell behind by {g['smallest']:.1f}% or more in all {g['came true']} months, by 1% or more in {g['one_or_more']}"),
        row("<b>UNG</b>, since April 2024", g2, f"Only {g2['cases']} months, larger misses, still far better than the simple method"),
        row("<b>USO</b>, January 2020 to March 2024", u1, "Mark missed: USO held several months at once"),
        row("<b>USO</b>, since April 2024", u2, f"Easier than it looks: on the day of the forecast USO had already changed {done['2024 and 2025']:.0f}% (2024, 2025) and {done['2026']:.0f}% (2026) of its money"),
        row("<b>BNO</b>, since August 2023", b, "Never said 1% or more behind, so no warning could be tested"),
    ]  # fmt: skip
    ui.table(rows, ["Fund and years", "Months", "Average miss, points", "Best simple method", "To keep in mind"], right=(1, 2, 3))  # fmt: skip
    ui.write(f"<b>For a holder of UNG</b> this is a real warning of a cost still to come: average miss {g['error']:.1f} points against {g['simple error']:.1f} up to March 2024, {g2['error']:.1f} against {g2['simple error']:.1f} since. <b>For USO</b> since 2024 it says mostly that the price in the news is about to switch to a contract the fund already holds.")  # fmt: skip

    st.header("Can one earn the difference?")
    p = added.pair()
    ui.write(f"No. Selling the near fund and buying the 12-month fund when the distance is 1% or more left {p['oil']['net']:+.2f}% a month in oil (it could also have been {p['oil']['low']:+.2f} to {p['oil']['high']:+.2f}) and {p['gas']['net']:+.2f}% in gas ({p['gas']['low']:+.2f} to {p['gas']['high']:+.2f}) up to 2019, after costs. No rule we tried was reliably above zero, in oil or in gas.")  # fmt: skip


def page() -> None:
    ui.title("Why do USO, BNO and UNG not follow the price in the news?", "They hold futures and change them every month. The split for any two dates, and how far each fund should fall behind next.")  # fmt: skip
    if not ui.tables_there():
        return
    ui.quiet("This page does not follow the evening chosen on the left.")
    _split(_data())
    _lines()
    ui.quiet("Prices from Yahoo are free for research only. Fund companies: USCF (USO, BNO, UNG).")
    ui.footer(star=False)
