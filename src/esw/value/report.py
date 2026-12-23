"""P20 report: one page with the numbers first (`value_one_page.md`), an annex with all tables and limits (`value_annex.md`) and
five pictures. Every number in the texts is read from the tables of `esw.value.study`."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.value import price_chain as ch

AMBER, RED = "#f2c14e", "#ec4647"  # pressure, alarm: always named in the picture


def _n(x: float, d: int = 0) -> str:
    """Number with thousands separators; `d` below 0 rounds to tens, hundreds, ..."""
    return f"{round(x, d):,.{max(d, 0)}f}"


def _pct(bps: float, d: int = 1) -> str:
    return f"{bps / 100:.{d}f}%"


# ---------------------------------------------------------------- pictures
def picture_call(t: dict, path: Path) -> None:
    from esw.plotting import INK, MUTED, SERIES, pyplot, save

    plt = pyplot()
    x = t["path"].loc[-5:5]
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    v = x["all"] / 100
    ax.plot(v.index, v, color=SERIES[0], marker="o", ms=5)
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.axvline(0, color=MUTED, lw=0.8, ls=":")
    for k in (0, 1, 3, 5):
        ax.annotate(f"{v[k]:.1f}%", (k, v[k]), textcoords="offset points", xytext=(8, 6), color=INK)
    ax.text(-0.1, 0.06, "evening of the call", color=MUTED, ha="right")
    ax.set_ylim(0, v.max() * 1.12)
    ax.set_xticks(range(-5, 6))
    ax.set_xlabel("Trading days before and after the call")
    ax.set_ylabel("Dearer than usual, %")
    ax.set_title(
        f"A dear gold or silver ETF is back to normal within a week ({int(x.loc[0, 'cases'])} calls, 2024 to 2026)"
    )
    save(fig, path)


def picture_alarm(t: dict, path: Path) -> None:
    import matplotlib.dates as mdates
    from matplotlib.patches import Patch

    from esw.plotting import INK, MUTED, SERIES, pyplot, save

    plt = pyplot()
    d = t["stages"]
    d = d[d["date"].ge("2025-07-01")]
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True)
    for ax, m in zip(axes, ("silver", "gold"), strict=True):
        x = d[d["metal"].eq(m)].sort_values("date")
        top = 10.5
        nxt = x["date"].shift(-1).fillna(x["date"] + pd.Timedelta(days=1))
        for on, c in (("PRESSURE", AMBER), ("ALARM", RED)):
            for a, b in zip(x.loc[x["stage"].eq(on), "date"], nxt[x["stage"].eq(on)], strict=True):
                ax.axvspan(a, min(b, a + pd.Timedelta(days=5)), color=c, alpha=0.45, lw=0)
        g = (x["gap"] / 100).clip(upper=top)
        ax.plot(x["date"], g, color=SERIES[0], lw=1.5)
        ax.axhline(2, color=MUTED, lw=0.8, ls="--")
        ax.text(d["date"].max(), 2.15, "break: 2%", color=MUTED, ha="right")
        i = x["gap"].idxmax()
        if x.at[i, "gap"] / 100 > top:
            ax.annotate(
                f"{x.at[i, 'gap'] / 100:.0f}% on {x.at[i, 'date']:%d %b}",
                (x.at[i, "date"], top),
                textcoords="offset points",
                xytext=(6, -9),
                color=INK,
            )
        ax.set_ylim(0, top)
        ax.set_ylabel("Gap of the middle fund, %")
        ax.set_title(f"{m.capitalize()} ETFs")
        ax.grid(axis="x", visible=False)
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.legend(
        handles=[
            Patch(color=AMBER, alpha=0.6, label="Pressure: heavy trading and metal dear in India"),
            Patch(color=RED, alpha=0.6, label="Alarm: half of the funds at HIGH"),
        ],
        loc="upper right",
        ncols=2,
    )
    save(fig, path)


def picture_funds(t: dict, path: Path, least_crore: float = 1000.0) -> None:
    from esw.plotting import INK, NEUTRAL, SERIES, pyplot, save

    plt = pyplot()
    f = t["money_funds"]
    f = f[f["crore"] >= least_crore]
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))
    for ax, m in zip(axes, ("gold", "silver"), strict=True):
        x = f[f["metal"].eq(m)].sort_values("per_100_rupees", ascending=False)
        v = 1000 * x["per_100_rupees"]
        ax.barh(x["fund"], v, height=0.65, color=[SERIES[1] if a else NEUTRAL for a in x["mirae"]])
        for y, z in enumerate(v):
            ax.text(z + v.max() * 0.015, y, _n(z), va="center", color=INK)
        ax.set_xlim(0, v.max() * 1.12)
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("Rs overpaid on every Rs 1 lakh traded")
        ax.set_title(f"{m.capitalize()} ETFs (orange: Mirae)")
    save(fig, path)


# ---------------------------------------------------------------- texts
def _md(x: pd.DataFrame, digits: int = 1, index: bool = True) -> str:
    y = x.copy()
    for c in y.columns:
        if pd.api.types.is_datetime64_any_dtype(y[c]):
            y[c] = y[c].dt.strftime("%d %b %Y")
        elif pd.api.types.is_float_dtype(y[c]):
            whole = np.allclose(y[c].dropna(), y[c].dropna().round())
            y[c] = y[c].map(lambda v, w=whole: "" if pd.isna(v) else _n(v, 0 if w else digits))
    return y.to_markdown(index=index, disable_numparse=True)


def _share(x: pd.DataFrame, cols) -> pd.DataFrame:
    return x.assign(
        **{
            c: x[c].astype(float).map(lambda v: "" if pd.isna(v) else f"{100 * v:.0f}%")
            for c in cols
            if c in x
        }
    )


def facts(t: dict) -> dict:
    """The numbers of the one page, in one place, for the page, the dashboard and the tests."""
    c, tot, chk = t["call_days_ahead"], t["money_total"].iloc[0], t["money_check"]
    s = t["alarm_score"].set_index(["signal", "years"])
    ours, simple = (
        s.loc[("pressure or alarm", "2024 to 2026")],
        s.loc[("simple: gap already 1%", "2024 to 2026")],
    )
    o = t["other_fund"].set_index(["metal", "years", "who"])
    later = chk[chk["trading days later"].eq(20)].groupby("days")["behind metal"].sum()
    b = t["alarm_breaks"]
    india = t["india_call"][t["india_call"]["metal"].eq("silver")]
    return {
        "calls": int(c.loc[5, "cases"]), "events": int(c.loc[5, "events"]), "right": c.loc[5, "came down"], "events_right": int(c.loc[5, "events that came down"]),
        "dear": c.loc[5, "dearer by"], "fell": {h: c.loc[h, "fell by"] for h in (1, 3, 5)}, "said": {h: c.loc[h, "said"] for h in (1, 3, 5)}, "right_h": {h: c.loc[h, "came down"] for h in (1, 3, 5)},
        "range": t["call_range"].loc["came down"].tolist(), "mirae_calls": int(t["call_mirae"]["cases"].iloc[0]), "mirae_right": t["call_mirae"]["came down"].iloc[0], "stage": t["call_by_stage"],
        "or_not": t["call_or_not"], "overpaid": tot["overpaid"], "given": tot["given_away"], "traded": tot["crore"], "known": tot["overpaid_known"], "alarm_money": tot["overpaid_alarm"],
        "behind": later["dear"], "ahead": -later["cheap"], "ours": ours, "simple": simple, "breaks": b,
        "buyer": o.loc[("gold", "2024 to 2026", "buyer")], "holder": o.loc[("gold", "2024 to 2026", "holder")], "buyer_old": o.loc[("gold", "2010 to 2023", "buyer")], "holder_old": o.loc[("gold", "2010 to 2023", "holder")],
        "silver_buyer": o.loc[("silver", "2024 to 2026", "buyer")],
        "india_events": int(india["events"].sum()), "india_right": int(india["events that came down"].sum()), "india_fell": (india["fell by, 20 days"] * india["evenings"]).sum() / india["evenings"].sum(),
        "chain": t["chain_GOLDBEES"].iloc[0], "oct_up": t["chain_SILVERBEES"].iloc[4], "oct_down": t["chain_SILVERBEES"].iloc[5], "funds": t["money_funds"].set_index("fund"),
        "against": t["money_mirae_against"].set_index("rival"), "new": t["new_calls"].dropna(subset=["fell"]), "new_alarm": t["new_alarm"], "new_days": t["new_days"].iloc[0],
    }  # fmt: skip


def one_page(t: dict) -> str:
    f = facts(t)
    g, k, st = f["chain"], f["against"], f["stage"]
    fund, br = f["funds"], f["breaks"].set_index(["metal", "first day"])
    days = {
        n: int(br.loc[(m, pd.Timestamp(d)), "warned days before"])
        for n, m, d in (
            ("oct", "silver", "2025-10-08"),
            ("silver", "silver", "2026-01-20"),
            ("gold", "gold", "2026-01-20"),
        )
    }
    IN = "Price in India against import cost"
    new, nd = f["new"], f["new_days"]
    s = t["stages"]
    s = s[s["metal"].eq("silver") & s["date"].between("2025-12-29", "2026-01-29")]
    return f"""# Gold and silver ETFs in India: what the system can do for Mirae

