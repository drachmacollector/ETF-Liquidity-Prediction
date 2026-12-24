"""Every figure of summary and report, in one place: what is printed, the exact value, and where it comes from.

The texts ask for a figure by its name (`n("calls")`). `build` writes down where each one was used (`reports/final/traceability.csv`)
and refuses a text with a number that is neither in this ledger nor a date."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from esw.afternoon.rule import FROZEN
from esw.brief import added, dates, desk, exam, logs, records, scorecard
from esw.brief import evening as ev
from esw.brief.now import clock_now
from esw.config import Settings, get_settings
from esw.value import market_alarm as ma
from esw.value import overpaid as op
from esw.value import premium_call as pc
from esw.value import price_chain as ch
from esw.value import report

NEW, OLD = "2024 to 2026", "2014 to 2023"
EVE, RISK_EVE = pd.Timestamp("2026-01-21"), pd.Timestamp("2025-10-14")  # the two evenings shown
US_RUN = "20261223-084731_lockbox_us"
NAV_FILE = "data/held_out/in_all/curated/nav_daily.parquet"


@dataclass(frozen=True)
class Figure:
    name: str
    text: str  # as printed
    value: object  # exact
    source: str  # file, from the root of the project
    place: str  # row and column, or the rule
    note: str = ""


@dataclass
class Ledger:
    figures: dict[str, Figure] = field(default_factory=dict)
    tables: dict[str, tuple[pd.DataFrame, str, str]] = field(default_factory=dict)

    def add(self, name: str, value, text: str, source: str, place: str, note: str = "") -> None:
        if name in self.figures:
            raise ValueError(f"figure {name} is defined twice")
        if isinstance(value, float | np.floating) and not np.isfinite(value):
            raise ValueError(f"figure {name} has no value")
        self.figures[name] = Figure(name, text, value, source, place, note)

    def table(self, name: str, frame: pd.DataFrame, source: str, place: str = "all rows") -> None:
        self.tables[name] = (frame, source, place)


# ---------------------------------------------------------------- numbers as they are printed
def whole(x: float) -> str:
    return f"{x:,.0f}"


def share(x: float, digits: int = 0) -> str:
    return f"{100 * x:.{digits}f}%"


def pct(x: float, digits: int = 1) -> str:
    """Percent from percent, without a sign."""
    return f"{abs(x):.{digits}f}%"


def signed(x: float, digits: int = 1, tail: str = "") -> str:
    r = round(float(x), digits)
    return f"{0:.{digits}f}{tail}" if r == 0 else f"{r:+,.{digits}f}{tail}"


def gain(x: float) -> str:
    """ "+Rs 990" or "-Rs 340", to the nearest Rs 10."""
    return f"{'-' if x < 0 else '+'}Rs {tens(x)}"


def tens(x: float) -> str:
    return f"{round(abs(x), -1):,.0f}"


def day(t) -> str:
    return ev.date(t)


# ---------------------------------------------------------------- the ledger
def build(settings: Settings | None = None, d: dict | None = None) -> Ledger:
    settings = settings or get_settings()
    d = d or desk.load(settings)
    led = Ledger()
    _rules(led, settings)
    _value(led, d, settings)
    _exam(led, d, settings)
    _evenings(led, d, settings)
    _live(led, d, settings)
    _us(led, d, settings)
    _later(led, settings)
    _all_logs(led, d, settings)
    return led


def _rules(led: Ledger, settings: Settings) -> None:
    """Fixed limits of the rules, from the code."""
    v2 = settings.params_v2
    C, A, OV = "src/esw/value/premium_call.py", "src/esw/value/market_alarm.py", "src/esw/value/overpaid.py"  # fmt: skip
    led.add(
        "rule_call", pc.CALL_BPS, f"{pc.CALL_BPS / 100:g}%", C, "CALL_BPS", "a premium is called from here on"
    )
    led.add(
        "rule_known_cases", pc.LAST, whole(pc.LAST), C, "LAST", "finished cases used for the size of the fall"
    )
    led.add(
        "rule_break",
        ma.BREAK_BPS,
        f"{ma.BREAK_BPS / 100:g}%",
        A,
        "BREAK_BPS",
        "middle fund off usual: a break",
    )
    led.add(
        "rule_top",
        ma.TOP,
        f"{100 * (1 - ma.TOP):.0f}%",
        A,
        "TOP",
        "pressure: both measures in the highest tenth of evenings",
    )
    led.add("rule_ahead", ma.AHEAD, whole(ma.AHEAD), A, "AHEAD", "trading days in which a break must follow")
    led.add(
        "rule_switch",
        op.SWITCH_BPS,
        f"{op.SWITCH_BPS / 100:g}%",
        OV,
        "SWITCH_BPS",
        "wanted fund this much dearer than usual",
    )
    led.add(
        "rule_gain",
        op.SWITCH_GAIN,
        f"{op.SWITCH_GAIN / 100:g}%",
        OV,
        "SWITCH_GAIN",
        "other fund at least this much cheaper after costs",
    )
    led.add(
        "rule_hold",
        op.SWITCH_HOLD,
        whole(op.SWITCH_HOLD),
        OV,
        "SWITCH_HOLD",
        "trading days until the comparison",
    )
    led.add(
        "rule_from",
        op.FROM_BPS,
        f"{op.FROM_BPS / 100:g}%",
        OV,
        "FROM_BPS",
        "a purchase counts as overpaid from here on",
    )
    led.add(
        "rule_liquid",
        op.SWITCH_FLOOR,
        f"Rs {op.SWITCH_FLOOR / 1e7:g} crore",
        OV,
        "SWITCH_FLOOR",
        "least trading a day of the other fund",
    )
    led.add(
        "rule_watch",
        v2.THR_WATCH["IN"][5],
        share(v2.THR_WATCH["IN"][5], 1),
        "config/settings.yaml",
        "THR_WATCH IN 5 days",
        "WATCH from this chance on",
    )
    led.add(
        "rule_high",
        v2.THR_HIGH["IN"][5],
        share(v2.THR_HIGH["IN"][5], 1),
        "config/settings.yaml",
        "THR_HIGH IN 5 days",
        "HIGH from this chance on",
    )
    led.add(
        "direct_route",
        25,
        "Rs 25 crore",
        "reports/value/value_annex.md",
        "section 3, SEBI circular of 23 May 2022",
        "to be confirmed by Mirae's compliance",
    )
    led.add(
        "rule_usual",
        settings.params.BASE_WIN,
        whole(settings.params.BASE_WIN),
        "config/settings.yaml",
        "BASE_WIN",
        "trading days behind the usual level",
    )
    led.add(
        "limit_low",
        75,
        "0.75%",
        "reports/value/value_annex.md",
        "section 1, other limits tried by the reviewer",
    )
    led.add(
        "limit_high",
        150,
        "1.5%",
        "reports/value/value_annex.md",
        "section 1, other limits tried by the reviewer",
    )
    led.add(
        "spot_diff",
        "16 and 20 bps",
        "0.1 to 0.2%",
        "records/DECISIONS.md",
        "D-051, IBJA against MCX, gold and silver",
    )
    led.add(
        "example_worth",
        1e5 / 1.1,
        f"Rs {1e5 / 1.1:,.0f}",
        "src/esw/value/overpaid.py",
        "Rs 1 lakh divided by 1.10",
    )
    led.add("pitch_watch", 0.15, "15%", "docs/stakeholder/Pitch_Deck_Summary.md", "section 1, page 11")
    led.add("pitch_high", 0.30, "30%", "docs/stakeholder/Pitch_Deck_Summary.md", "section 1, page 11")
    duty = dates.duty_changes(settings, "gold").iloc[-1]
    if duty["from"] != pd.Timestamp("2026-05-13"):
        raise ValueError("the import duty changed again: rewrite the texts that name May 2026")
    led.add(
        "duty_before",
        duty["before"],
        f"{duty['before']:g}%",
        "reference/duty_india.csv",
        "gold, before 13 May 2026",
    )
    led.add(
        "duty_after",
        duty["after"],
        f"{duty['after']:g}%",
        "reference/duty_india.csv",
        "gold, from 13 May 2026",
    )
    lim = scorecard.LIMITS
    S = "src/esw/brief/scorecard.py"
    led.add("first_calls", lim["premium_call"][0], whole(lim["premium_call"][0]), S, "LIMITS premium_call")
    led.add("first_events", scorecard.CALL_EVENTS, whole(scorecard.CALL_EVENTS), S, "CALL_EVENTS")
    led.add("first_alarms", lim["market_alarm"][0], whole(lim["market_alarm"][0]), S, "LIMITS market_alarm")
    led.add("first_episodes", lim["buy_other_fund"][0], whole(lim["buy_other_fund"][0]), S, "LIMITS buy_other_fund")  # fmt: skip


def _value(led: Ledger, d: dict, settings: Settings) -> None:
    t, f, run = d["value"], report.facts(d["value"]), f"runs/{d['meta']['value_run']}"

    def a(name: str, value, text: str, file: str, place: str, note: str = "") -> None:
        led.add(name, value, text, f"{run}/{file}.csv", place, note)

    led.add("value_run", d["meta"]["value_run"], d["meta"]["value_run"], "data/desk/meta.json", "value_run")

    # G1, the premium call
    c = t["call_days_ahead"]
    k = "call_days_ahead"
    right = round(f["right"] * f["calls"])
    a("calls", f["calls"], whole(f["calls"]), k, "row 5, cases")
    a("calls_right", right, whole(right), k, "row 5, cases x came down")
    a("calls_wrong", f["calls"] - right, whole(f["calls"] - right), "call_wrong", "number of rows")
    a("events", f["events"], whole(f["events"]), k, "row 5, events")
    a("before", f["dear"], _bp(f["dear"]), k, "row 5, dearer by")
    a("after", f["dear"] - f["fell"], _bp(f["dear"] - f["fell"]), k, "row 5, dearer by minus fell by")
    for h, word in ((5, "five"),):
        a(f"right_{word}", c.loc[h, "came down"], share(c.loc[h, "came down"]), k, f"row {h}, came down")
        a(f"said_{word}", c.loc[h, "said"], f"{c.loc[h, 'said'] / 100:.1f}", k, f"row {h}, said")
        a(f"went_{word}", c.loc[h, "fell by"], f"{c.loc[h, 'fell by'] / 100:.1f}", k, f"row {h}, fell by")
        a(f"cases_{word}", c.loc[h, "cases"], whole(c.loc[h, "cases"]), k, f"row {h}, cases")
    a("half_five", c.loc[5, "half gone"], share(c.loc[5, "half gone"]), k, "row 5, half gone")
    a("right_low", f["range"][0], share(f["range"][0]), "call_range", "came down, low")
    a("right_high", f["range"][1], share(f["range"][1]), "call_range", "came down, high")
    m = round(f["mirae_right"] * f["mirae_calls"])
    a("mirae_calls", f["mirae_calls"], whole(f["mirae_calls"]), "call_mirae", "cases")
    a("mirae_right", m, whole(m), "call_mirae", "cases x came down")
    for name in ("GOLDETF", "SILVERAG"):
        a(
            f"calls_{name}",
            t["call_by_fund"].loc[name, "cases"],
            whole(t["call_by_fund"].loc[name, "cases"]),
            "call_by_fund",
            f"{name}, cases",
        )
        a(
            f"events_{name}",
            t["call_by_fund"].loc[name, "events"],
            whole(t["call_by_fund"].loc[name, "events"]),
            "call_by_fund",
            f"{name}, events",
        )
    a(
        "plain_share",
        f["plain"]["came down"],
        share(f["plain"]["came down"]),
        "call_or_not",
        "every 1% dear day, came down",
    )
    a(
        "plain_cases",
        f["plain"]["cases"],
        whole(f["plain"]["cases"]),
        "call_or_not",
        "every 1% dear day, cases",
    )
    a(
        "price_lower",
        f["price"]["ETF price lower after 5 days"],
        share(f["price"]["ETF price lower after 5 days"]),
        "call_price",
        "ETF price lower after 5 days",
    )
    a("etf_rose", f["price"]["ETF price, %"], pct(f["price"]["ETF price, %"]), "call_price", "ETF price, %")
    a("nav_rose", f["price"]["NAV, %"], pct(f["price"]["NAV, %"]), "call_price", "NAV, %")
    st = f["stage"]
    for s, word in (("calm", "calm"), ("PRESSURE", "pressure"), ("ALARM", "alarm")):
        a(
            f"{word}_share",
            st.loc[s, "came down"],
            share(st.loc[s, "came down"]),
            "call_by_stage",
            f"{s}, came down",
        )
        a(f"{word}_cases", st.loc[s, "cases"], whole(st.loc[s, "cases"]), "call_by_stage", f"{s}, cases")
    p = f["pressure_rest"]
    a("pressure_rest", p["came down"], share(p["came down"]), "call_pressure_without_tatsilv", "came down")
    a("pressure_rest_cases", p["cases"], whole(p["cases"]), "call_pressure_without_tatsilv", "cases")
    s = t["call_spread"].iloc[0]
    a(
        "three_months",
        s["share in the three busiest months"],
        share(s["share in the three busiest months"]),
        "call_spread",
        "share in the three busiest months",
    )
    a(
        "calls_since_april",
        s["calls since April 2026"],
        whole(s["calls since April 2026"]),
        "call_spread",
        "calls since April 2026",
    )
    e = t["call_size_error"].iloc[-1]
    a(
        "error_ours",
        e["error, now"],
        f"{e['error, now'] / 100:.1f}",
        "call_size_error",
        "last row, error, now",
    )
    a(
        "error_all",
        e["error, all of it goes"],
        f"{e['error, all of it goes'] / 100:.1f}",
        "call_size_error",
        "last row, error, all of it goes",
    )
    a("new_calls", len(f["new"]), whole(len(f["new"])), "new_calls", "rows with a result")
    a(
        "new_evenings",
        f["new"]["date"].nunique(),
        whole(f["new"]["date"].nunique()),
        "new_calls",
        "different days",
    )
    lost, together, _ = exam.calls_without_result(d["calls"], pd.Timestamp(d["meta"]["research_end"]))
    led.add("no_result", lost, whole(lost), "data/desk/calls.parquet", "5 days ahead, 1% or more, no outcome")
    led.add(
        "no_result_diwali", together, whole(together), "data/desk/calls.parquet", "of these on 14 Oct 2025"
    )

    c_ = records.dear_calls(d["calls"])
    c_ = c_[c_["fell"].notna() & c_["date"].between("2024-01-01", pd.Timestamp(d["meta"]["research_end"]))]
    m = int(exam.storm(c_["date"]).sum())
    led.add(
        "calls_storms",
        m,
        whole(m),
        "data/desk/calls.parquet",
        "5 days, 1% or more, with result, October 2025, January and February 2026",
    )
    led.add(
        "calls_storms_share",
        m / len(c_),
        share(m / len(c_)),
        "data/desk/calls.parquet",
        "the same over all calls",
    )
    nav = pd.read_parquet(settings.root / NAV_FILE, columns=["instrument_id", "date", "known_at"])
    m = c_.merge(nav, on=["instrument_id", "date"], how="left")
    days = pd.DatetimeIndex(d["days"]["date"])
    limit = pd.DatetimeIndex([days[days.searchsorted(x) + 1] for x in m["date"]]).tz_localize(
        "Asia/Kolkata"
    ) + pd.Timedelta(hours=8)
    late = int((m["known_at"].dt.tz_convert("Asia/Kolkata") > limit).sum())
    led.add(
        "calls_late_nav",
        late,
        whole(late),
        NAV_FILE,
        "calls whose NAV came after 8:00 AM of the next trading day, known_at",
    )

    oof = f"runs/{d['meta']['exam_run']}/oof"
    y_ = pd.read_parquet(
        settings.root / oof / "rev_h5_IN_core.parquet", columns=["instrument_id", "date", "y"]
    )
    v_ = c_.merge(y_, on=["instrument_id", "date"], how="left", validate="1:1")["y"].mean()
    led.add(
        "half_any",
        v_,
        share(v_),
        f"{oof}/rev_h5_IN_core.parquet",
        "the calls, mean of y: half gone on at least one of the next five days",
    )
    e_ = pd.read_parquet(settings.root / oof / "dprem_e_h5_IN_core.parquet")
    a_, b_ = (e_["d"] - e_["q50_final"]).abs().mean(), (e_["d"] - e_["q50_B-AR"]).abs().mean()
    led.add(
        "miss_gain",
        1 - a_ / b_,
        share(1 - a_ / b_),
        f"{oof}/dprem_e_h5_IN_core.parquet",
        "1 minus average miss of q50_final over that of q50_B-AR",
    )
    led.add(
        "miss_ours",
        a_ / 100,
        f"{a_ / 100:.1f}",
        f"{oof}/dprem_e_h5_IN_core.parquet",
        "average miss of q50_final, points",
    )
    led.add(
        "miss_simple",
        b_ / 100,
        f"{b_ / 100:.1f}",
        f"{oof}/dprem_e_h5_IN_core.parquet",
        "average miss of q50_B-AR, points",
    )

    # G2, the market alarm
    o, old, simple = f["ours"], f["ours_old"], f["simple"]
    row = "pressure or alarm, 2024 to 2026"
    a("alarm_on", o["times on"], whole(o["times on"]), "alarm_score", f"{row}, times on")
    a("alarm_right", o["right"], whole(o["right"]), "alarm_score", f"{row}, right")
    a("alarm_false", o["false"], whole(o["false"]), "alarm_score", f"{row}, false")
    a(
        "alarm_with",
        o["same day"] + o["after a break"],
        whole(o["same day"] + o["after a break"]),
        "alarm_score",
        f"{row}, same day plus after a break",
    )
    a("breaks", o["breaks"], whole(o["breaks"]), "alarm_score", f"{row}, breaks")
    a(
        "breaks_missed",
        len(f["missed"]),
        whole(len(f["missed"])),
        "alarm_breaks",
        "rows with no evening on before",
    )
    a(
        "alarm_october",
        f["october"],
        whole(f["october"]),
        "alarm_breaks",
        "silver, 8 Oct 2025, warned days before",
    )
    a(
        "alarm_january",
        f["january"],
        whole(f["january"]),
        "alarm_spells",
        "silver evenings on, 29 Dec 2025 to 19 Jan 2026",
        "counted in data/derived/value/stages.parquet",
    )
    a(
        "alarm_january_of",
        f["january_of"],
        whole(f["january_of"]),
        "alarm_spells",
        "silver evenings, 29 Dec 2025 to 19 Jan 2026",
        "counted in data/derived/value/stages.parquet",
    )
    a("old_on", old["times on"], whole(old["times on"]), "alarm_score", "pressure, 2014 to 2023, times on")
    a(
        "old_warned",
        old["warned"],
        "none" if old["warned"] == 0 else whole(old["warned"]),
        "alarm_score",
        "pressure, 2014 to 2023, warned",
    )
    a("old_breaks", old["breaks"], whole(old["breaks"]), "alarm_score", "pressure, 2014 to 2023, breaks")
    a(
        "simple_on",
        simple["times on"],
        whole(simple["times on"]),
        "alarm_score",
        "simple: gap already 1%, 2024 to 2026, times on",
    )
    a(
        "simple_right",
        simple["right"],
        whole(simple["right"]),
        "alarm_score",
        "simple: gap already 1%, 2024 to 2026, right",
    )
    so = t["alarm_score"].set_index(["signal", "years"]).loc[("simple: gap already 1%", OLD)]
    a(
        "simple_old_warned",
        so["warned"],
        whole(so["warned"]),
        "alarm_score",
        "simple: gap already 1%, 2014 to 2023, warned",
    )
    a(
        "simple_old_false",
        so["false"],
        whole(so["false"]),
        "alarm_score",
        "simple: gap already 1%, 2014 to 2023, false",
    )
    n = int(f["new_alarm"]["outcome"].eq("false").sum())
    a("new_alarm_false", n, whole(n), "new_alarm", "rows with outcome false")
    x = t["alarm_spells"]
    for metal in ev.METALS:
        z = x[x["metal"].eq(metal)]["outcome"].value_counts()
        for key, names in (
            ("on", list(z.index)),
            ("right", ["right"]),
            ("false", ["false"]),
            ("with", ["same day", "after a break"]),
        ):
            k_ = int(sum(z.get(j, 0) for j in names))
            a(f"alarm_{metal}_{key}", k_, whole(k_), "alarm_spells", f"rows of {metal}, {key}")
    z = t["alarm_score"].set_index(["signal", "years"]).loc[("pressure or alarm", OLD)]
    for key, col in (("on", "times on"), ("right", "right"), ("false", "false"), ("warned", "warned")):
        a(f"both_old_{key}", z[col], whole(z[col]), "alarm_score", f"pressure or alarm, 2014 to 2023, {col}")
    x = t["alarm_breaks"].set_index(["metal", "first day"])
    k_ = x.at[("gold", pd.Timestamp("2026-01-20")), "warned days before"]
    a("alarm_gold_january", k_, whole(k_), "alarm_breaks", "gold, 20 Jan 2026, warned days before")
    k_ = x.at[("silver", pd.Timestamp("2026-01-20")), "evenings on before"]
    a("alarm_january_ten", k_, whole(k_), "alarm_breaks", "silver, 20 Jan 2026, evenings on before")
    lim = t["alarm_limits"]
    a(
        "limits_kept",
        int((lim["warned"] >= 2).sum()),
        whole((lim["warned"] >= 2).sum()),
        "alarm_limits",
        "rows with warned 2 or 3",
    )
    a("limits_all", len(lim), whole(len(lim)), "alarm_limits", "number of rows")

    # G3, money
    w = f["storms"]
    a(
        "overpaid",
        f["overpaid"],
        f"Rs {round(f['overpaid'], -2):,.0f} crore",
        "money_total",
        "overpaid",
        "rounded to hundreds",
    )
    a("overpaid_exact", f["overpaid"], f"Rs {f['overpaid']:,.0f} crore", "money_total", "overpaid")
    a(
        "given",
        f["given"],
        f"Rs {round(f['given'], -2):,.0f} crore",
        "money_total",
        "given_away",
        "rounded to hundreds",
    )
    a("given_exact", f["given"], f"Rs {f['given']:,.0f} crore", "money_total", "given_away")
    a("traded", f["traded"], f"Rs {f['traded'] / 1e5:.1f} lakh crore", "money_total", "crore")
    a(
        "storm_share",
        f["storm_share"],
        share(f["storm_share"]),
        "money_without_storms",
        "1 minus without both storms over all, overpaid",
    )
    a(
        "since_april",
        w.loc["since the NAV rule of 1 April 2026", "overpaid"],
        f"Rs {tens(w.loc['since the NAV rule of 1 April 2026', 'overpaid'])} crore",
        "money_without_storms",
        "since the NAV rule of 1 April 2026, overpaid",
        "rounded to tens",
    )
    a(
        "two_days",
        w.loc["all", "overpaid"] - w.loc["without 20 and 21 January 2026", "overpaid"],
        f"Rs {tens(w.loc['all', 'overpaid'] - w.loc['without 20 and 21 January 2026', 'overpaid'])} crore",
        "money_without_storms",
        "all minus without 20 and 21 January 2026, overpaid",
        "rounded to tens",
    )
    a(
        "behind",
        w.loc["all", "behind metal 20 days later"],
        f"Rs {tens(w.loc['all', 'behind metal 20 days later'])} crore",
        "money_without_storms",
        "all, behind metal 20 days later",
        "rounded to tens",
    )
    a(
        "after_signal",
        w.loc["all", "market signal on the evening before"],
        f"Rs {round(w.loc['all', 'market signal on the evening before'], -2):,.0f} crore",
        "money_without_storms",
        "all, market signal on the evening before",
        "rounded to hundreds",
    )
    led.add(
        "behind_days",
        20,
        "20",
        "src/esw/value/study.py",
        "_money_tables, op.lost_to_metal(q, chain, 20)",
        "trading days",
    )
    k_ = d["funds"]
    k_ = k_[k_["date"].le(pd.Timestamp(d["meta"]["research_end"]))].groupby("metal")["fund"].nunique()
    for metal in ev.METALS:
        led.add(
            f"funds_{metal}",
            k_[metal],
            whole(k_[metal]),
            "data/desk/funds.parquet",
            f"different funds of {metal}, 2024 to 16 Nov 2026",
        )
    for col, name in (("traded", "traded_storms"), ("given away", "given_storms")):
        k_ = 1 - w.loc["without both storms", col] / w.loc["all", col]
        a(name, k_, share(k_), "money_without_storms", f"1 minus without both storms over all, {col}")
    x = t["money_check"].set_index(["days", "trading days later"]).loc[("cheap", 20), "behind metal"].sum()
    a(
        "cheap_ahead",
        -x,
        f"Rs {tens(x)} crore",
        "money_check",
        "cheap, 20 trading days later, behind metal, both metals, sign turned",
        "rounded to tens",
    )
    x = d["funds"][d["funds"]["date"].eq(pd.Timestamp("2026-02-02")) & d["funds"]["metal"].isin(ev.METALS)]
    x = x[x["crore"].gt(0) & x["dev_avg"].le(-op.FROM_BPS)]
    k_ = -op.paid_off_usual(x, x["dev_avg"]).sum()
    led.add(
        "given_2feb",
        k_,
        f"Rs {tens(k_)} crore",
        "data/desk/funds.parquet",
        "2 Feb 2026, sum of crore x nav / avg x dev_avg where at most -50 bps",
        "rounded to tens",
    )
    k_ = t["money_other_yardstick"]["overpaid"].iloc[0]
    a(
        "overpaid_other",
        k_,
        f"Rs {k_:,.0f} crore",
        "money_other_yardstick",
        "overpaid",
        "against the middle fund of the same metal and day",
    )
    k_ = (
        w.loc["all", "behind metal 20 days later"]
        - w.loc["without 20 and 21 January 2026", "behind metal 20 days later"]
    )
    a(
        "behind_two_days",
        k_,
        f"Rs {tens(k_)} crore",
        "money_without_storms",
        "all minus without 20 and 21 January 2026, behind metal 20 days later",
        "rounded to tens",
    )
    y = t["money_funds"].set_index("fund")["per_100_rupees"]
    for fund in ("GOLDETF", "GOLDBEES", "TATAGOLD", "SILVERAG", "SILVERBEES", "TATSILV"):
        a(
            f"lakh_{fund}",
            1000 * y[fund],
            f"Rs {tens(1000 * y[fund])}",
            "money_funds",
            f"{fund}, overpaid per Rs 100 times 1,000",
            "on every Rs 1 lakh traded",
        )
    for who, key in (
        ("buyer", "buyer"),
        ("holder", "holder"),
    ):
        q, r = f[who], f"gold, {'2010 to 2023' if who.endswith('old') else NEW}, {key}"
        a(
            f"{who}_rs",
            q["rupees on 1 lakh"],
            f"Rs {tens(q['rupees on 1 lakh'])}",
            "other_fund",
            f"{r}, rupees on 1 lakh",
            "rounded to tens",
        )
        a(f"{who}_better", q["better"], whole(q["better"]), "other_fund", f"{r}, better")
        a(f"{who}_events", q["events"], whole(q["events"]), "other_fund", f"{r}, events")
    q = f["buyer"]
    a("buyer_low", q["low"], f"Rs {tens(q['low'])}", "other_fund", "gold, 2024 to 2026, buyer, low")
    a("buyer_high", q["high"], f"Rs {tens(q['high'])}", "other_fund", "gold, 2024 to 2026, buyer, high")
    a(
        "buyer_worst",
        q["worst event"],
        f"Rs {q['worst event']:,.0f}",
        "other_fund",
        "gold, 2024 to 2026, buyer, worst event",
    )
    a(
        "buyer_later",
        q["bought a day later"],
        f"Rs {tens(q['bought a day later'])}",
        "other_fund",
        "gold, 2024 to 2026, buyer, bought a day later",
    )
    a(
        "buyer_single",
        q["single purchases better"],
        whole(q["single purchases better"]),
        "other_fund",
        "gold, 2024 to 2026, buyer, single purchases better",
    )
    a(
        "buyer_purchases",
        q["fund-days"],
        whole(q["fund-days"]),
        "other_fund",
        "gold, 2024 to 2026, buyer, fund-days",
    )
    o_ = t["other_fund_rows"]
    o_ = o_[
        o_["metal"].eq("gold")
        & o_["buyer"].notna()
        & o_["date"].between("2024-01-01", pd.Timestamp(d["meta"]["research_end"]))
    ]
    k_ = int(o_["event"].value_counts().head(2).sum())
    P = "data/desk/other.parquet"
    led.add(
        "other_last",
        o_["date"].max(),
        day(o_["date"].max()),
        P,
        "gold, 2024 to 16 Nov 2026, last date with a result",
    )
    led.add("other_two", k_, whole(k_), P, "gold, purchases in the two largest episodes")
    o_ = o_.merge(d["funds"][["date", "fund", "nav_old"]], on=["date", "fund"], how="left", validate="m:1")
    fresh = o_[~o_["nav_old"].fillna(False).astype(bool)]
    e_ = fresh.groupby("event")["buyer"].mean()
    place = "gold, buyer, only days with a new NAV"
    led.add(
        "other_old_nav",
        len(o_) - len(fresh),
        whole(len(o_) - len(fresh)),
        P,
        "gold, purchases on days with an old NAV (funds.nav_old)",
    )
    led.add("other_fresh_events", len(e_), whole(len(e_)), P, f"{place}, episodes")
    led.add("other_fresh_better", int((e_ > 0).sum()), whole((e_ > 0).sum()), P, f"{place}, episodes above 0")
    led.add(
        "other_fresh_rs",
        10 * e_.mean(),
        f"Rs {tens(10 * e_.mean())}",
        P,
        f"{place}, average per episode x 10",
        "rounded to tens",
    )
    q = t["other_fund"].set_index(["metal", "years", "who"]).loc[("silver", NEW, "buyer")]
    a("silver_better", q["better"], whole(q["better"]), "other_fund", "silver, 2024 to 2026, buyer, better")
    old = t["other_fund"].set_index(["years", "metal", "who"]).loc[("2010 to 2023", "gold", "buyer")]
    a("buyer_old", old["rupees on 1 lakh"], f"Rs {tens(old['rupees on 1 lakh'])}", "other_fund", "gold, 2010 to 2023, buyer, rupees on 1 lakh", "rounded to tens")  # fmt: skip
    a("buyer_old_better", old["better"], whole(old["better"]), "other_fund", "gold, 2010 to 2023, buyer, better")  # fmt: skip
    a("buyer_old_events", old["events"], whole(old["events"]), "other_fund", "gold, 2010 to 2023, buyer, events")  # fmt: skip
    a("silver_events", q["events"], whole(q["events"]), "other_fund", "silver, 2024 to 2026, buyer, events")
    v = f["against"]
    a(
        "own_dear_GOLDBEES",
        v.loc["GOLDBEES", "Mirae dear: middle"],
        f"Rs {tens(v.loc['GOLDBEES', 'Mirae dear: middle'])}",
        "money_mirae_against",
        "GOLDBEES, Mirae dear: middle",
        "rounded to tens; below 0: Mirae dearer",
    )
    k_ = v["all days: middle"].abs().max()
    if k_ >= 100:
        raise ValueError("on all days a rival differs by Rs 100 or more: rewrite the text")
    a("against_all_days", k_, "Rs 100", "money_mirae_against", "largest of all days: middle, below this")
    for rival in ("TATAGOLD", "SILVERBEES"):
        a(
            f"against_{rival}",
            v.loc[rival, "rival dear: middle"],
            f"Rs {tens(v.loc[rival, 'rival dear: middle'])}",
            "money_mirae_against",
            f"{rival}, rival dear: middle",
            "rounded to tens",
        )

    # G4, the price chain of the panel's own example, Mirae's fund
    for fund, key in (("GOLDETF", "gold"),):
        r = t[f"chain_{fund}"].iloc[0]
        c_ = {"etf": r["ETF %"], "points": {k_: r[ch.NAMES[k_].replace("\n", " ")] for k_ in ch.NAMES}}
        parts, total = ev.rounded(c_)
        file = f"chain_{fund}"
        a(f"{key}_world", r["world %"], pct(r["world %"], 0), file, "row 1, world %")
        a(f"{key}_etf", r["ETF %"], pct(r["ETF %"], 0), file, "row 1, ETF %")
        a(f"{key}_world_1", r["world %"], pct(r["world %"]), file, "row 1, world %")
        a(f"{key}_etf_1", total, pct(total), file, "row 1, ETF %")
        for k_, v_ in parts.items():
            a(
                f"{key}_{k_}",
                c_["points"][k_],
                signed(v_),
                file,
                f"row 1, {ch.NAMES[k_].replace(chr(10), ' ')}",
                "rounded so that the links add up as printed",
            )
    oct_ = t["chain_SILVERBEES"].iloc[4]
    a("oct_silver", oct_["ETF %"], pct(oct_["ETF %"]), "chain_SILVERBEES", "1 Oct to 15 Oct 2025, ETF %")
    a(
        "oct_india",
        oct_["Price in India against import cost"],
        f"{oct_['Price in India against import cost']:.1f}",
        "chain_SILVERBEES",
        "1 Oct to 15 Oct 2025, Price in India against import cost",
    )

    # tables of the report
    led.table("call_days_ahead", c, f"{run}/call_days_ahead.csv")
    led.table("call_by_stage", st, f"{run}/call_by_stage.csv")
    led.table("alarm_spells", t["alarm_spells"], f"{run}/alarm_spells.csv")
    led.table("alarm_breaks", t["alarm_breaks"], f"{run}/alarm_breaks.csv")
    led.table("money_without_storms", t["money_without_storms"], f"{run}/money_without_storms.csv")
    led.table("other_fund", t["other_fund"], f"{run}/other_fund.csv")
    led.table("chain_GOLDETF", t["chain_GOLDETF"], f"{run}/chain_GOLDETF.csv")
    led.table("chain_SILVERAG", t["chain_SILVERAG"], f"{run}/chain_SILVERAG.csv")


def _bp(bps: float, digits: int = 1) -> str:
    return f"{abs(bps) / 100:.{digits}f}%"


def _exam(led: Ledger, d: dict, settings: Settings) -> None:
    run = f"runs/{d['meta']['exam_run']}"
    led.add("exam_run", d["meta"]["exam_run"], d["meta"]["exam_run"], "data/desk/meta.json", "exam_run")
    led.add("us_run", US_RUN, US_RUN, "records/STATUS.md", "key frozen artefacts")
    g = exam.gold_rule(settings)
    M = f"{run}/money.csv"
    led.add("gold_months", g["months"], whole(g["months"]), M, "H-FUND, main case, n")
    led.add("gold_rule", g["rule"], signed(g["rule"], 1, "%"), M, "H-FUND, main case, pct_a_year")
    led.add("gold_low", g["low"], signed(g["low"]), M, "H-FUND, main case, lo")
    led.add("gold_high", g["high"], signed(g["high"]), M, "H-FUND, main case, hi")
    led.add("gold_always", g["always"], signed(g["always"], 1, "%"), M, "H-FUND, always futures, pct_a_year")
    x = exam.failed_trades(settings)
    T = f"{run}/trades.csv"
    for key, name in (("H-TRADE", "trade"), ("H-SIMPLE", "every")):
        for tail, more, where in (
            ("", "", "all months"),
            (" calm", "_calm", "without October 2025 and February 2026"),
        ):
            v = x[key + tail]
            led.add(
                f"{name}{more}_n", v["trades"], whole(v["trades"]), T, f"{key}, Rs 1 lakh, {where}, trades"
            )
            led.add(
                f"{name}{more}_rs",
                v["rupees"],
                gain(v["rupees"]),
                T,
                f"{key}, Rs 1 lakh, {where}, net x 10",
                "rounded to tens",
            )
            led.add(
                f"{name}{more}_low",
                v["low"],
                gain(v["low"]),
                T,
                f"{key}, Rs 1 lakh, {where}, lo x 10",
                "rounded to tens",
            )
            led.add(
                f"{name}{more}_high",
                v["high"],
                gain(v["high"]),
                T,
                f"{key}, Rs 1 lakh, {where}, hi x 10",
                "rounded to tens",
            )
    w = exam.warnings(settings).set_index(["method", "level"])
    W = f"{run}/warnings.csv"
    led.add(
        "brk_all",
        w.loc[("final", "HIGH"), "breakdowns"],
        whole(w.loc[("final", "HIGH"), "breakdowns"]),
        W,
        "IN, 5 days, final, breakdowns",
    )
    led.add(
        "brk_any",
        w.loc[("final", "HIGH"), "all_days"],
        share(w.loc[("final", "HIGH"), "all_days"]),
        W,
        "IN, 5 days, final, all_days",
    )
    for m, name in (("final", "ours"), ("B3", "simple")):
        for lev in ("HIGH", "WATCH"):
            led.add(
                f"brk_{name}_{lev}",
                w.loc[(m, lev), "warned"],
                whole(w.loc[(m, lev), "warned"]),
                W,
                f"IN, 5 days, {m}, {lev}, warned",
            )
            led.add(
                f"brk_{name}_{lev}_share",
                w.loc[(m, lev), "followed"],
                share(w.loc[(m, lev), "followed"]),
                W,
                f"IN, 5 days, {m}, {lev}, followed",
            )
    v = pd.read_csv(settings.path("reports") / "evaluation" / "lockbox_verdicts.csv")
    led.table("verdicts", v, "reports/evaluation/lockbox_verdicts.csv")
    z = v.set_index(["test", "market"])
    V = "reports/evaluation/lockbox_verdicts.csv"
    led.add(
        "change_gain",
        z.loc[("H-DPREM", "IN"), "diff"],
        share(z.loc[("H-DPREM", "IN"), "diff"]),
        V,
        "H-DPREM, IN, diff",
    )
    done = v[~v["test"].str.contains("one market")]
    added_ = pd.read_csv(settings.path("runs") / d["meta"]["exam_run"] / "added_rules.csv").query(
        "judged == True"
    )
    A2 = f"{V} and {run}/added_rules.csv"
    led.add(
        "tests_all",
        len(done) + len(added_),
        whole(len(done) + len(added_)),
        A2,
        "all tests fixed beforehand, each market counted",
    )
    met = int(done["holds"].sum() + added_["holds"].sum())
    led.add("tests_met", met, whole(met), A2, "holds")
    main = v[v["test"].isin(["H-CARRY", "H-TRADE", "H-REV"]) & v["market"].eq("IN")]
    led.add("main_tests", len(main), whole(len(main)), V, "H-CARRY, H-TRADE, H-REV")
    led.add(
        "main_met",
        int(main["holds"].sum()),
        "none" if not main["holds"].sum() else whole(main["holds"].sum()),
        V,
        "H-CARRY, H-TRADE, H-REV, holds",
    )
    e = z.loc[("H-EXPL", "both")]
    led.add("cause_right", e["events"], whole(e["events"]), V, "H-EXPL, both, events")
    led.add("cause_all", e["rows"], whole(e["rows"]), V, "H-EXPL, both, rows")
    added = pd.read_csv(settings.path("runs") / d["meta"]["exam_run"] / "added_rules.csv")
    led.table("added", added, f"{run}/added_rules.csv")
    q = added[added["test"].eq("H-TRADE-2") & added["judged"].eq(True)].iloc[0]  # noqa: E712
    led.add(
        "trade2_rs",
        10 * q["value"],
        gain(10 * q["value"]),
        f"{run}/added_rules.csv",
        "H-TRADE-2, judged, value x 10",
        "rounded to tens",
    )
    led.add("trade2_n", q["n"], whole(q["n"]), f"{run}/added_rules.csv", "H-TRADE-2, judged, n")
    q = added[added["test"].eq("H-FUND-2") & added["judged"].eq(True)].iloc[0]  # noqa: E712
    led.add(
        "calm_rule",
        q["value"],
        signed(q["value"], 1, "%"),
        f"{run}/added_rules.csv",
        "H-FUND-2, judged, value",
    )

    # the breakdown card per metal, exam years, 5 days ahead
    h = exam.high_evenings(d, settings.params_v2.THR_HIGH["IN"][5])
    R = "data/desk/exam_risk.parquet"
    for metal in ev.METALS:
        for days, tail in (("all", ""), ("storms", "_storms"), ("outside", "_outside")):
            r, place = h.loc[(metal, days)], f"{metal}, 2024 to 2026, at HIGH, {days}"
            led.add(f"high_{metal}{tail}_n", r["evenings"], whole(r["evenings"]), R, f"{place}, evenings")
            led.add(f"high_{metal}{tail}_hits", r["followed"], whole(r["followed"]), R, f"{place}, followed")
        r = h.loc[(metal, "all")]
        led.add(f"high_{metal}_said", r["said"], share(r["said"]), R, f"{metal}, at HIGH, mean of p")
        led.add(
            f"high_{metal}_came",
            r["followed"] / r["evenings"],
            share(r["followed"] / r["evenings"]),
            R,
            f"{metal}, at HIGH, mean of y",
        )
    q = pd.read_csv(settings.path("runs") / d["meta"]["exam_run"] / "slices.csv")
    q = q[q["target"].eq("y") & q["horizon"].eq(5) & q["market"].eq("IN")].set_index("slice")
    for name, at in (("all", "all"), ("gold", "fund group IN_GOLD"), ("silver", "fund group IN_SILVER")):
        for col, who in (
            ("pr_auc_final", "ours"),
            ("pr_auc_B3", "simple"),
            ("pr_auc_B2", "table"),
            ("pr_auc_B1", "gap"),
        ):
            led.add(
                f"score_{name}_{who}",
                q.at[at, col],
                f"{q.at[at, col]:.3f}",
                f"{run}/slices.csv",
                f"y, IN, 5 days, {at}, {col}",
            )
    for metal in ev.METALS:
        led.add(
            f"high_{metal}_dates",
            h.at[(metal, "all"), "dates"],
            whole(h.at[(metal, "all"), "dates"]),
            R,
            f"{metal}, 2024 to 2026, at HIGH, different evenings",
        )
    b_ = d["breakdowns"].merge(
        d["funds"].drop_duplicates("instrument_id")[["instrument_id", "metal", "mirae"]], on="instrument_id"
    )
    k_ = int((b_["metal"].eq("overseas") & b_["mirae"]).sum())
    led.add(
        "overseas_breakdowns",
        k_,
        whole(k_),
        "data/desk/breakdowns.parquet",
        "Mirae's overseas ETFs, 2024 to 16 Nov 2026, rows",
    )
    g_ = pd.read_csv(settings.path("runs") / d["meta"]["exam_run"] / "gold_months.csv").set_index("month")[
        "rule: main case"
    ]
    for year in ("2024", "2025", "2026"):
        k_ = 100 * g_[g_.index.str.startswith(year)].sum()
        led.add(
            f"gold_{year}",
            k_,
            signed(k_, 1, "%"),
            f"{run}/gold_months.csv",
            f"rule: main case, sum of the months of {year}",
        )
    u = (
        pd.read_csv(settings.path("runs") / US_RUN / "warnings.csv")
        .query("horizon == 5 and method == 'final' and level == 'HIGH'")
        .iloc[0]
    )
    led.add(
        "us_breakdowns",
        u["breakdowns"],
        whole(u["breakdowns"]),
        f"runs/{US_RUN}/warnings.csv",
        "US, 5 days, final, HIGH, breakdowns",
    )
    led.add(
        "us_warned",
        u["warned"],
        whole(u["warned"]),
        f"runs/{US_RUN}/warnings.csv",
        "US, 5 days, final, HIGH, warned",
    )

    # the daily gold signal at every contract change since 2024
    b = d["gold_book"]
    b = b[
        b["start"].ge("2024-01-01")
        & b["known"].le(ev.last_evening(d))
        & b["signal"].isin(["metal", "futures"])
    ]
    ok = (b["future"] < 0) == b["signal"].eq("metal")
    led.add(
        "book_n",
        len(b),
        whole(len(b)),
        "data/desk/gold_book.parquet",
        "contract changes since 2024 with a signal and a known result",
    )
    led.add(
        "book_right",
        int(ok.sum()),
        whole(ok.sum()),
        "data/desk/gold_book.parquet",
        "of these: future below 0 when it said metal, above 0 when it said futures",
    )
    k_ = int((b["future"] < 0).sum())
    led.add("book_always_metal", k_, whole(k_), "data/desk/gold_book.parquet", "of these: future below 0")
    led.table("gold_book", b.assign(right=ok), "data/desk/gold_book.parquet", "since 2024, result known")


def _evenings(led: Ledger, d: dict, settings: Settings) -> None:
    """The two evenings shown, and what came after them."""
    F, days = "data/desk/funds.parquet", pd.DatetimeIndex(d["days"]["date"])
    e = ev.evening(d, EVE, None, settings)
    c = d["calls"][d["calls"]["date"].eq(EVE) & d["calls"]["horizon"].eq(5)].set_index("instrument_id")
    price = d["funds"].set_index(["fund", "date"])
    later, after = days[days.searchsorted(EVE) + 5], days[days.searchsorted(EVE) + 1]
    for m in e["mirae"][:1]:  # the text follows GOLDETF
        r, name = m["row"], m["row"]["fund"]
        x = c.loc[r["instrument_id"]]
        led.add(f"eve_{name}", r["gap_bps"], _bp(r["gap_bps"]), F, f"{name}, 21 Jan 2026, gap_bps")
        led.add(
            f"eve_{name}_said",
            x["said"],
            f"{x['said'] / 100:.1f}",
            "data/desk/calls.parquet",
            f"{name}, 21 Jan 2026, 5 days, said",
        )
        led.add(
            f"eve_{name}_went",
            x["fell"],
            f"{x['fell'] / 100:.1f}",
            "data/desk/calls.parquet",
            f"{name}, 21 Jan 2026, 5 days, fell",
        )
        q = 100 * (price.at[(name, later), "close"] / price.at[(name, EVE), "close"] - 1)
        led.add(
            f"eve_{name}_price",
            q,
            signed(q, 1, "%"),
            F,
            f"{name}, close {later:%d %b %Y} against 21 Jan 2026",
        )
        for col, word in (("close", "price"), ("nav", "nav")):  # the evening after
            q = 100 * (price.at[(name, after), col] / price.at[(name, EVE), col] - 1)
            led.add(
                f"next_{name}_{word}",
                q,
                signed(q, 1, "%"),
                F,
                f"{name}, {col} {after:%d %b %Y} against 21 Jan 2026",
            )
        one = (
            d["calls"][d["calls"]["date"].eq(EVE) & d["calls"]["horizon"].eq(1)]
            .set_index("instrument_id")
            .loc[r["instrument_id"]]
        )
        led.add(
            f"next_{name}_said",
            one["said"],
            f"{one['said'] / 100:.1f}",
            "data/desk/calls.parquet",
            f"{name}, 21 Jan 2026, 1 day, said",
        )
        led.add(
            f"next_{name}_went",
            one["fell"],
            f"{one['fell'] / 100:.1f}",
            "data/desk/calls.parquet",
            f"{name}, 21 Jan 2026, 1 day, fell",
        )
    o = next(c_ for c_ in e["signals"] if c_["kind"] == "buy_other_fund" and c_["fund"] == "GOLDETF")
    led.add("eve_other", o["level"], o["level"], "data/desk/other.parquet", "GOLDETF, 21 Jan 2026, other")
    led.add(
        "eve_other_rs",
        10 * o["value"],
        ev.rupees(o["value"]),
        "data/desk/other.parquet",
        "GOLDETF, 21 Jan 2026, cheaper by x 10",
        "on metal worth Rs 1 lakh, after costs",
    )
    q = d["other"][d["other"]["date"].eq(EVE) & d["other"]["fund"].eq("GOLDETF")].iloc[0]
    led.add(
        "eve_other_got",
        10 * q["buyer"],
        f"Rs {tens(10 * q['buyer'])}",
        "data/desk/other.parquet",
        "GOLDETF, 21 Jan 2026, buyer x 10",
        "on Rs 1 lakh after 20 trading days",
    )

    own = {x["fund"]: x for x in exam.own_breakdowns(d, days)}
    s, R = own["SILVERAG"], "data/desk/risk.parquet"
    case = s["cases"][0]
    if len(s["cases"]) != 1 or own["GOLDETF"]["cases"]:
        raise ValueError("Mirae's two funds no longer have exactly one lasting breakdown: rewrite the texts")
    led.add("own_high", s["high"], whole(s["high"]), R, "SILVERAG, 2024 to 16 Nov 2026, evenings at HIGH")
    r = (
        d["risk"][d["risk"]["fund"].eq("SILVERAG")]
        if "fund" in d["risk"]
        else d["risk"][d["risk"]["instrument_id"].eq(price.at[("SILVERAG", RISK_EVE), "instrument_id"])]
    )
    r = r.set_index("date")
    near = r.loc[case["evenings"].index[0] : case["last"], "level_5"].eq("HIGH")
    led.add(
        "own_high_near",
        int(near.sum()),
        whole(near.sum()),
        R,
        "SILVERAG at HIGH from five evenings before the breakdown to its end",
    )
    led.add(
        "own_peak",
        case["largest"],
        _bp(case["largest"]),
        "data/desk/breakdowns.parquet",
        "SILVERAG, 16 Oct 2025, peak_dev_bps",
    )
    for t, row in case["evenings"].iterrows():
        led.add(f"path_{t:%d}", row["p_5"], ev.percent(row["p_5"]), R, f"SILVERAG, {day(t)}, p_5")
        led.add(f"path_{t:%d}_level", row["level_5"], row["level_5"], R, f"SILVERAG, {day(t)}, level_5")
    g = lambda t: float(price.at[("SILVERAG", pd.Timestamp(t)), "gap_bps"])  # noqa: E731
    led.add("own_eve_gap", g(RISK_EVE), _bp(g(RISK_EVE)), F, "SILVERAG, 14 Oct 2025, gap_bps")
    led.add(
        "own_two_later",
        g("2025-10-16"),
        _bp(g("2025-10-16")),
        F,
        "SILVERAG, 16 Oct 2025, gap_bps",
        "below usual",
    )
    if not (g(RISK_EVE) > 0 > g("2025-10-16")):
        raise ValueError("SILVERAG did not turn from dear to below usual: rewrite the texts")
    x = records.breakdown(
        d,
        RISK_EVE,
        days,
        "HIGH",
        (settings.params_v2.THR_WATCH["IN"][5], settings.params_v2.THR_HIGH["IN"][5]),
        "silver",
    )
    led.add(
        "then_n",
        x["n"],
        whole(x["n"]),
        "data/desk/exam_risk.parquet",
        "silver, HIGH, outcome known on 14 Oct 2025, rows",
    )
    led.add(
        "then_hits",
        x["hits"],
        "none" if x["hits"] == 0 else whole(x["hits"]),
        "data/desk/exam_risk.parquet",
        "silver, HIGH, outcome known on 14 Oct 2025, sum of y",
    )


def _live(led: Ledger, d: dict, settings: Settings) -> None:
    """The live log as it stands: counts of lines written in time, nothing else."""
    r = scorecard.build(d, settings)
    v, S = r["evenings"]["log"].value_counts(), "outputs/forward_log/monitors.csv"
    led.add("live_last", r["last"], day(r["last"]), S, "last complete evening")
    for k, name in (("in time", "live_in_time"), ("late", "live_late"), ("missing", "live_missing")):
        led.add(name, int(v.get(k, 0)), whole(v.get(k, 0)), S, f"evenings since 23 Dec 2026, {k}")
    t = scorecard.summary(r, True)
    led.table("live", t, "reports/forward/scorecard.md", "written before the outcome")
    names = {
        "Premium call": "call",
        "Market alarm*": "alarm",
        "Another gold ETF*": "other",
        "Another silver ETF*": "other_silver",
        "Metal or future": "future",
    }
    for _, x in t.iterrows():
        for col in ("said", "judged", "right"):
            led.add(
                f"live_{names[x['signal']]}_{col}",
                int(x[col]),
                whole(x[col]),
                S,
                f"{x['signal']}, in time, {col}",
            )


def _us(led: Ledger, d: dict, settings: Settings) -> None:
    f = f"runs/{US_RUN}/oof"
    r = pd.read_parquet(
        settings.root / f / "rev_h5_US_core.parquet", columns=["instrument_id", "date", "dev_bps"]
    )
    r = r.merge(
        pd.read_parquet(
            settings.root / f / "dprem_e_h5_US_core.parquet", columns=["instrument_id", "date", "d"]
        ),
        on=["instrument_id", "date"],
    )
    v = (-r["d"] * np.sign(r["dev_bps"]) >= 0.5 * r["dev_bps"].abs())[r["d"].notna()].mean()
    led.add(
        "us_after_five",
        v,
        share(v),
        f"{f}/dprem_e_h5_US_core.parquet",
        "at least half gone after exactly five trading days",
    )
    x = d["us_exam"]
    led.add("us_gaps", len(x), whole(len(x)), "data/desk/us_exam.parquet", "rows")
    led.add("us_closed", x["y"].mean(), share(x["y"].mean()), "data/desk/us_exam.parquet", "mean of y")


def _later(led: Ledger, settings: Settings) -> None:
    """P23 to P26, by the reading rules of D-087, D-091, D-094 and D-096."""
    A, C, G, S = "data/derived/afternoon/table.csv", "data/derived/contra", "data/derived/oilgas", "data/derived/screen"  # fmt: skip
    f, E1 = added.afternoon(settings), "test E1, all cases, both metals"
    led.add("noon_episodes", f["episodes"], whole(f["episodes"]), A, f"{E1}, now_same_20, episodes")
    led.add("noon_better", f["better"], whole(f["better"]), A, f"{E1}, now_same_20, better")
    led.add("noon_better_later", f["better_later"], whole(f["better_later"]), A, f"{E1}, next_20, better")
    led.add("noon_gold", f["gold_episodes"], whole(f["gold_episodes"]), A, "test E1, all cases, gold, now_same_20, episodes")  # fmt: skip
    led.add("noon_same", f["same_day"], added.hundred(f["same_day"]), A, f"{E1}, now_same_20, rupees", "to the nearest Rs 100")  # fmt: skip
    led.add("noon_later", f["day_later"], added.hundred(f["day_later"]), A, f"{E1}, next_20, rupees", "to the nearest Rs 100")  # fmt: skip
    led.add("noon_without_low", f["without_low"], added.hundred(f["without_low"]), A, "test E1 less 35% at the close, all cases, both metals, now_same_20, rupees", "to the nearest Rs 100")  # fmt: skip
    led.add("noon_without_high", f["without_high"], added.hundred(f["without_high"]), A, "test E1 less 20% at the close, all cases, both metals, now_same_20, rupees", "to the nearest Rs 100")  # fmt: skip
    led.add("noon_dear", FROZEN.dear, f"{FROZEN.dear / 100:g}%", "src/esw/afternoon/rule.py", "FROZEN.dear")
    led.add("noon_worst", f["worst"], f"-Rs {tens(f['worst'])}", A, f"{E1}, now_same_20, worst episode")

    t, T = added.contra(settings), f"{C}/trade_table.csv"
    for name, k in (("contra_old", ("A", "choice", "all")), ("contra_new", ("A", "second", "all")), ("same_recent", ("B", "choice", "2021 to 2023")), ("same_april", ("B", "second", "since 1 April 2026")), ("same_rest", ("B", "second", "without the three best episodes, without the storms"))):  # fmt: skip
        r, where = t[k], f"Rs 1 lakh, rule {k[0]}, {added.YEARS[k[1]]}, {k[2]}"
        led.add(name, r["rupees"], added.rs(r["rupees"]), T, f"{where}, rupees")
        led.add(f"{name}_n", int(r["episodes"]), whole(r["episodes"]), T, f"{where}, episodes")
        led.add(f"{name}_gain", int(r["positive"]), whole(r["positive"]), T, f"{where}, positive")
        if np.isfinite(r["low"]):
            led.add(f"{name}_low", r["low"], added.rs(r["low"]), T, f"{where}, low")
            led.add(f"{name}_high", r["high"], added.rs(r["high"]), T, f"{where}, high")
    p = added.contra_parts(settings)
    for k in ("gap", "gap_closed", "interest", "rest", "cost"):
        led.add(f"contra_{k}", p.at[k, "choice"], f"Rs {abs(round(p.at[k, 'choice'])):,.0f}", f"{C}/parts_table.csv", f"Rs 1 lakh, rule A, both metals, all, 2015 to 2023, {k}")  # fmt: skip
    n = added.units(settings)
    for fund in ("GOLDETF", "SILVERAG"):
        u, U = added.units_facts(n, fund), f"{C}/units_needed.parquet"
        led.add(f"units_days_{fund}", u["days"], whole(u["days"]), U, f"{fund}, rows")
        led.add(f"units_quiet_{fund}", u["quiet"], whole(u["quiet"]), U, f"{fund}, to 2024, rows")
        led.add(f"units_one_{fund}", u["one"], whole(u["one"]), U, f"{fund}, to 2024, one block enough by both ways")  # fmt: skip
        led.add(f"units_thin_{fund}", u["thin"], whole(u["thin"]), U, f"{fund}, to 2024, one block enough and the day's trading worth less than it")  # fmt: skip
        led.add(f"units_late_{fund}", u["late"], whole(u["late"]), U, f"{fund}, since 2025, rows")
        led.add(f"units_late_one_{fund}", u["late_one"], "none" if u["late_one"] == 0 else whole(u["late_one"]), U, f"{fund}, since 2025, one block enough by both ways")  # fmt: skip
        led.add(f"units_block_{fund}", u["block_kg"], f"{u['block_kg']} kg", "reference/creation_rules_in.csv", f"{fund}, block")  # fmt: skip
    w = added.units_facts(n, "GOLDETF")["worst"]
    led.add("units_worst_low", w["kg_least"], whole(w["kg_least"]), f"{C}/units_needed.parquet", "GOLDETF, 21 Jan 2026, smaller of kg_book and kg_day")  # fmt: skip
    led.add("units_worst_high", w["kg_most"], whole(w["kg_most"]), f"{C}/units_needed.parquet", "GOLDETF, 21 Jan 2026, larger of kg_book and kg_day")  # fmt: skip
    q = added.units_paper(settings)
    for k in ("rupees", "low", "high"):
        led.add(f"maker_{k}", q[k], added.rs(q[k]), f"{C}/unit_table.csv", f"rule, 2015 to 2023, both, before costs, {k}")  # fmt: skip

    s = added.screen(settings)
    for m in ("gold", "silver"):
        for k in ("calm", "tense"):
            a, b = s["cells"][(m, "HIGH", k)], s["outside"][(m, "HIGH", k)]
            led.add(
                f"read_{m}_{k}", a[1], whole(a[1]), f"{S}/cases.parquet", f"{m}, HIGH, {k} market, sum of y"
            )
            led.add(
                f"read_{m}_{k}_n", a[0], whole(a[0]), f"{S}/cases.parquet", f"{m}, HIGH, {k} market, rows"
            )
            led.add(f"read_{m}_{k}_out", b[1], "none" if b[1] == 0 else whole(b[1]), f"{S}/cases.parquet", f"{m}, HIGH, {k} market, outside the storms, sum of y")  # fmt: skip
            led.add(f"read_{m}_{k}_out_n", b[0], whole(b[0]), f"{S}/cases.parquet", f"{m}, HIGH, {k} market, outside the storms, rows")  # fmt: skip
    g = sum(s["cells"][("gold", "HIGH", k)][2] for k in ("calm", "tense"))
    led.add("read_gold_real", g, whole(g), f"{S}/cases.parquet", "gold, HIGH, sum of y_real", "without breakdowns that need an old NAV")  # fmt: skip
    calm = s["cells"][("gold", "HIGH", "calm")][2]
    if calm != g or s["other_real"][1]:
        raise ValueError("the real gold cases no longer all lie in a calm market, or the reading keeps a real warning: rewrite section 6.10")  # fmt: skip
    led.add("read_other_real", s["other_real"][0], whole(s["other_real"][0]), f"{S}/breakdowns.parquet and {S}/every.parquet", "outside the storms since 2024, real, warned by HIGH")  # fmt: skip
    led.add("read_judged", s["judged"], whole(s["judged"]), f"{S}/cases.parquet", "HIGH, rows")
    led.add("read_shown", s["shown"], whole(s["shown"]), f"{S}/every.parquet", "HIGH since 2024, rows")
    a, b, R = s["today"], s["reading"], f"{S}/after_readings.parquet"
    for name, col in (("evenings", "false evenings outside"), ("warnings", "false warnings outside")):
        led.add(f"false_{name}", int(a[col]), whole(a[col]), R, f"today's screen, {col}")
        led.add(f"false_{name}_read", int(b[col]), whole(b[col]), R, f"HIGH only in a tense market, {col}")
    led.add("read_storm", int(b["storm warned"]), whole(b["storm warned"]), R, "HIGH only in a tense market, storm warned")  # fmt: skip
    for name, col in (("other", "other warned"), ("older", "older warned")):
        led.add(f"read_lost_{name}", int(a[col] - b[col]), whole(a[col] - b[col]), R, f"{col}, today less reading")  # fmt: skip
        led.add(f"read_of_{name}", int(a[col]), whole(a[col]), R, f"today's screen, {col}")

    from esw.oilgas.forecast import HORIZON

    led.add("og_days", HORIZON, whole(HORIZON), "src/esw/oilgas/forecast.py", "HORIZON", "trading days ahead")
    led.add("og_big", 1.0, "1%", "src/esw/oilgas/tables.py", "score: said >= 1.0", "from here on it counts as a warning")  # fmt: skip
    led.add("units_from", 100.0, "1%", "src/esw/contra/units.py", "units_needed: gap >= 100 bps", "a day counts as dear from here on")  # fmt: skip
    x, F = added.oilgas(settings), f"{G}/forecasts.parquet"
    for (fund, src), r in x.items():
        k = f"og_{fund}_{src}"
        led.add(k, r["error"], f"{r['error']:.2f}", F, f"{fund}, {src}, average of |behind - said|")
        led.add(f"{k}_simple", r["simple error"], f"{r['simple error']:.2f}", F, f"{fund}, {src}, best simple method ({r['best simple']})")  # fmt: skip
        led.add(f"{k}_n", r["cases"], whole(r["cases"]), F, f"{fund}, {src}, rows")
    r = x[("UNG", "E1")]
    led.add("og_ung_true", r["came true"], whole(r["came true"]), F, "UNG, E1, said 1 or more and behind 0.5 or more")  # fmt: skip
    led.add("og_ung_one", r["one_or_more"], whole(r["one_or_more"]), F, "UNG, E1, said 1 or more and behind 1 or more")  # fmt: skip
    led.add("og_ung_smallest", r["smallest"], f"{r['smallest']:.1f}", F, "UNG, E1, said 1 or more, smallest behind")  # fmt: skip
    led.add("og_ung_said", r["said 1 or more"], whole(r["said 1 or more"]), F, "UNG, E1, said 1 or more")
    for k, v in added.oilgas_already(settings).items():
        led.add(f"og_already_{k[-4:]}", v, f"{v:.0f}%", F, f"USO, {k}: share already in the next contract on the day of the forecast")  # fmt: skip
    for w_, r in added.pair(settings).items():
        for c, col in (("", "net"), ("_low", "low"), ("_high", "high")):
            led.add(f"pair_{w_}{c}", r[col], f"{r[col]:+.2f}%", f"{G}/pairs_all.parquet", f"{w_}, rule A, to 2019, {col}, % a month")  # fmt: skip
    from esw.oilgas import split

    z = pd.read_parquet(settings.path("derived") / "oilgas" / "split_daily.parquet")
    rows = []
    for fund, a_, b_ in (("USO", "2009-01-02", "2009-12-31"), ("USO", "2016-02-08", "2016-03-08"), ("UNG", "2019-12-31", "2020-12-31"), ("USO", "2025-12-31", "2026-11-16")):  # fmt: skip
        v, end = split.printed(split.split(z[z["fund"].eq(fund)].set_index("date"), a_, b_))
        rows.append({"fund": fund, "from": pd.Timestamp(a_), "to": pd.Timestamp(b_), **v, "end": end})
    led.table("og_split", pd.DataFrame(rows), f"{G}/split_daily.parquet", "dollars on $100, steps as printed")


def _all_logs(led: Ledger, d: dict, settings: Settings) -> None:
    """All five live logs at the time of writing."""
    now = clock_now()
    r = logs.build(d, settings, now)
    led.add("live_asof", now, f"{day(now)}, {ev.clock(now)}", "outputs/forward_log", "time of this count")
    led.table("live_all", logs.counts(r["states"]), "reports/forward/all_logs.md", "days per log")


__all__ = ["Figure", "Ledger", "build"]
