"""What P23 to P26 found, for the dashboard, the final report and the scorecard. Every figure is read from the tables of those phases; none is
typed here. How each result may be told: D-087, D-091, D-094, D-096."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings

LAKH = "Rs 1 lakh"
YEARS = {"choice": "2015 to 2023", "second": "2024 to 2026"}
STEP = (
    "gap",
    "gap_closed",
    "rest",
    "interest",
    "cost",
    "net",
)  # columns of the parts table, `cost` is a cost
EXAMS = {"E1": "January 2020 to March 2024", "E2": "since"}


def _derived(s: Settings | None):
    return (s or get_settings()).path("derived")


def hundred(x: float) -> str:
    """ "Rs 1,100": to the nearest Rs 100, because these figures are not known better than that."""
    return f"Rs {round(abs(x), -2):,.0f}"


def rs(x: float) -> str:
    """ "+Rs 276", "-Rs 7"."""
    return f"{'-' if round(x) < 0 else '+'}Rs {abs(round(x)):,.0f}"


# ---------------------------------------------------------------- P23: the afternoon signal
def afternoon(s: Settings | None = None) -> dict:
    """The main test of 2010 to 2023: another fund instead of the dear one, bought the same afternoon or at the next close, sold after 20
    trading days, after trading costs. Only purchases that have both results (D-087)."""
    whole = t = pd.read_csv(_derived(s) / "afternoon" / "table.csv")
    t = t[t["test"].eq("E1") & t["cases"].eq("all")].set_index(["metal", "result"])
    now, later = t.loc[("both", "now_same_20")], t.loc[("both", "next_20")]
    x = whole[whole["metal"].eq("both") & whole["cases"].eq("all") & whole["result"].eq("now_same_20")].set_index("test")["rupees"]  # fmt: skip
    c = pd.read_parquet(_derived(s) / "afternoon" / "cases.parquet", columns=["test", "date"])
    return {"episodes": int(now["episodes"]), "better": int(now["better"]), "better_later": int(later["better"]), "same_day": now["rupees"], "day_later": later["rupees"],
            "worst": now["worst episode"], "without_low": x["E1 less 35% at the close"], "without_high": x["E1 less 20% at the close"], "last_signal": c.loc[c["test"].eq("hours"), "date"].max(), "gold_episodes": int(t.loc[("gold", "now_same_20"), "episodes"]), "silver_episodes": int(t.loc[("silver", "now_same_20"), "episodes"])}  # fmt: skip


def afternoon_sentence(s: Settings | None = None) -> str:
    f = afternoon(s)
    return (f"Tested on 2010 to 2023: whoever bought another ETF of the same metal instead of the dear one had about {hundred(f['day_later'])} (bought a day later) to {hundred(f['same_day'])} (same day) more on Rs 1 lakh after 20 trading days, costs included. "
            f"Better in {f['better']} of {f['episodes']} episodes the same day, in {f['better_later']} a day later. {f['gold_episodes']} of the {f['episodes']} are gold; in silver nothing is proven.")  # fmt: skip


def afternoon_limit(s: Settings | None = None) -> str:
    """What the test could not do."""
    f = afternoon(s)
    d = f["last_signal"]
    return (f"The test had no prices of 2:15 PM for these years: its signal is the day's average price, which contains the closing half hour. Without that half hour the same-day figure is about {hundred(f['without_low'])} to {hundred(f['without_high'])}. "
            f"A smaller loss or a larger gain than with the dear fund, not a profit by itself. On the hourly prices since 2024 the last such signal was on {d.day} {d:%B %Y}: on most afternoons the answer is \"nothing is dear\".")  # fmt: skip


def holder(value: dict) -> pd.Series:
    """The holder who switches from the dear gold ETF into another one, since 2024 (P20, D-073)."""
    t = value["other_fund"]
    return t[t["metal"].eq("gold") & t["who"].eq("holder") & t["years"].eq("2024 to 2026")].iloc[0]


# ---------------------------------------------------------------- P24: the contra trade, and units
def contra(s: Settings | None = None) -> dict[tuple[str, str, str], pd.Series]:
    """(rule, years, cases) -> one line of the test, orders of Rs 1 lakh. Rule A: a day later. B: the same day."""
    t = pd.read_csv(_derived(s) / "contra" / "trade_table.csv")
    t = t[t["size"].eq(LAKH)]
    return {(r["rule"], r["period"], r["what"]): r for _, r in t.iterrows()}


def contra_parts(s: Settings | None = None, rule: str = "A") -> pd.DataFrame:
    """Where the money of the trade goes, Rs on Rs 1 lakh, one column per span of years."""
    p = pd.read_csv(_derived(s) / "contra" / "parts_table.csv")
    p = p[p["size"].eq(LAKH) & p["metal"].eq("both") & p["cases"].eq("all") & p["rule"].eq(rule)]
    x = p.set_index("period").loc[list(YEARS), list(STEP)].T
    x.loc["cost"] *= -1
    return x


def units(s: Settings | None = None) -> pd.DataFrame:
    """Every day on which GOLDETF or SILVERAG closed 1% or more above its value, and how much new metal would have calmed it (two rough
    ways: `least`, `most`)."""
    n = pd.read_parquet(_derived(s) / "contra" / "units_needed.parquet")
    for a in ("kg", "blocks", "crore"):
        n[f"{a}_least"], n[f"{a}_most"] = (
            n[[f"{a}_book", f"{a}_day"]].min(axis=1),
            n[[f"{a}_book", f"{a}_day"]].max(axis=1),
        )
    return n


def units_facts(n: pd.DataFrame, fund: str, until: str = "2024-12-31") -> dict:
    """`one`: days up to `until` on which one block was enough by both ways."""
    x = n[n["fund"].eq(fund)].sort_values("date")
    quiet, worst = x[x["date"].le(until)], x.loc[x["gap"].idxmax()]
    one, late = quiet[quiet["blocks_most"].le(1)], x[x["date"].gt(until)]
    # `thin`: of the days in `one`, those on which the whole day's trading was worth less than that block
    return {"days": len(x), "quiet": len(quiet), "one": len(one), "thin": int(one["crore"].lt(one["crore_most"]).sum()), "late": len(late), "late_one": int(late["blocks_most"].le(1).sum()), "last": x["date"].iloc[-1], "worst": worst, "block_kg": 1 if x["metal"].iloc[0] == "gold" else 30}  # fmt: skip


def units_paper(s: Settings | None = None) -> pd.Series:
    """What a market maker had on paper before costs in 2015 to 2023. After costs nothing is quoted, because the cost of large sales is an
    estimate (D-091)."""
    u = pd.read_csv(_derived(s) / "contra" / "unit_table.csv")
    return u[u["kind"].eq("rule") & u["years"].eq("2015 to 2023") & u["metal"].eq("both") & u["result"].eq("before costs")].iloc[0]  # fmt: skip


# ---------------------------------------------------------------- P25: the risk screen
def screen(s: Settings | None = None) -> dict:
    """`cells`: (metal, level, "calm" or "tense") -> cases, followed, followed without an old NAV; `outside`: the same outside the storms;
    `today`, `reading`: the screen as it is, and HIGH counted only in a tense market."""
    x = pd.read_parquet(_derived(s) / "screen" / "cases.parquet")
    x = x.assign(market=np.where(x["tense"], "tense", "calm"))

    def count(d: pd.DataFrame) -> dict:
        g = d.groupby(["metal", "level", "market"])
        return {k: (len(v), int(v["y"].sum()), int(v["y_real"].sum())) for k, v in g}

    r = pd.read_parquet(_derived(s) / "screen" / "after_readings.parquet").set_index("reading")
    every, other = _other_warnings(s or get_settings())
    return {"cells": count(x), "outside": count(x[~x["storm"]]), "today": r.loc["today's screen"], "reading": r.loc["HIGH only in a tense market"], "shown": int((every["date"].ge("2024-01-01")).sum()), "judged": int(x["level"].eq("HIGH").sum()), "other_real": other}  # fmt: skip


FOUND = "(Found after the result; what this reading costs stands below.)"


def reading(metal: str, level: str, market: str) -> str:
    """How to read HIGH tonight. Found after the result, by the reviewer of P25."""
    if level != "HIGH":
        return ""
    if market == "calm":
        return f"How to read it: the whole {metal} ETF market is calm. In a calm market HIGH has almost never been followed by a lasting breakdown since 2024, so do not treat it as an alarm. {FOUND}"
    if metal == "gold":
        return "How to read it: the whole gold ETF market is tense. In gold HIGH has meant little since 2024 also then: a sign of a restless market, not a forecast. (Found after the result.)"
    return f"How to read it: the whole silver ETF market is tense. Only then has HIGH been followed by lasting breakdowns often, and nearly all of those lay in two storms. Take it seriously. {FOUND}"


def _other_warnings(s: Settings) -> tuple[pd.DataFrame, tuple[int, int]]:
    """All evenings at HIGH, and how many breakdowns outside the storms since 2024 that do not rest on an old NAV had a warning: with today's
    screen, and with HIGH counted only in a tense market."""
    from esw.screen import cases, judge

    d = _derived(s) / "screen"
    e, b = pd.read_parquet(d / "every.parquet"), pd.read_parquet(d / "breakdowns.parquet")
    b = b[b["real"] & ~cases.in_storm(b["onset"]) & b["onset"].ge("2024-01-01")]
    days = pd.DatetimeIndex(pd.read_parquet(s.root / "data" / "desk" / "days.parquet")["date"])
    high = e["p"] >= cases.limits(s)[1]
    n = tuple(int((judge.warned(b, e.assign(on=on), "on", days) > 0).sum()) for on in (high, high & e["tense"]))  # fmt: skip
    return e[high], n


def reading_price(f: dict) -> str:
    """The gain of the reading and its price in one breath."""
    a, b = f["today"], f["reading"]
    lost_now, lost_old = int(a["other warned"] - b["other warned"]), int(a["older warned"] - b["older warned"])  # fmt: skip
    return (f"Since 2024 this reading cuts the false evenings at HIGH outside the two storms from {a['false evenings outside']:.0f} to {b['false evenings outside']:.0f}, whole false warnings from {a['false warnings outside']:.0f} to {b['false warnings outside']:.0f}, "
            f"and keeps {'all ' if not b['lost'] else ''}{b['storm warned']:.0f} warnings of breakdowns inside the storms. Its price: {lost_now} of {a['other warned']:.0f} other warnings since 2024 and {lost_old} of {a['older warned']:.0f} in 2016 to 2023 would be lost"
            f"{' (counting only breakdowns that do not rest on an old NAV: all ' + str(f['other_real'][0]) + ' since 2024)' if f['other_real'][1] == 0 else ''}. "
            "It was found after the result was known, so only new days can prove it.")  # fmt: skip


# ---------------------------------------------------------------- P26: US oil and gas ETFs
def oilgas(s: Settings | None = None) -> dict[tuple[str, str], dict]:
    """(fund, "E1" or "E2") -> how good the forecast of the next 20 trading days was, against the best simple method."""
    from esw.oilgas.tables import score

    f = pd.read_parquet(_derived(s) / "oilgas" / "forecasts.parquet")
    f = f.dropna(subset=["said", "average", "last month"])
    out = {}  # `smallest`: rounded down, because it is told as "at least"
    for k in (("UNG", "E1"), ("UNG", "E2"), ("USO", "E1"), ("USO", "E2"), ("BNO", "E2")):
        x = f[f["fund"].eq(k[0]) & f["source"].eq(k[1])]
        big = x.loc[x["said"].ge(1.0), "behind"]
        out[k] = score(x) | {"from": x["date"].min(), "to": x["date"].max(), "one_or_more": int(big.ge(1.0).sum()), "smallest": np.floor(10 * big.min()) / 10}  # fmt: skip
    return out


def oilgas_already(s: Settings | None = None) -> dict[str, float]:
    """Share of USO (%) already moved to the next contract on the day of the forecast: the limit of its good figures (D-094)."""
    from esw.oilgas.report import already_changed

    s = s or get_settings()
    f = pd.read_parquet(_derived(s) / "oilgas" / "forecasts.parquet")
    return already_changed(s, f.dropna(subset=["said", "average", "last month"]))


def pair(s: Settings | None = None) -> dict[str, pd.Series]:
    """Selling the near fund and buying the 12-month fund when the distance is 1% or more, learning years to 2019, % a month."""
    from esw.oilgas.tables import pair_table

    t = pair_table(pd.read_parquet(_derived(s) / "oilgas" / "pairs_all.parquet"))
    t = t[t["check"].eq("main") & t["rule"].eq("A") & t["years"].eq("learn")].set_index("pair")
    return {w: t.loc[w] for w in ("oil", "gas")}


def missing(s: Settings | None = None) -> list[str]:
    """Tables of P23 to P26 that are not on this computer."""
    need = ("afternoon/table.csv", "contra/trade_table.csv", "contra/parts_table.csv", "contra/unit_table.csv", "contra/units_needed.parquet", "screen/cases.parquet", "screen/after_readings.parquet",
            "oilgas/forecasts.parquet", "oilgas/pairs_all.parquet", "oilgas/split_daily.parquet")  # fmt: skip
    return [n for n in need if not (_derived(s) / n).exists()]
