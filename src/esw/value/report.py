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
        f"On average a dear gold or silver ETF is back near normal within a week ({int(x.loc[0, 'cases'])} calls)"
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
    c, tot = t["call_days_ahead"], t["money_total"].iloc[0]
    s = t["alarm_score"].set_index(["signal", "years"])
    o = t["other_fund"].set_index(["metal", "years", "who"])
    new, old = "2024 to 2026", "2014 to 2023"
    m, br, x = t["money_without_storms"].set_index("days"), t["alarm_breaks"], t["stages"]
    x = x[
        x["metal"].eq("silver") & x["date"].between("2025-12-29", "2026-01-19")
    ]  # 15 evenings before the break of 20 January
    missed = br[br["evenings on before"].eq(0)]
    return {
        "calls": int(c.loc[5, "cases"]), "events": int(c.loc[5, "events"]), "right": c.loc[5, "came down"], "dear": c.loc[5, "dearer by"], "fell": c.loc[5, "fell by"],
        "range": t["call_range"].loc["came down"].tolist(), "mirae_calls": int(t["call_mirae"]["cases"].iloc[0]), "mirae_right": t["call_mirae"]["came down"].iloc[0],
        "plain": t["call_or_not"].loc["every 1% dear day"], "price": t["call_price"].iloc[0], "stage": t["call_by_stage"],
        "overpaid": tot["overpaid"], "given": tot["given_away"], "traded": tot["crore"], "storms": t["money_without_storms"].set_index("days"),
        "ours": s.loc[("pressure or alarm", new)], "ours_old": s.loc[("pressure", old)], "simple": s.loc[("simple: gap already 1%", new)], "breaks": t["alarm_breaks"],
        "buyer": o.loc[("gold", new, "buyer")], "holder": o.loc[("gold", new, "holder")], "buyer_old": o.loc[("gold", "2010 to 2023", "buyer")], "holder_old": o.loc[("gold", "2010 to 2023", "holder")],
        "chain": t["chain_GOLDBEES"].iloc[0], "against": t["money_mirae_against"].set_index("rival"), "new": t["new_calls"].dropna(subset=["fell"]), "new_alarm": t["new_alarm"], "new_days": t["new_days"].iloc[0],
        "october": int(br.set_index(["metal", "first day"]).loc[("silver", pd.Timestamp("2025-10-08")), "warned days before"]),
        "january": int(x["stage"].ne("calm").sum()), "january_of": len(x), "storm_share": 1 - m.loc["without both storms", "overpaid"] / tot["overpaid"],
        "pressure_rest": t["call_pressure_without_tatsilv"].iloc[0],
        "missed": [(r["metal"], r["first day"]) for _, r in missed.iterrows()],
    }  # fmt: skip


TABLES = "tables.pkl"  # in data/derived/value: written by our own `esw value build`, read by the brief and the dashboard


def save_tables(t: dict, settings, run_id: str) -> None:
    pd.to_pickle({"run_id": run_id, "tables": t}, settings.path("derived") / "value" / TABLES)


def load_tables(settings) -> tuple[dict, str]:
    """The tables behind the one page and the run they come from."""
    p = settings.path("derived") / "value" / TABLES
    if not p.exists():
        raise FileNotFoundError("run `esw value build` first")
    x = pd.read_pickle(p)
    return x["tables"], x["run_id"]


