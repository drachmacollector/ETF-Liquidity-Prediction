"""Mirae's gold and silver ETFs on one evening: how dear, what should go, how risky, what to do. The overseas ETFs are watched only."""

import numpy as np
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import figures, render
from esw.config import get_settings


def _fund(d: dict, e: dict, m: dict) -> None:
    r = m["row"]
    ui.write(f'<p><span class="who">{r["fund"]}</span> (Mirae)</p><p class="big">{ev._upper(ev.dearer(r["gap_bps"]))}</p>')  # fmt: skip
    ui.write(f"Price Rs {r['close']:.2f}, NAV Rs {r['nav']:.2f}: {r['prem_bps'] / 100:+.1f}%, usual {r['b_bps'] / 100:+.1f}%.")  # fmt: skip
    if r["call"]:
        ui.write(f"<b>Should be gone: {r['said_1'] / 100:.1f} points in 1 day, {r['said_3'] / 100:.1f} in 3, {r['said_5'] / 100:.1f} in 5.</b>")  # fmt: skip
    ui.write(render.against(m) + (f" Place {m['rank']} of {m['of']} funds by cost, trading included." if m["rank"] else ""))  # fmt: skip
    ui.write(f"Risk of a lasting breakdown within 5 days: {render.risk_text(r, True)}")
    ui.chart(figures.premium_band(render.history(d, r["instrument_id"], e["day"], 120), r["fund"], True), "band_" + r["fund"])  # fmt: skip


def _costs(e: dict, metal: str) -> None:
    f = e["funds"]
    x = f[f["metal"].eq(metal) & f["liquid"] & f["valid"]]
    if x.empty:
        st.write("No prices for this evening.")
        return
    ui.chart(figures.bars(x["fund"], 10 * x["prem_bps"], (ev.OWN[metal],), signed=True, x="Rs above (+) or below (-) the value of the metal, on Rs 1 lakh"), "cost_" + metal)  # fmt: skip


def _overseas(d: dict, e: dict) -> None:
    st.header("Mirae's overseas ETFs")
    rows = []
    for r in e["overseas"]:
        known = np.isfinite(r["prem_bps"])
        got = f"Rs {1e5 / (1 + r['prem_bps'] / 1e4):,.0f}" if known else "no NAV"
        rows.append([f"<b>{r['fund']}</b>", f"{r['prem_bps'] / 100:+.0f}%" if known else "no NAV", f"{r['b_bps'] / 100:+.0f}%", got])  # fmt: skip
    ui.table(rows, ["Fund", "Price against NAV", "Usual", "Rs 1 lakh buys shares worth"], right=(1, 2, 3))
    x = d["funds"]
    x = x[x["metal"].eq("overseas") & x["mirae"] & x["date"].le(e["day"]) & x["prem_bps"].notna()]
    ui.chart(figures.lines(x.assign(v=x["prem_bps"] / 100), "v", "fund", "Price against NAV, %"), "overseas")
    ui.quiet("Watched, nothing forecast. New units are limited by the overseas investment cap, so nobody can close this gap and it can stay for years.")  # fmt: skip


def page() -> None:
    d, e = ui.data(), ui.current()
    ui.title("Mirae's gold and silver ETFs", e["headline"])
    ui.evening_note(e)
    for c, m in zip(st.columns(2, gap="large"), e["mirae"], strict=False):
        with c:
            _fund(d, e, m)
    ui.quiet("Line: price against NAV over 120 evenings. Shaded: the fund's own usual range. A premium is called when it leaves that range and stands 1% or more above its usual level.")  # fmt: skip

    st.header("Market alarm*")
    for c, (metal, s) in zip(st.columns(2, gap="large"), e["stage"].items(), strict=True):
        with c:
            if s is None:
                st.write(f"{metal.capitalize()}: no figures for this evening.")
                continue
            ui.write(f'<p><span class="who">{metal.capitalize()} ETFs:</span> {ui.chip(s["stage"])}</p>')
            ui.write("<ul>" + "".join(f"<li>{ui.esc(r)}</li>" for r in s["reasons"]) + "</ul>")

    st.header("What to do")
    ui.table([[f"<b>{ui.esc(a)}</b>", ui.esc(b)] for a, b in e["todo"]], ["Who", "Action"])

    own = [c for c in e["signals"] if c["mirae"] or c["kind"] == "market_alarm"]
    if own:
        st.header("Signals of this evening, with reasons")
        for i, c in enumerate(own):
            ui.signal_card(c, f"own{i}", open_=i == 0)
    ui.afterwards(d, e)

    st.header("What does Rs 1 lakh cost tonight?")
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Gold ETFs")
        _costs(e, "gold")
    with right:
        st.subheader("Silver ETFs")
        _costs(e, "silver")
    ui.quiet("Closing price against NAV, funds that trade Rs 1 crore a day or more. Orange: Mirae. Trading costs come on top.")  # fmt: skip

    st.header("Why the price moved")
    for c in e["chain"]:
        ui.write(f"<p>{ui.esc(c['text'])}</p>")
    ui.quiet('World price: New York close of the evening before; later moves appear under "price in India". Any two dates: page "Why did the price move?".')  # fmt: skip

    if len(e["dates"]):
        st.header("Coming dates")
        rows = []
        for x in e["dates"].to_dict("records"):
            extra = " (expected, not announced yet)" if x["status"] == "expected" else ""
            note = "Import duty can change overnight" if x["event"] == "union_budget" else ""
            rows.append([ev.date(x["date"]), x["name"] + extra, f"{x['trading_days']}", note])
        ui.table(rows, ["Date", "Event", "Trading days until then", ""], right=(2,))
        ui.quiet(render.duty_note(e["day"], get_settings()))
    if e["overseas"]:
        _overseas(d, e)

    st.header("Take it with you")
    s = get_settings()
    a, b, c = st.columns(3)
    name = f"{e['day']:%Y-%m-%d}"
    a.download_button("Brief, one page (HTML)", render.brief_html(d, e, s), f"brief_IN_{name}.html", "text/html", width="stretch")  # fmt: skip
    b.download_button("Signal sheet (HTML)", render.sheet_html(d, e, s), f"sheet_IN_{name}.html", "text/html", width="stretch")  # fmt: skip
    c.download_button("Signals (CSV)", render.signals_table(d, e).to_csv(index=False), f"signals_IN_{name}.csv", "text/csv", width="stretch")  # fmt: skip
    ui.footer()
