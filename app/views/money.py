"""What premiums cost buyers, what another fund would have saved, and a calculator for one purchase (G3)."""

import numpy as np
import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import figures
from esw.value import overpaid as op


def _calculator(d: dict, e: dict) -> None:
    st.header("What did this purchase cost?")
    f = d["funds"][d["funds"]["metal"].isin(ev.METALS)]
    names = [ev.OWN["gold"], ev.OWN["silver"], *sorted(set(f["fund"]) - set(ev.OWN.values()))]
    a, b, c = st.columns(3)
    fund = a.selectbox(
        "Fund", names, index=names.index("TATSILV") if "TATSILV" in names else 0, key="calc_fund"
    )
    day = b.date_input("Day of purchase", pd.Timestamp("2025-10-14").date(), min_value=f["date"].min().date(), max_value=ev.last_evening(d).date(), format="DD/MM/YYYY", key="calc_day")  # fmt: skip
    amount = c.number_input("Amount, Rs", 1_000, 100_000_000, 100_000, 10_000, key="calc_amount")
    x = f[f["fund"].eq(fund) & f["date"].le(pd.Timestamp(day)) & f["avg"].notna() & f["nav"].notna()]
    if x.empty:
        st.write("No trading of this fund up to that day.")
        return
    r = x.iloc[-1]
    same = f[f["date"].eq(r["date"]) & f["metal"].eq(r["metal"]) & f["avg"].notna() & f["prem_bps"].notna() & f["usual_crore"].ge(op.LIQUID_CRORE)]  # fmt: skip
    worth = amount * r["nav"] / r["avg"]  # metal in the units bought
    over = amount - worth
    ui.write(
        f'<p class="big">Rs {abs(over):,.0f} {"more" if over > 0 else "less"} than the metal in it was worth</p>'
    )
    ui.write(f"For Rs {amount:,.0f} the buyer got units with a NAV of Rs {worth:,.0f}.")
    ui.write(f"{ev.date(r['date'])}: {fund} traded at Rs {r['avg']:.2f} on average, its NAV was Rs {r['nav']:.2f} ({100 * (r['avg'] / r['nav'] - 1):+.1f}%). Its usual premium: {r['b_bps'] / 100:+.1f}%.")  # fmt: skip
    if len(same) > 1:
        p = (same["avg"] / same["nav"] - 1).to_numpy()
        k = same.iloc[int(np.argmin(p))]
        gain = amount - worth * k["avg"] / k["nav"]  # the same metal bought through the other fund
        if k["fund"] != fund and gain > 0:
            ui.write(f"The lowest price against NAV that day: <b>{k['fund']}</b> at {100 * (k['avg'] / k['nav'] - 1):+.1f}%, the same metal would have cost Rs {gain:,.0f} less there, before trading costs.")  # fmt: skip
    if bool(r["nav_old"]):
        st.write("Careful: the NAV of that day was not renewed, so the difference says little.")
    ui.quiet(
        "Average traded price of the day. Prices of funds that split later are shown in today's units. The pages of an evening use the closing price instead. A look back, not advice."
    )