def one_page(t: dict) -> str:
    f = facts(t)
    g, k, st, m = f["chain"], f["against"], f["stage"], f["storms"]
    ours, b, h = f["ours"], f["buyer"], f["holder"]
    october, january = f["october"], f["january"]
    missed = ", ".join(f"{metal} {day:%d %b %Y}".replace(" 0", " ") for metal, day in f["missed"])
    storm = f["storm_share"]
    IN, new, nd = "Price in India against import cost", f["new"], f["new_days"]
    return f"""# Gold and silver ETFs in India: what the system can do for Mirae

*All gold and silver ETFs on NSE with enough history, January 2024 to 16 November 2026. \\* = rule found after these years had been looked at; its proof is the live log that started on 23 December 2026.*

| Question from our meeting | Answer |
|---|---|
| **The premium is high. Will it come down?** | **Yes, in {100 * f["right"]:.0f}% of {f["calls"]} calls** it was lower 5 trading days later, on average {_pct(f["dear"])} before and {_pct(f["dear"] - f["fell"])} after. Mirae's own two funds: {round(f["mirae_right"] * f["mirae_calls"])} of {f["mirae_calls"]}. For comparison, every day a fund was 1% dear, without our filter: {100 * f["plain"]["came down"]:.0f}%. |
| **Could October 2025 and January 2026 be seen coming?** | The alarm\\* came on **{october} trading days before** silver ETFs broke away on 8 October 2025, and was on {january} of the {f["january_of"]} evenings before they broke away again on 20 January 2026, ahead of the crash of 30 January. |
| **What is it worth?** | Buyers paid about **Rs {_n(f["overpaid"], -2)} crore too much** and sellers gave away about Rs {_n(f["given"], -2)} crore, on Rs {f["traded"] / 1e5:.1f} lakh crore traded. {100 * storm:.0f}% of the overpayment came in two storms: October 2025 and January to February 2026. |
| **Can I make money out of it?** | The gold ETF you want is 2% dear: **buy another gold ETF\\***. On average Rs {_n(b["rupees on 1 lakh"], -1)} better on Rs 1 lakh after costs, in all {int(b["events"])} episodes, and in {int(b["single purchases better"])} of {int(b["fund-days"])} single purchases. |
| **Gold fell {-g["world %"]:.0f}% in the world. Why less in India?** | 29 January to 30 October 2026, GOLDBEES {g["ETF %"]:+.1f}%: world {g["World price in dollars"]:+.1f}, rupee {g["Rupee against the dollar"]:+.1f}, import duty {g["Import duty"]:+.1f}, price in India {g[IN]:+.1f}, fund and ETF {g["NAV against metal in India"] + g["ETF price against NAV"]:+.1f}. |

## What to do

| Who | When | Action | Result so far |
|---|---|---|---|
| Buyer | The gold ETF you want is 2% dearer than usual | Buy the cheapest liquid gold ETF instead | See above. 2010 to 2023: +Rs {_n(f["buyer_old"]["rupees on 1 lakh"], -1)}, {int(f["buyer_old"]["better"])} of {int(f["buyer_old"]["events"])} episodes. Bought a day later: +Rs {_n(b["bought a day later"], -1)} |
| Holder who pays little or no tax on the sale | Your gold ETF is 2% dearer than usual | Switch candidate: the cheapest liquid gold ETF | +Rs {_n(h["rupees on 1 lakh"], -1)} on Rs 1 lakh, {int(h["better"])} of {int(h["events"])} episodes (2010 to 2023: +Rs {_n(f["holder_old"]["rupees on 1 lakh"], -1)}, {int(f["holder_old"]["better"])} of {int(f["holder_old"]["events"])}). With a large gain in the ETF, tax can cost more than this |
| Mirae, product | Pressure or alarm is on | Tell investors today's fair price, ask market makers for more units, show orders above Rs 25 crore the direct route | Rs {_n(m.loc["all", "market signal on the evening before"], -2)} of the Rs {_n(f["overpaid"], -2)} crore were paid on days after such an evening, nearly all in the two storms |
| Mirae, sales | Markets are stressed | Show what each fund costs today, also when Mirae is not the cheapest | After a rival closed 1% dear, Rs 1 lakh typically bought Rs {_n(k.loc["TATAGOLD", "rival dear: middle"], -1)} more metal in GOLDETF than in TATAGOLD and Rs {_n(k.loc["TATSILV", "rival dear: middle"], -1)} more in SILVERAG than in TATSILV, but Rs {_n(-k.loc["SILVERBEES", "rival dear: middle"], -1)} less than in SILVERBEES. On ordinary days the funds differ by under Rs 100 |

## What to keep in mind

- **A premium that comes down does not mean a lower price.** In the 5 days after a call NAV rose {f["price"]["NAV, %"]:.1f}% on average and the ETF {f["price"]["ETF price, %"]:.1f}%: the dear ETF fell behind its metal. Its own price was lower in only {100 * f["price"]["ETF price lower after 5 days"]:.0f}% of cases, so waiting did not pay.
- **The alarm is young.** Since 2024 it came on {ours["times on"]} times: {ours["right"]} times a break followed (two of them the same storm), {ours["false"]} were false, {ours["same day"] + ours["after a break"]} came with or after a break. It missed {missed}. In 2014 to 2023 the pressure signal came on {f["ours_old"]["times on"]} times and warned of none of {f["ours_old"]["breaks"]} breaks. A plain alarm on the gap itself: since 2024 {f["simple"]["times on"]} times on and {f["simple"]["right"]} right; in the older years it warned of more breaks, with many more false alarms.
- **While pressure builds, do not count on a quick fall:** the premium came down in {100 * st.loc["PRESSURE", "came down"]:.0f}% of {int(st.loc["PRESSURE", "cases"])} calls, against {100 * st.loc["calm", "came down"]:.0f}% on calm evenings. TATSILV makes most of the difference: without it {100 * f["pressure_rest"]["came down"]:.0f}% of {int(f["pressure_rest"]["cases"])}.
- **The loss was real:** 20 trading days later these buyers were Rs {_n(m.loc["all", "behind metal 20 days later"], -1)} crore behind metal in India, half of it from purchases on 20 and 21 January 2026. What buyers overpaid, sellers received.
- **It is calmer now.** Since the NAV rule of 1 April 2026: Rs {_n(m.loc["since the NAV rule of 1 April 2026", "overpaid"], -1)} crore overpaid and few calls.
- **Newest days, {nd["first day"]:%d %B} to {nd["last day"]:%d %B %Y}, used for no rule:** {int((new["fell"] > 0).sum())} of {len(new)} premium calls came down (all from {new["date"].min():%d} to {new["date"].max():%d %B}); the pressure signal was wrong {int(f["new_alarm"]["outcome"].eq("false").sum())} times.

Pictures: `value_premium_call.png`, `value_alarm.png`, `value_funds.png`, `value_chain_gold.png`, `value_chain_silver_october.png`. Tables, methods, limits: `value_annex.md`.

{DISCLAIMER}
"""