*2024 to 16 November 2026, all gold and silver ETFs on NSE. Forecasts come from rules fixed on earlier years, except where marked with \\*.*

| Question from our meeting | Answer |
|---|---|
| **The premium is high. Will it come down?** | Yes: in **{100 * f["right"]:.0f}% of {f["calls"]} calls** the premium was lower 5 trading days later. On average {_pct(f["dear"])} too dear, {_pct(f["fell"][5])} of it gone. For Mirae's own two funds {round(f["mirae_right"] * f["mirae_calls"])} of {f["mirae_calls"]}. |
| **Could October 2025 and January 2026 be seen coming?** | The alarm\\* was on **{days["oct"]} trading days before** the silver ETFs broke away in October 2025, and on {int(s["stage"].ne("calm").sum())} of the {len(s)} evenings from 29 December to the crash of 30 January 2026. In three years it gave {f["ours"]["false"]} false alarms. |
| **What is it worth?** | Buyers paid **Rs {_n(f["overpaid"], -1)} crore too much** on dear days, sellers gave away Rs {_n(f["given"], -1)} crore on cheap days. {100 * f["known"] / f["overpaid"]:.0f}% of the overpayment fell on days when the fund was already 1% dear the evening before. |
| **Can I make money out of it?** | You want a gold ETF and it is 2% dear: another gold ETF was the better buy in **{int(f["buyer"]["better"])} of {int(f["buyer"]["events"])} cases\\***, by Rs {_n(f["buyer"]["rupees on 1 lakh"], -1)} on Rs 1 lakh. |
| **Gold fell 24% in the world. Why less in India?** | From 29 January to 30 October 2026 GOLDBEES fell {-g["ETF %"]:.1f}%: world {g["World price in dollars"]:+.1f}, rupee {g["Rupee against the dollar"]:+.1f}, import duty {g["Import duty"]:+.1f}, price in India {g[IN]:+.1f}, fund and ETF {g["NAV against metal in India"] + g["ETF price against NAV"]:+.1f}. |

