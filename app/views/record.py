"""Track record: the exam years, the days after, and the live log, kept apart (G6, B01)."""

import pandas as pd
import streamlit as st
import ui

from esw.brief import evening as ev
from esw.brief import exam, figures, logs, scorecard
from esw.config import get_settings


def _live(d: dict) -> None:
    st.header("Live log: written before the outcome")
    r = scorecard.build(d)
    v = r["evenings"]["log"].value_counts()
    if not len(r["evenings"]):
        st.write(f"The live test begins with the evening of {ev.date(scorecard.START)}. The last complete evening is {ev.date(r['last'])}, so there is nothing to judge yet.")  # fmt: skip
    else:
        st.write(f"Since {ev.date(scorecard.START)}: {ev._plural(int(v.get('in time', 0)), 'evening')} written in time, {v.get('late', 0)} late, {v.get('missing', 0)} missing.")  # fmt: skip
    _summary(scorecard.summary(r, True))
    ui.quiet("Every evening the signals are written into a file and sent to GitHub, which notes the time of arrival itself. Only lines written before 8:00 AM of the next trading day count here. First judgement after 20 calls in 5 events, 5 alarms, 10 episodes; until then these are counts.")  # fmt: skip
    st.header("17 November to 22 December 2026: written late")
    st.write("The rules were not chosen on these days, but the lines were written when the outcome could have been known. They are no proof.")  # fmt: skip
    _summary(scorecard.summary(r, False))


def _all_logs() -> None:
    """The scorecard over all five logs (P27)."""
    r = ui.live_logs()
    st.header("All five live logs")
    t = logs.counts(r["states"])
    ui.table([[ui.esc(x["log"]), x["since"], x["in time"], x["partly"], x["late"], x["not possible"], x["missing"], x["still to come"], x["most in a row"]] for _, x in t.iterrows()],
             ["Log", "Since", "In time", "Partly", "Late", "No answer", "Missing", "To come", "In a row"], right=(2, 3, 4, 5, 6, 7, 8))  # fmt: skip
    st.write(logs.gaps(r["states"]))
    x = r["outcomes"]
    x = x[x["log"].ne(logs.NAMES["evening"])]
    ui.table([[ui.esc(v["log"]), ui.esc(v["signal"]), v["said"], v["judged"], v["right"], ui.esc(v["result"]), ui.esc(v["first judgement after"])] for _, v in x.iterrows()],
             ["Log", "Signal", "Said", "Judged", "Right", "Result", "First judgement after"], right=(2, 3, 4))  # fmt: skip
    ui.quiet("The evening signals stand in the section above. The paper log and the corrected chances are trials and recommend nothing. Counts, not results.")  # fmt: skip
    st.subheader("NSE's live fund value against the NAV")
    st.write(logs.value_sentence(r["values"]))
    v = r["values"].tail(10)
    p = lambda z, k, none="": none if pd.isna(z) else f"{z:{k}}"  # noqa: E731
    if len(v):
        ui.table([[ev.date(z.date), z.fund, p(z.live, ".2f", "none"), p(z.nav, ".2f", "not out yet"), p(z.live_off, "+.2f"), p(z.estimate, ".2f", "empty"), p(z.estimate_off, "+.2f")] for z in v.itertuples()],
                 ["Afternoon", "Fund", "NSE's live value, Rs", "NAV of the day, Rs", "Off by, %", "Our estimate, Rs", "Off by, %"], right=(2, 3, 4, 5, 6))  # fmt: skip
        ui.quiet("Part of the difference is the metal's own move between 2:32 PM and the hour of the NAV.")


def _summary(t: pd.DataFrame) -> None:
    ui.table([[x["signal"], x["said"], x["judged"], x["right"], x["open"], x["result"], "yes" if x["enough"] else "too early"] for _, x in t.iterrows()],
             ["Signal", "Said", "Judged", "Right", "Open", "Result", "Enough to judge"], right=(1, 2, 3, 4))  # fmt: skip


def _own(d: dict) -> None:
    """Mirae's two funds and the breakdown card: the one hit and all evenings on which it stood high."""
    st.header("Mirae's two funds and the risk screen")
    for x in exam.own_breakdowns(d, pd.DatetimeIndex(d["days"]["date"])):
        n = len(x["cases"])
        ui.write(f"<b>{x['fund']}</b>: {n or 'no'} lasting breakdown{'' if n == 1 else 's'} in the exam years. The card stood at HIGH on {x['high']} and at WATCH on {x['watch']} of {x['all']:,} evenings.")  # fmt: skip
        for c in x["cases"]:
            w = c["evenings"]
            path = ", ".join(f"{ev.date(t)} {ev.percent(p)} {lev}" for t, p, lev in zip(w.index, w["p_5"], w["level_5"], strict=True))  # fmt: skip
            ui.write(f"{ev.date(c['first'])} to {ev.date(c['last'])}, up to {abs(c['largest']) / 100:.1f}% {'above' if c['largest'] > 0 else 'below'} the usual level. The five evenings before: {path}.")  # fmt: skip
    v2 = get_settings().params_v2
    h = exam.high_evenings(d, v2.THR_HIGH["IN"][5])
    n = lambda metal, days: f"{h.at[(metal, days), 'followed']} of {h.at[(metal, days), 'evenings']}"  # noqa: E731
    ui.write(f"<b>All funds at HIGH</b>: in silver a lasting breakdown followed in {n('silver', 'all')} cases (one fund on one evening), {n('silver', 'storms')} in the two storms and {n('silver', 'outside')} outside them. In gold in {n('gold', 'all')}: {n('gold', 'storms')} and {n('gold', 'outside')}.")  # fmt: skip
    ui.quiet("This card was fixed before the exam years were opened. It gives the chance of a breakdown, not its direction, and it can fall back for an evening just before one starts. Most evenings at HIGH were not followed by a lasting breakdown: a storm can also be over within two days.")  # fmt: skip