def annex(t: dict, run_id: str) -> str:
    f = facts(t)
    silver = t["india_call"][t["india_call"]["metal"].eq("silver")]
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

Run `{run_id}`. Amounts in Rs crore, premiums in bps (100 bps = 1%). Code: `esw.value`. Decisions: D-072, D-073, D-076, D-081. Checked by independent reviewers who recomputed the figures from the raw tables; the corrections are in D-073, D-076 and D-081.

## 1. Premium call (G1)

**Call:** the premium is unusual for the fund (at least twice its usual swing and outside its one-year range) and at least 1% above its usual level. Usual level = middle premium of the last 60 days, known the evening before. Result measured 1, 3 and 5 trading days later, at the close.

**Forecast:** the frozen points card of P17, refitted every year on earlier years only, plus the repair of D-072: the middle error of the last 200 cases whose outcome was already known. The 200 was chosen on 2014 to 2023.

{call("call_days_ahead")}

*(rows: trading days ahead; 95% range over months for 5 days: came down {100 * f["range"][0]:.0f} to {100 * f["range"][1]:.0f}%, fell by {t["call_range"].loc["fell by", "low"]:.0f} to {t["call_range"].loc["fell by", "high"]:.0f} bps)*

The {f["calls"]} calls fall on {int(t["call_spread"]["evenings"].iloc[0])} evenings in {f["events"]} events, {100 * t["call_spread"]["share in the three busiest months"].iloc[0]:.0f}% of them in three months; {int(t["call_spread"]["calls since April 2026"].iloc[0])} came after 1 April 2026. Counting at most the whole gap, {_pct(t["call_spread"]["fell by, at most the whole gap"].iloc[0])} of {_pct(f["dear"])} went; {100 * t["call_spread"]["within 0.5% of usual after 5 days"].iloc[0]:.0f}% of the calls were within 0.5% of the usual level after 5 days. The limit of 1% was set after 2024 to 2026 had been opened; from 0.75% or 1.5% the result is the same (93% and 96% in the review).

**Days with an old NAV are left out.** Until 31 March 2026 the NAV was struck on the London price. When London was closed and NSE open, or when the NAV of most funds did not move, the gap says nothing about the ETF and closes by itself the next day. The exam of P19 had 412 calls with these days, 95% right.

**Why the frozen forecast said too little.** It learns from all years since 2010. From 2015 to 2020 a third to two thirds of a gap had gone after 5 days, since 2021 two thirds to all of it. The repair lets recent cases speak louder:

{_md(t["call_size_error"].set_index("years"), 0)}

Read honestly: in today's market the plainest rule, "all of it goes", is a little better than our forecast (error {t["call_size_error"].iloc[-1]["error, all of it goes"]:.0f} against {t["call_size_error"].iloc[-1]["error, now"]:.0f}). In 2014 to 2023 it was much worse, and nobody knows which kind of market comes next. What the system adds today is to say which premiums to call, and when not to trust the rule:

{_md(_share(t["call_or_not"], ["came down"]), 0)}

Did the ETF fall or the NAV rise?

{_md(_share(t["call_price"], ["ETF price lower after 5 days"]), 1, False)}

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

**Metal itself dear in India** (5-day middle price against import cost at least 2% above usual and twice its usual swing). Judged from the first evening of each event. For silver the extra was smaller 20 trading days later in {int((silver["fell by, 20 days"] > 0).sum())} of {len(silver)} events since 2010, against {100 * silver["smaller on other evenings"].iloc[0]:.0f}% on all other evenings. In the storms it rose first, by up to {silver["rose first by"].max() / 100:.0f} points:

{_md(t["india_call"].drop(columns="smaller on other evenings"), 0, False)}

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

**What was fixed before 2024:** the card alone. It was on for silver on 29 and 31 December 2025, 6 and 19 January 2026, the first time 15 trading days before the break of 20 January, and only from the day of the break itself in October 2025.