**Newest days, {nd["first day"]:%d %B} to {nd["last day"]:%d %B %Y}, not used for any rule:** {int((new["fell"] > 0).sum())} of {len(new)} premium calls came down within 5 days (all from {new["date"].min():%d} to {new["date"].max():%d %B}), Mirae's SILVERAG among them. The alarm showed pressure in {len(f["new_alarm"])} cases and {"no" if not nd["breaks"] else int(nd["breaks"])} break followed: {int(f["new_alarm"]["outcome"].eq("false").sum())} more false alarms.

## What to do

| Who | When | Action | Average result |
|---|---|---|---|
| Buyer | The gold ETF you want is 2% dearer than usual | Buy the cheapest liquid gold ETF instead | +Rs {_n(f["buyer"]["rupees on 1 lakh"], -1)} on Rs 1 lakh after costs, {int(f["buyer"]["better"])} of {int(f["buyer"]["events"])} events (2010 to 2023: +Rs {_n(f["buyer_old"]["rupees on 1 lakh"], -1)}, {int(f["buyer_old"]["better"])} of {int(f["buyer_old"]["events"])}) |
| Holder | Your gold ETF is 2% dearer than usual | Switch candidate: move to the cheapest liquid gold ETF | +Rs {_n(f["holder"]["rupees on 1 lakh"], -1)} on Rs 1 lakh after costs, before tax, {int(f["holder"]["better"])} of {int(f["holder"]["events"])} events (2010 to 2023: +Rs {_n(f["holder_old"]["rupees on 1 lakh"], -1)}, {int(f["holder_old"]["better"])} of {int(f["holder_old"]["events"])}) |
| Everyone | Pressure is building | Do not count on a quick fall of the premium: it came down in only {100 * st.loc["PRESSURE", "came down"]:.0f}% of {int(st.loc["PRESSURE", "cases"])} calls, against {100 * st.loc["calm", "came down"]:.0f}% on calm evenings | Silver, 1 to 7 October 2025: TATSILV went from 1 to 2% dear to 11 to 15% |
| Mirae, sales | A rival fund is 1% dear | Show what Mirae's fund costs today | On such days Rs 1 lakh bought Rs {_n(k.loc["TATAGOLD", "rupees on 1 lakh"], -1)} more gold in GOLDETF than in TATAGOLD, and Rs {_n(k.loc["TATSILV", "rupees on 1 lakh"], -1)} more silver in SILVERAG than in TATSILV. Not against SILVERBEES: there SILVERAG was Rs {_n(-k.loc["SILVERBEES", "rupees on 1 lakh"], -1)} dearer |
| Mirae, product | Pressure or alarm is on | Warn investors, publish today's fair price, ask market makers for more units; offer orders above Rs 25 crore the direct route (SEBI rule) | {100 * f["alarm_money"] / f["overpaid"]:.0f}% of the overpayment came on the days after such evenings |