def page() -> None:
    d, e, f, t = ui.data(), ui.current(), ui.facts(), ui.data()["value"]
    ui.title("What premiums cost", "Most of the money is lost in a few storms. A buyer of gold can save a part of it by taking another fund*.")  # fmt: skip
    ui.fixed_period("The sums")
    a, b, c = st.columns(3, gap="large")
    with a:
        ui.stat(f"Rs {round(f['overpaid'], -2):,.0f} crore", f"paid too much by buyers of gold and silver ETFs, January 2024 to 16 November 2026, on Rs {f['traded'] / 1e5:.1f} lakh crore traded")  # fmt: skip
    with b:
        ui.stat(
            f"{100 * f['storm_share']:.0f}%",
            "of it in two storms: October 2025, and January and February 2026",
        )
    with c:
        k = f["buyer"]
        ui.stat(f"Rs {round(k['rupees on 1 lakh'], -1):,.0f}", f"better on Rs 1 lakh with another gold ETF* when the wanted one was 2% dear, after costs; better in {int(k['better'])} of {int(k['events'])} episodes")  # fmt: skip

    st.header("When was it paid?")
    m = t["money_by_month"].sort_index()
    names = [f"{pd.Period(x).strftime('%b %y')}" for x in m.index]
    big = [n for n, v in zip(names, m.index, strict=True) if str(v) in ("2025-10", "2026-01", "2026-02")]
    ui.chart(figures.columns(names, m["overpaid"], "Rs crore paid too much", highlight=big), "months")
    ui.quiet(f'"Too much": bought 0.5% or more above NAV plus the fund\'s usual premium, at the average price of the day. What buyers overpaid, sellers received; sellers in turn gave away Rs {round(f["given"], -2):,.0f} crore on days with a discount. Blue: the two storms.')  # fmt: skip

    st.header("Which fund cost its buyers how much?")
    x = t["money_funds"]
    x = x[x["crore"] >= 1000]
    left, right = st.columns(2, gap="large")
    for col, metal in ((left, "gold"), (right, "silver")):
        with col:
            st.subheader(f"{metal.capitalize()} ETFs")
            y = x[x["metal"].eq(metal)]
            ui.chart(figures.bars(y["fund"], 1000 * y["per_100_rupees"], (ev.OWN[metal],), x="Rs paid too much on every Rs 1 lakh traded"), "fund_" + metal)  # fmt: skip
    ui.quiet("Funds with at least Rs 1,000 crore traded since January 2024. Orange: Mirae.")

    st.header("What to do, and how it went")
    g, h, o, q = f["buyer"], f["holder"], f["buyer_old"], f["holder_old"]
    rs = lambda v: ui.num(v, -1)  # noqa: E731
    ui.table(
        [
            ["<b>Buyer of gold</b>", "The ETF you want is 2% dearer than usual: buy candidate is the cheapest liquid gold ETF instead*", rs(g["rupees on 1 lakh"]), f"{int(g['better'])} of {int(g['events'])}", f"{rs(o['rupees on 1 lakh'])}, {int(o['better'])} of {int(o['events'])}"],
            ["<b>The same, bought a day later</b>", "", rs(g["bought a day later"]), "", rs(o["bought a day later"])],
            ["<b>Holder of gold</b>", "Your ETF is 2% dearer than usual: switch candidate, only for those who pay little or no tax on the sale*", rs(h["rupees on 1 lakh"]), f"{int(h['better'])} of {int(h['events'])}", f"{rs(q['rupees on 1 lakh'])}, {int(q['better'])} of {int(q['events'])}"],
        ],
        ["Who", "Action", "Rs on Rs 1 lakh, 2024 to 2026", "Episodes better", "2010 to 2023"], right=(2, 3, 4),
    )  # fmt: skip
    z = t["other_fund"].set_index(["metal", "years", "who"]).loc[("silver", "2024 to 2026", "buyer")]
    ui.quiet(f"After 20 trading days, trading costs deducted, order of Rs 1 lakh. In silver the same rule was better in only {int(z['better'])} of {int(z['events'])} episodes, so there it is information only. Waiting for the premium to go did not pay either: after a call the ETF price itself was lower in only {100 * f['price']['ETF price lower after 5 days']:.0f}% of cases, because the metal rose.")  # fmt: skip

    st.header("Mirae against its rivals, both ways")
    w = t["money_mirae_against"]
    ui.table([[r["Mirae"], r["rival"], rs(r["rival dear: middle"]), rs(r["Mirae dear: middle"]), rs(r["all days: middle"])] for _, r in w.iterrows()],
             ["Mirae", "Rival", "Day after the rival was 1% dear", "Day after Mirae was 1% dear", "All days"], right=(2, 3, 4))  # fmt: skip
    ui.quiet("Rs more (+) or less (-) metal for Rs 1 lakh in Mirae's fund than in the rival, typical day. Both sides belong together: each alone would favour somebody.")  # fmt: skip
    _calculator(d, e)
    ui.footer()