def page() -> None:
    d, f, t = ui.data(), ui.facts(), ui.data()["value"]
    ui.title("Track record", f"{round(f['right'] * f['calls'])} of {f['calls']} called premiums were lower five trading days later, Mirae's two funds {round(f['mirae_right'] * f['mirae_calls'])} of {f['mirae_calls']}.")  # fmt: skip
    ui.quiet(f"Exam years: January 2024 to 16 November 2026. The {f['calls']} calls fall into {f['events']} separate events. The forecasts come from cards that were fixed before these years were opened; the size forecast and the 1% limit were set later.")  # fmt: skip

    ui.fixed_period("The exam results")
    st.header("Premium calls in the exam years")
    ui.chart(figures.path(t["path"].loc[-5:10], int(t["path"].loc[0, "cases"])), "path")
    ui.quiet("After the fifth day the average falls below the usual level: in both storms premiums turned into discounts.")  # fmt: skip
    c = t["call_days_ahead"]
    ui.table([[f"{h} trading day{'s' if h > 1 else ''} later", f"{int(c.loc[h, 'cases'])}", f"{100 * c.loc[h, 'came down']:.0f}%", f"{c.loc[h, 'dearer by'] / 100:.1f}%", f"{c.loc[h, 'said'] / 100:.1f}", f"{c.loc[h, 'fell by'] / 100:.1f}"] for h in (1, 3, 5)],
             ["", "Calls", "Less dear", "Dearer than usual", "Said, points", "Went, points"], right=(1, 2, 3, 4, 5))  # fmt: skip
    p = f["price"]
    st.write(f"**Less dear is not cheaper.** In the five days after a call NAV rose {p['NAV, %']:.1f}% on average and the ETF {p['ETF price, %']:.1f}%. The ETF price itself was lower in only {100 * p['ETF price lower after 5 days']:.0f}% of cases.")  # fmt: skip
    st.write(f"**Without our filter**, on every day a fund was 1% dear: {100 * f['plain']['came down']:.0f}% came down.")  # fmt: skip
    s = t["call_by_stage"]
    rows = [[n, f"{int(s.loc[k, 'cases'])}", f"{100 * s.loc[k, 'came down']:.0f}%", f"{s.loc[k, 'dearer by'] / 100:.1f}%", f"{s.loc[k, 'fell by'] / 100:.1f}"] for k, n in (("calm", "Calm market"), ("PRESSURE", "Pressure was on"), ("ALARM", "Alarm was on"))]  # fmt: skip
    ui.table(rows, ["State of the market", "Calls", "Came down", "Dearer than usual", "Went in 5 days, points"], right=(1, 2, 3, 4))  # fmt: skip
    ui.quiet("While pressure builds, do not count on a quick fall. " + f"TATSILV makes most of the difference: without it {100 * f['pressure_rest']['came down']:.0f}% of {int(f['pressure_rest']['cases'])} calls came down.")  # fmt: skip
    with st.expander("By fund"):
        x = t["call_by_fund"].reset_index(names="fund")
        ui.table([[r["fund"] + (" (Mirae)" if r["mirae"] else ""), int(r["cases"]), f"{100 * r['came down']:.0f}%", f"{r['dearer by'] / 100:.1f}%", f"{r['said'] / 100:.1f}", f"{r['fell by'] / 100:.1f}"] for _, r in x.iterrows()],
                 ["Fund", "Calls", "Came down", "Dearer than usual", "Said, points", "Went, points"], right=(1, 2, 3, 4, 5), own=tuple(i for i, m in enumerate(x["mirae"]) if m))  # fmt: skip
    with st.expander(f"Every call that was wrong ({len(t['call_wrong'])})"):
        ui.table([[ev.date(r["date"]), r["fund"], f"{r['size'] / 100:.1f}%", f"{r['said'] / 100:.1f}", f"{-r['fell'] / 100:+.1f}", r["stage"]] for _, r in t["call_wrong"].iterrows()],
                 ["Evening", "Fund", "Dearer than usual", "Should go, points", "Premium after 5 days, points", "Market"], right=(2, 3, 4))  # fmt: skip

    st.header("Warnings of lasting breakdowns in the exam years")
    w = exam.warnings()
    name = {"final": "Our card", "B3": "Simple method"}
    ui.table([[name[r["method"]], r["level"], f"{int(r['warned'])} of {int(r['breakdowns'])}", f"{100 * r['followed']:.0f}%", f"{100 * r['all_days']:.1f}%"] for _, r in w.iterrows()],
             ["Method", "Level or higher", "Breakdowns warned", "Evenings at this level followed by one", "Any evening"], right=(2, 3, 4))  # fmt: skip
    _own(d)
    _live(d)
    _all_logs()
    ui.footer()