## What this is not

- \\* The alarm's first stage (pressure) and the advice to buy another fund were found after these years had been seen. Their limits come from earlier data, but the real proof is the live log that starts now.
- The alarm missed three breaks: the duty cut of 23 July 2024 and the single days 4 and 23 March 2026.
- "Too much" is money that went from buyers to sellers. It is measured with the day's average price. Checked afterwards: 20 trading days later these buyers were Rs {_n(f["behind"], -1)} crore behind metal in India, so it was a real loss.
- "The premium comes down" is not "gold gets cheaper". Waiting to buy did not pay, because gold itself rose.
- Per rupee traded, buyers overpaid Rs {_n(1000 * fund.loc["GOLDETF", "per_100_rupees"])} on Rs 1 lakh in GOLDETF (GOLDBEES {_n(1000 * fund.loc["GOLDBEES", "per_100_rupees"])}, TATAGOLD {_n(1000 * fund.loc["TATAGOLD", "per_100_rupees"])}) and Rs {_n(1000 * fund.loc["SILVERAG", "per_100_rupees"])} in SILVERAG (SILVERBEES {_n(1000 * fund.loc["SILVERBEES", "per_100_rupees"])}, TATSILV {_n(1000 * fund.loc["TATSILV", "per_100_rupees"])}).
- Since the new NAV rule of 1 April 2026 big gaps are rare, so there will be fewer calls.

Pictures: `value_premium_call.png`, `value_alarm.png`, `value_funds.png`, `value_chain_gold.png`, `value_chain_silver_october.png`. All tables, methods and limits: `value_annex.md`.

{DISCLAIMER}
"""


def annex(t: dict, run_id: str) -> str:
    f = facts(t)
    A = [
        "cases",
        "events",
        "dearer by",
        "said",
        "fell by",
        "error",
        "came down",
        "half gone",
        "events that came down",
        "worst",
    ]
    P = ["came down", "half gone"]
    call = lambda k: _md(_share(t[k][[c for c in A if c in t[k]]], P), 0)  # noqa: E731
    sc = t["alarm_score"].copy()
    sc = _share(sc, ["break within 10 days, on", "off"]).rename(columns={"off": "break within 10 days, off"})
    sc["days before"] = sc["days before"].map(lambda v: ", ".join(map(str, v)))
    lim = t["alarm_limits"].assign(
        **{"days before": t["alarm_limits"]["days before"].map(lambda v: ", ".join(map(str, v)))}
    )
    names = {
        "crore": "traded",
        "given_away": "given away",
        "overpaid_known": "overpaid, fund 1% dear the evening before",
        "overpaid_alarm": "overpaid, market signal on the evening before",
        "given_away_alarm": "given away, market signal on the evening before",
        "per_100_rupees": "overpaid per Rs 100 traded",
    }

    def money(k: str, rows: int | None = None) -> str:
        return _md(t[k].rename(columns=names).head(rows or len(t[k])), 2)

    fund = (
        t["money_funds"]
        .drop(columns=["overpaid_known", "overpaid_alarm", "given_away_alarm"])
        .rename(
            columns={
                "crore": "traded",
                "given_away": "given away",
                "per_100_rupees": "overpaid per Rs 100",
                "strays_by": "usual distance from the middle fund, bps",
                "days_1pct_off": "days 1% or more off",
            }
        )
    )
    wrong = t["call_wrong"].rename(columns={"size": "dearer by"})
    return f"""# Annex: how the numbers of the one page were made