Other limits for the pressure stage, 2024 to 2026 (0.9 = top tenth). At least two of the three warned breaks are kept in {int((t["alarm_limits"]["warned"] >= 2).sum())} of {len(t["alarm_limits"])}:

{_md(lim, 2, False)}

Older years, single funds: chance that a fund is 2% off within 10 days, with and without pressure. It helped in 2011 to 2013 and in gold in 2020 to 2023, and did not in 2014 to 2019 nor in silver in 2022 and 2023:

{_md(_share(t["alarm_fund_level"], ["two_pct_off_within_10_days"]).rename(columns={"two_pct_off_within_10_days": "2% off within 10 days"}), 0, False)}

Tested and left out: flows into US silver funds, positions of US futures traders, the MCX and COMEX futures against spot (they moved on 7 to 10 October 2025, together with the premium), and notices that funds of funds stop taking money (first on 10 October 2025, two days after the break).

## 3. Rupees (G3)

Day's average price = money traded / units traded on NSE. "Overpaid": bought 0.5% or more above NAV plus the fund's usual premium. "Given away": sold 0.5% or more below it. Counted in full on the units bought: Rs 1 lakh at a 10% premium buys units worth Rs 90,909 and overpays Rs 9,091 (D-076; before: Rs 10,000).

{money("money_total")}

{money("money_by_metal")}

{money("money_by_year")}

Months with the largest sums:

{money("money_by_month", 8)}

**How much hangs on the storms:**

{_md(t["money_without_storms"], 0, False)}

"The fund was already 1% dear the evening before" covers {100 * f["storms"].loc["all", "fund 1% dear the evening before"] / f["overpaid"]:.0f}% of the overpayment, but only {100 * f["storms"].loc["without both storms", "fund 1% dear the evening before"] / f["storms"].loc["without both storms", "overpaid"]:.0f}% outside the two storms.

With the NAV moved to the midday price of MCX the reviewer of P20 found nearly the same: 3% less overpaid, 4% less given away.

**Was it real?** What the same money had lost against metal in India later (minus = gained):

{_md(t["money_check"], 0, False)}

Against the middle fund of the same metal on the same day, a measure that no old NAV can disturb, the sums are Rs {_n(t["money_other_yardstick"]["overpaid"].iloc[0])} crore overpaid and Rs {_n(t["money_other_yardstick"]["given away"].iloc[0])} crore given away. The rest was market-wide: all funds were dear or cheap together.

By fund:

{_md(fund, 2, False)}

Mirae's fund against a rival, in Rs on Rs 1 lakh (above 0: Mirae cheaper), day's average prices. "Rival dear": the day after the rival closed 1% dear, which favours Mirae. "Mirae dear": the day after Mirae's fund did, which favours the rival. Middle = the typical day; the averages are pulled by October 2025:

{_md(t["money_mirae_against"], 0, False)}

**Buy another fund / switch** (rule of D-068: own fund 2% dearer than usual and above NAV, other fund at least 0.5% cheaper after costs, trades at least Rs 1 crore a day (D-073); next close, 20 trading days, order of Rs 1 lakh, measured costs). Average per event, in Rs on Rs 1 lakh, 95% range over events. "Better" counts episodes by their average; "single purchases better" counts every fund and day. Before tax: a sale at a gain costs 12.5% of the gain after 12 months, the slab rate before. Good for gold, not proven for silver:

{_md(t["other_fund"], 0, False)}

Rs 25 crore rule: SEBI circular of 23 May 2022 on passive funds, in force since 1 May 2023: orders placed directly with the fund house must exceed Rs 25 crore, market makers excepted. To be confirmed by Mirae's compliance.

## 4. Price chain (G4)

What each link did to Rs 100, one after the other from the world price to the exchange; the links add up to the ETF's return exactly. The size of a link depends on its place in the chain: the duty went from 6 to 15%, which adds 8.5% to the price, and that is 6.7 points of the smaller amount left after the fall. The first day matters too: from 30 January to 30 October GOLDBEES lost 12.1% against 24.2% in the world, because it fell 10.5% on 30 January itself, a day on which the world price used here, the New York close of the evening before, hardly moved. Any two dates: `esw value chain GOLDBEES 2026-01-29 2026-10-30`.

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
- About 2% of the NAVs came out after 08:00 of the next trading day, mostly by minutes; 9 of the calls rest on one. The live log waits until half of the funds have a NAV.
- Funds with less than a year of prices are left out (6 funds, about Rs 970 crore traded).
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
    save_tables(t, settings, run_id)
    for k, v in t.items():
        if k not in ("stages", "other_fund_rows"):
            v.to_csv(run_dir / f"{k}.csv")
    return out / "value_one_page.md"
