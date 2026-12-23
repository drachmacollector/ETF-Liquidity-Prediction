"""Why did the ETF move differently from the world price? Any fund, any two dates. Readable without the other pages (R05, B03)."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import figures
from esw.value import price_chain as ch

MEANING = {
    "global_price": "Gold or silver in New York, in dollars.",
    "rupee": "A weaker rupee makes the same metal dearer in India.",
    "duty": "Import duty is part of every price in India. When it changes, all prices change overnight.",
    "domestic_premium": "What buyers in India pay above or below the pure import cost. It rises when metal is scarce or everybody wants it.",
    "nav_vs_spot": "How closely the fund's NAV follows metal in India: fees, and the hour at which the NAV is set.",
    "etf_premium": "What buyers on the exchange pay above or below NAV.",
}


def _presets(day: pd.Timestamp) -> dict:
    return {
        "This year": (pd.Timestamp(f"{day.year - 1}-12-31"), day),
        "Last 5 trading days": (None, day),
        "Fall of 2026": (pd.Timestamp("2026-01-29"), pd.Timestamp("2026-10-30")),
        "Silver, October 2025": (pd.Timestamp("2025-10-01"), pd.Timestamp("2025-10-15")),
        "Duty up, May 2026": (pd.Timestamp("2026-05-12"), pd.Timestamp("2026-05-13")),
    }


def _set(a, b, fund: str | None = None) -> None:
    st.session_state["chain_from"] = pd.Timestamp(a).date()
    st.session_state["chain_to"] = pd.Timestamp(b).date()
    if fund:
        st.session_state["chain_fund"] = fund


def page() -> None:
    d = ui.data()
    ui.title("Why did the price move?", "World price, rupee, duty, price in India, NAV, exchange: what each link did to the ETF. The links add up exactly.")  # fmt: skip
    x = d["chain"]
    who = d["funds"][d["funds"]["metal"].isin(ev.METALS)].drop_duplicates("instrument_id").set_index("instrument_id")[["fund", "metal"]]  # fmt: skip
    x = x[x["instrument_id"].isin(who.index)]
    names = sorted(who["fund"])
    first = [ev.OWN["gold"], ev.OWN["silver"], ev.RIVAL["gold"], ev.RIVAL["silver"]]
    names = [*first, *[n for n in names if n not in first]]
    last, chosen = x["date"].max(), ui.current()["day"]
    # a new evening on the left: this year up to that evening
    if st.session_state.get("chain_evening") != chosen:
        st.session_state["chain_evening"] = chosen
        _set(f"{chosen.year - 1}-12-31", chosen)
    a, b, c = st.columns([2, 1, 1])
    fund = a.selectbox(
        "Fund", names, key="chain_fund", format_func=lambda n: f"{n} (Mirae)" if n in ev.OWN.values() else n
    )
    i = who.index[who["fund"].eq(fund)][0]
    y = x[x["instrument_id"].eq(i)]
    start = y["date"].min()
    b.date_input("From", key="chain_from", min_value=x["date"].min().date(), max_value=last.date(), format="DD/MM/YYYY")  # fmt: skip
    c.date_input("To", key="chain_to", min_value=x["date"].min().date(), max_value=last.date(), format="DD/MM/YYYY")  # fmt: skip
    for col, (text, (p, q)) in zip(st.columns(5), _presets(chosen).items(), strict=True):
        near = y.loc[y["date"].le(chosen), "date"]
        p = near.iloc[-6] if p is None and len(near) > 5 else p if p is not None else q
        own = ev.OWN["silver"] if text.startswith("Silver") else None
        col.button(text, on_click=_set, args=(p, q, own), width="stretch")
    lo, hi = pd.Timestamp(st.session_state["chain_from"]), pd.Timestamp(st.session_state["chain_to"])
    if hi <= lo:
        st.warning("The first day must lie before the last day.")
        return ui.footer(star=False)
    if lo < start:
        st.warning(f"{fund} has a complete price chain only from {ev.date(start)} on.")
        return ui.footer(star=False)
    r = ev.chain_of(d, i, lo, hi)
    if r is None:
        st.warning("No complete figures between these two days.")
        return ui.footer(star=False)
    metal = who.at[i, "metal"]
    down = lambda v: f"{'fell' if v < 0 else 'rose'} {abs(v):.1f}%"  # noqa: E731
    ui.write(
        f'<p class="big">{metal.capitalize()} in the world {down(r["world"])}. {fund} {down(r["etf"])}.</p>'
    )
    ui.quiet(f"{ev.date(r['from'])} to {ev.date(r['to'])}.")
    fig = figures.waterfall(r)
    ui.chart(fig, "chain")
    v, total = ev.rounded(r)
    rows = [[f"<b>{ch.NAMES[k].replace(chr(10), ' ')}</b>", ui.num(x), MEANING[k]] for k, x in v.items()]
    rows.append([f"<b>{fund}</b>", f"<b>{ui.num(total)}%</b>", "Sum of the links."])
    ui.table(rows, ["Link", "Points", "What it means"], right=(1,), own=(6,))
    st.header("On the way")
    ui.chart(figures.index_lines(y, r["from"], r["to"], fund, metal), "index")
    ui.quiet("Between the green and the orange line lie the price in India against import cost, the NAV and the gap on the exchange. World price: New York close of the evening before; on a single wild day the hours in between move points from the world to India.")  # fmt: skip
    name = f"{fund}_{r['from']:%Y%m%d}_{r['to']:%Y%m%d}"
    st.download_button("Save this picture as a web page", _page(fig, r, fund, metal), f"price_chain_{name}.html", "text/html")  # fmt: skip
    return ui.footer(star=False)


def _page(fig, r: dict, fund: str, metal: str) -> str:
    """The waterfall with its sentence as one file that opens in any browser."""
    from esw.reporting.wording import DISCLAIMER

    body = fig.to_html(full_html=False, include_plotlyjs="cdn")
    return f'<!doctype html><meta charset="utf-8"><title>{fund}</title><body style="font-family:Segoe UI,Arial,sans-serif;max-width:960px;margin:2rem auto"><h1>Why did {fund} move?</h1><p>{ui.esc(ev.chain_sentence(r, fund, metal))}</p>{body}<p style="color:#666">{DISCLAIMER}</p></body>'  # fmt: skip