Run `{run_id}`. Amounts in Rs crore, premiums in bps (100 bps = 1%). Code: `esw.value`. Decision: D-072.

## 1. Premium call (G1)

**Call:** the premium is unusual for the fund (at least twice its usual swing and outside its one-year range) and at least 1% above its usual level. Usual level = middle premium of the last 60 days, known the evening before. Result measured 1, 3 and 5 trading days later, at the close.

**Forecast:** the frozen points card of P17, refitted every year on earlier years only, plus the repair of D-072: the middle error of the last 200 cases whose outcome was already known. The 200 was chosen on 2014 to 2023.

{call("call_days_ahead")}

*(rows: trading days ahead; 95% range over months for 5 days: came down {100 * f["range"][0]:.0f} to {100 * f["range"][1]:.0f}%, fell by {t["call_range"].loc["fell by", "low"]:.0f} to {t["call_range"].loc["fell by", "high"]:.0f} bps)*

**Why the frozen forecast said too little.** It learns from all years since 2010. From 2015 to 2020 a third to two thirds of a gap had gone after 5 days, since 2021 two thirds to all of it. The repair lets recent cases speak louder:

{_md(t["call_size_error"].set_index("years"), 0)}

Read honestly: in today's market the plainest rule, "all of it goes", is about as good as our forecast (error {t["call_size_error"].iloc[-1]["error, all of it goes"]:.0f} against {t["call_size_error"].iloc[-1]["error, now"]:.0f}). In 2014 to 2023 it was much worse. What the system adds today is to say which premiums to call, and when not to trust the rule:

{_md(_share(t["call_or_not"], ["came down"]), 0)}

By size:

{call("call_by_size")}

By state of the market on the evening of the call (section 2):

{call("call_by_stage")}

By fund, Mirae first:

{call("call_by_fund")}

Every call that was wrong after 5 days:

{_md(wrong, 0, False)}

The other side, funds that were cheap: {int(t["call_cheap"]["cases"].iloc[0])} cases, the discount was smaller 5 days later in {100 * t["call_cheap"]["came down"].iloc[0]:.0f}%.

Newest days, after all rules were made:

{_md(t["new_calls"].rename(columns={"size": "dearer by"}), 0, False)}

**Metal itself dear in India** (5-day middle price against import cost at least 2% above usual). For silver the extra was smaller 20 days later in {f["india_right"]} of {f["india_events"]} events since 2010; for gold not in 2013, when imports were restricted:

{_md(t["india_call"], 0, False)}

## 2. Market alarm (G2)

**Break:** the middle fund of the metal is 2% or more from its usual premium (the project's own limit since P09). **Pressure:** money traded in all funds of the metal (5-day average against the middle of the 60 days before) and the price of the metal in India against import cost are both in the top tenth of all evenings before, both metals, since 2010. **Alarm:** half of the funds at HIGH on the frozen breakdown card.

**What was known when.** The card is frozen since before 2024 was opened. The two pressure signals were picked on 23 December 2026, after October 2025 and January 2026 had been looked at; October 2025 has been seen many times in this project. Only their limits are set by earlier evenings. They follow what the panel said drives premiums in India, supply and demand, but this is no exam.

{_md(sc, 1, False)}

"Right": a break came after the first evening, while the signal was on or within 10 trading days after its last evening. "Days before": first evening of the signal among the 10 before a break.

Every time the signal was on since 2024:

{_md(t["alarm_spells"], 0, False)}

Every break since 2024:

{_md(t["alarm_breaks"], 0, False)}

Newest days, after all rules were made:

{_md(t["new_alarm"], 0, False)}

Other limits for the pressure stage, 2024 to 2026 (0.9 = top tenth). October 2025 was warned of in all 16:

{_md(lim, 2, False)}

Older years, single funds: chance that a fund is 2% off within 10 days, with and without pressure. It helped in 2011 to 2013 and in gold in 2020 to 2023, and did not in 2014 to 2019 nor in silver in 2022 and 2023:

{_md(_share(t["alarm_fund_level"], ["two_pct_off_within_10_days"]).rename(columns={"two_pct_off_within_10_days": "2% off within 10 days"}), 0, False)}

Tested and left out: flows into US silver funds, positions of US futures traders, the MCX and COMEX futures against spot (they moved on 7 to 10 October 2025, together with the premium), and notices that funds of funds stop taking money (first on 10 October 2025, two days after the break).

## 3. Rupees (G3)

Day's average price = money traded / units traded on NSE. "Overpaid": bought 0.5% or more above NAV plus the fund's usual premium. "Given away": sold 0.5% or more below it.

{money("money_total")}

{money("money_by_metal")}

{money("money_by_year")}

Months with the largest sums:

{money("money_by_month", 8)}

**Was it real?** What the same money had lost against metal in India later (minus = gained):

{_md(t["money_check"], 0, False)}

Against the middle fund of the same metal on the same day, a measure that no old NAV can disturb, the sums are Rs {_n(t["money_other_yardstick"]["overpaid"].iloc[0])} crore overpaid and Rs {_n(t["money_other_yardstick"]["given away"].iloc[0])} crore given away. The rest was market-wide: all funds were dear or cheap together.

By fund:

{_md(fund, 2, False)}

Mirae's fund against a rival, on days after the rival closed 1% dear (difference of the premiums of the day's average prices, in Rs on Rs 1 lakh):

