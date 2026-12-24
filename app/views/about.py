"""How the system works, where the data come from, what did not work, and its limits."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import exam


def page() -> None:
    d, f = ui.data(), ui.facts()
    m = d["meta"]
    lost, together, busiest = exam.calls_without_result(d["calls"], pd.Timestamp(m["research_end"]))
    ui.title("How it works, and its limits")
    st.header("Words")
    ui.table(
        [
            ["Premium", "Price of the ETF above (+) or below (-) the NAV, the value of the metal in it."],
            ["Usual level", "Middle premium of the fund over the last 60 trading days, known the evening before."],
            ["Dearer than usual", "Premium minus usual level. 1% dearer: metal worth Rs 1 lakh costs Rs 1,000 more than usual."],
            ["Premium call", "The premium is unusual for this fund (twice its usual swing and outside its one-year range) and at least 1% above its usual level."],
            ["Less dear", "The premium has gone down. The ETF price can still have risen, if the metal rose more."],
            ["Usual swing", "How far the premium of a fund normally strays from its usual level, measured over the last year."],
            ["Break", "The middle fund of a metal stands 2% or more from its usual premium."],
            ["Lasting breakdown", "One fund stays 2% or more, and at least three usual swings, off for three days or longer."],
            ["Import cost", "World price times rupee times import duty."],
        ],
        ["Word", "Meaning"],
    )  # fmt: skip
    st.header("From prices to a signal")
    ui.write("""<ol>
<li><b>Every evening</b> the day's prices, NAVs, metal, currency and futures are collected, about 40 Indian gold and silver ETFs among them.</li>
<li><b>Points cards</b> turn a few plain facts into points: how fast the fund's gaps usually close, how much of the gap is new, how many other funds are dear, how dear metal is in India. Every signal shows its card.</li>
<li><b>The cards were fixed</b> before the years 2024 to 2026 were opened, and each year is judged with a card fitted on the years before it.</li>
<li><b>The signals are written into a log</b> before the next trading day opens and sent to GitHub, which notes the time of arrival itself.</li>
<li><b>At 2:32 PM</b> all gold ETFs, and all silver ETFs, are compared with each other on prices of 2:15 PM, while one can still act (page Now).</li></ol>""")  # fmt: skip
    st.header("What did not work")
    t, g = exam.failed_trades(), exam.gold_rule()

    def row(k: str) -> str:
        a, b = t[k], t[k + " calm"]
        return (
            f"{a['trades']} trades, on average Rs {a['rupees']:+,.0f} on Rs 1 lakh (it could also have been {a['low']:+,.0f} to {a['high']:+,.0f}). "
            f"Without October 2025 and February 2026: Rs {b['rupees']:+,.0f} ({b['low']:+,.0f} to {b['high']:+,.0f})."
        )

    ui.table(
        [
            ["Sell the dear ETF, hold the future instead", row("H-TRADE") + " Tested again with prices of the same hour: not reliably above zero either (page Contra trade)."],
            ["Honest chances on the risk screen", "Three written marks, all missed. A plainer way to read HIGH looks useful, but it was found after the result and has a price; only new days can prove it (page Risk screen)."],
            ["Earn the distance between two oil or gas contracts", "No pair of funds was reliably above zero (page US oil and gas ETFs)."],
            ["Create units and sell them dear", "Not reliably above zero even before costs (page Units needed)."],
            ["Trade every 2% gap", row("H-SIMPLE") + " A loss is possible without the wild months, and at Rs 10 lakh also with them."],
            ["Gold through the future, daily signal", f"{g['rule']:+.1f}% a year (it could also have been {g['low']:+.1f} to {g['high']:+.1f}): not proven. Always the future: {g['always']:+.1f}% a year."],
            ["Wait until the premium is gone", f"The premium went, but the ETF price was lower in only {100 * f['price']['ETF price lower after 5 days']:.0f}% of cases."],
            ["Name the cause of a gap", "No better than luck, so it is not shown."],
        ],
        ["Idea", "Result"],
    )  # fmt: skip
    st.header("Limits")
    ui.write(f"""<ul>
<li><b>Few storms.</b> The {f["calls"]} premium calls fall into {f["events"]} events, and two storms hold {100 * f["storm_share"]:.0f}% of the money.</li>
<li><b>It is calmer now.</b> Since NAVs are set on the Indian price (1 April 2026) large gaps have become rare.</li>
<li><b>{lost} more calls have no result,</b> {together} of them of {ev.date(busiest)}: five trading days later NSE held only its one-hour Diwali session, for which no NAV exists. The fifth day of the others lay after the end of the research data.</li>
<li><b>Not every look was the first.</b> Parts of 2024 to 2026 were known before the exam: public news about both storms, and some of our own early tables. The cards were fixed on older years all the same.</li>
<li><b>Trading costs are estimates:</b> the last NSE figures we have are of December 2023; since then the costs follow each fund's trading.</li>
<li><b>Old NAVs.</b> Days on which the NAV was not renewed are left out; such a gap closes by itself.</li>
<li><b>Closing prices and daily averages only.</b> Nobody trades exactly at them, and large orders move small funds.</li>
<li><b>Hours differ.</b> World price: New York close of the evening before. Metal in India: afternoon. MCX future: night.</li>
<li><b>Indian metal price since 23 December 2026:</b> from the jewellers' association (IBJA), moved to MCX's level, because MCX does not allow downloads. Typical difference to MCX 0.1 to 0.2%.</li></ul>""")  # fmt: skip
    st.header("Sources")
    st.write("NSE daily files, AMFI NAVs, MCX and IBJA metal prices, MCX futures files, COMEX gold and silver, USD/INR, RBI T-bill auctions, customs notifications, NSE impact cost, US issuers' NAV files. Some of these prices are free for research only: for use beyond this prototype Mirae needs its own data licences.")  # fmt: skip
    ui.quiet(f"Last evening {ev.date(m['last_evening'])}. Research data to {ev.date(m['research_end'])}. For the quant: exam {m['exam_run']}, rupees {m['value_run']}.")  # fmt: skip
    ui.footer(star=False)
