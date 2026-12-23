"""US commodity ETFs as background: they work, and that is why there is little to warn of."""

import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import figures


def page() -> None:
    d, e = ui.data(), ui.current()
    x = d["us_exam"]
    n, closed = len(x), x["y"].mean()
    ui.title("US commodity ETFs", f"In the US a gap closes by itself: {100 * closed:.0f}% of {n:,} unusual gaps since 2020 were at least half gone within five trading days. Part of such a gap is only the different closing hour.")  # fmt: skip
    ui.quiet("Background, no signals. On normal days market makers create and redeem units, the metal lies in the vault and the future trades next door. That is the difference to India in a storm.")  # fmt: skip
    u = d["us"]
    u = u[u["date"].le(e["day"]) & u["prem_bps"].notna()]
    last = u.sort_values("date").groupby("fund").tail(1)
    last = last[(e["day"] - last["date"]).dt.days <= 7].sort_values(
        ["group", "fund"], ascending=[False, True]
    )
    kind = {"US_COMM_PHYS": "metal in the vault", "US_COMM_FUT": "holds futures"}
    state = lambda r: "unusual" if abs(r["z"]) >= 2 and abs(r["dev_bps"]) >= 30 else "usual"  # noqa: E731
    rows = [[f"<b>{r['fund']}</b>", kind.get(r["group"], ""), ev.date(r["date"]), f"{r['prem_bps'] / 100:+.2f}%", f"{r['b_bps'] / 100:+.2f}%", state(r)] for _, r in last.iterrows()]  # fmt: skip
    st.header(f"Up to {ev.date(e['day'])}")
    ui.table(rows, ["ETF", "Kind", "Date", "Price against NAV", "Usual", "State"], right=(3, 4))
    st.header("Price against NAV over a year")
    names = last["fund"].tolist()
    if names:
        pick = st.selectbox("ETF", names, index=names.index("SLV") if "SLV" in names else 0)
        h = u[u["fund"].eq(pick)].sort_values("date").tail(250)
        ui.chart(figures.premium_band(h, pick, False, 260), "us_band")
        ui.quiet("Shaded: usual range. In metal funds most of the daily gap is the clock: the NAV is set in the London afternoon, the ETF closes in New York hours later.")  # fmt: skip
    st.header("COMEX futures against London metal")
    a, b = st.columns(2, gap="large")
    for col, k, t in ((a, "comex_gold", "Gold"), (b, "comex_silver", "Silver")):
        with col:
            st.subheader(t)
            ui.chart(figures.off_fair(d["basis"], k, e["day"]), k)
    ui.quiet("Distance of the nearest future from metal plus T-bill interest. The two prices are set hours apart, so single days say little.")  # fmt: skip
    st.header("Since 2020, year by year")
    y = x.assign(year=x["date"].dt.year).groupby("year")["y"].agg(["size", "mean"]).reset_index()
    ui.table([[int(r["year"]), f"{int(r['size']):,}", f"{100 * r['mean']:.0f}%"] for _, r in y.iterrows()], ["Year", "Unusual gaps (every fund and day counted)", "Half gone within 5 days"], right=(1, 2))  # fmt: skip
    ui.footer(star=False)