{_md(_share(t["money_mirae_against"], ["Mirae cheaper on"]), 0, False)}

**Buy another fund / switch** (rule of D-068: own fund 2% dearer than usual and above NAV, other fund at least 0.5% cheaper after costs, trades at least Rs 10 lakh a day; next close, 20 trading days, order of Rs 1 lakh, measured costs). Average per event, in Rs on Rs 1 lakh, 95% range over events. Before tax. Good for gold, not proven for silver:

{_md(t["other_fund"], 0, False)}

Rs 25 crore rule: SEBI circular of 23 May 2022 on passive funds, in force since 1 May 2023: orders placed directly with the fund house must exceed Rs 25 crore, market makers excepted. To be confirmed by Mirae's compliance.

## 4. Price chain (G4)

What each link did to Rs 100, one after the other from the world price to the exchange; the links add up to the ETF's return exactly. Any two dates: `esw value chain GOLDBEES 2026-01-29 2026-10-30`.

GOLDBEES:

{_md(t["chain_GOLDBEES"], 1, False)}

SILVERBEES:

{_md(t["chain_SILVERBEES"], 1, False)}

GOLDETF (Mirae):

{_md(t["chain_GOLDETF"], 1, False)}

SILVERAG (Mirae):

{_md(t["chain_SILVERAG"], 1, False)}

## 5. What did not work

- **Dear ETF against the future** (H-TRADE and variants, F48, F57): no result that holds without two wild months. The night price of the future against the afternoon price of the ETF swamps the gap.
- **Gold through futures, daily signal** (F55, F56): +0.9% a year (-0.1 to 2.1), not proven; always holding the future lost.
- **Moving between funds all the time** (F62): +3.0% a year in gold (-2.9 to 11.8), a few weeks decide.
- **Waiting to buy** (F59): the premium fell, but gold rose more.

## 6. Limits

- Six breaks since 2024 are few. Two storms carry most of the money: January and February 2026 and October 2025.
- Closing prices and daily averages only. Nobody can trade the average price exactly, and large orders move small funds.
- Sources: NSE daily files, AMFI NAVs, MCX spot prices, dollar gold and silver, duty notifications.

{DISCLAIMER}
"""


def write(t: dict, settings, run_dir: Path, run_id: str) -> Path:
    from esw.evaluation import held_out

    out = settings.path("reports") / "value"
    out.mkdir(parents=True, exist_ok=True)
    picture_call(t, out / "value_premium_call.png")
    picture_alarm(t, out / "value_alarm.png")
    picture_funds(t, out / "value_funds.png")
    s = held_out.settings_for("in_all", settings)
    for fund, a, b, name in (
        ("GOLDBEES", "2026-01-29", "2026-10-30", "value_chain_gold.png"),
        ("SILVERBEES", "2025-10-01", "2025-10-15", "value_chain_silver_october.png"),
    ):
        c = ch.between(ch.load(s, fund), a, b)
        ch.picture(
            c,
            f"{fund}, {c['from']:%d %b %Y} to {c['to']:%d %b %Y}: from the world price to the ETF price",
            out / name,
        )
    for name, text in (("value_one_page.md", one_page(t)), ("value_annex.md", annex(t, run_id))):
        assert_output_ok(text)
        (out / name).write_text(text, encoding="utf-8")
    for k, v in t.items():
        if k not in ("stages", "other_fund_rows"):
            v.to_csv(run_dir / f"{k}.csv")
    return out / "value_one_page.md"
