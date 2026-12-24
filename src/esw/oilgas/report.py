"""Results of P26 as one internal page: `python -m esw.oilgas.report` writes `reports/oilgas/oilgas_tests.md`. Every figure comes from the tables of
`esw.oilgas.run`."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.oilgas import curve as C
from esw.oilgas import split as S
from esw.oilgas import tables as T
from esw.oilgas.run import RULE_HASH
from esw.reporting.wording import DISCLAIMER, assert_output_ok

OUT = "reports/oilgas/oilgas_tests.md"
FIRST_RUN = "20261224-094754_oilgas_exam"  # before the review
CHECKS = {"main": "main result", "costs halved": "spreads halved", "costs doubled": "spreads doubled", "borrowing halved": "borrowing fee halved", "borrowing doubled": "borrowing fee doubled", "at NAV": "as if traded at the value"}  # fmt: skip


def md(rows) -> str:
    return pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True)


def n(v, d: int = 2, sign: bool = False) -> str:
    return "" if pd.isna(v) else f"{v + 0.0:{'+' if sign else ''},.{d}f}".replace("-0.00", "0.00") if d == 2 else f"{v:{'+' if sign else ''},.{d}f}"  # fmt: skip


def usable(d: pd.DataFrame, x: str) -> pd.Timestamp:
    """The last day with prices on or before `x`, or the first day of the table."""
    return d.index[max(0, int(d.index.searchsorted(pd.Timestamp(x), side="right")) - 1)]


def example(d: pd.DataFrame, a: str, b: str) -> dict:
    t = S.split(d, usable(d, a), usable(d, b)).set_index("step")["money"]
    return {k: t[k] for k in S.STEPS} | {"end": 100 + t.sum()}


def year_table(d: pd.DataFrame, fund: str) -> str:
    rows = []
    x = d.iloc[1:]
    for y in sorted(set(x.index.year)):
        a = d.index[d.index < pd.Timestamp(y, 1, 1)]
        a = a[-1] if len(a) else d.index[0]
        b = d.index[d.index.year == y][-1]
        if b <= a:
            continue
        r = example(d, a, b)
        w = x.loc[a:b].iloc[1:]
        src = "prices" if w["contracts"].eq("prices").mean() > 0.9 else "NAV" if w["contracts"].eq("fund").mean() > 0.9 else "both"  # fmt: skip
        rows.append({"year": f"{y}" + (" *" if (y == d.index[0].year or y == C.LAST_DAY.year) else ""), "quoted price": n(r["oil"], 1, True), "change of contracts": n(r["contracts_change"], 1, True), "interest": n(r["interest"], 1, True), "fee": n(r["fee"], 1, True),
                     "rest": n(r["rest"], 1, True) if src != "NAV" else "", "price against value": n(r["gap"], 1, True), f"$100 in {fund} became": n(r["end"], 1), "contracts from": src})  # fmt: skip
    return md(rows)


def largest_rest(d: pd.DataFrame) -> float:
    """Largest unexplained rest of a full year with contract prices, in %."""
    x = d.iloc[1:]
    x = x[x["contracts"].eq("prices")]
    g = 100 * x["rest"].groupby(x.index.year).sum()
    full = x.groupby(x.index.year).size() >= 200
    return float(g[full].abs().max())


def forecast_row(name: str, d: pd.DataFrame, judged: bool = True) -> dict:
    r = T.score(d)
    if not r["cases"]:
        return {"": name, "months": 0}
    ok = judged and r["cases"] >= 15
    return {"": name, "months": r["cases"], "fell behind on average": n(r["behind"], 2, True), "error of the forecast": n(r["error"]), "best simple method": f"{n(r['simple error'])} ({r['best simple']})",
            "difference, range": f"{n(r['low'], 2, True)} to {n(r['high'], 2, True)}" if not pd.isna(r["low"]) else "", "within 0.5 point": f"{r['within 0.5']} of {r['cases']}", "within 1 point": f"{r['within 1']} of {r['cases']}",
            "said 1% or more, came true": f"{r['came true']} of {r['said 1 or more']}", "largest miss": n(r["worst"], 1), "mark a / b": f"{mark(r, 'a')} / {mark(r, 'b')}" if ok else "not judged"}  # fmt: skip


def forecasts(f: pd.DataFrame) -> str:
    rows = []
    for k in ("USO", "UNG"):
        x = f[f["fund"].eq(k)]
        e1 = x[x["source"].eq("E1")]
        rows += [forecast_row(f"{k}, learning years to 2019", x[x["source"].eq("learn")], False), forecast_row(f"**{k}, E1: January 2020 to March 2024**", e1), forecast_row(f"{k}, E1 without March to June 2020", T.without_spring(e1), False)]  # fmt: skip
        if k == "USO":
            rows.append(forecast_row("USO, only while it held several months", e1[e1["until"].gt(C.MIXED[0])], False))  # fmt: skip
        e2 = x[x["source"].eq("E2")]
        rows.append(forecast_row(f"**{k}, E2: from April 2024**", e2))
        if k == "USO":
            rows += [forecast_row("USO, April 2024 to 2025", e2[e2["date"].lt("2026")], False), forecast_row("USO, 2026", e2[e2["date"].ge("2026")], False)]  # fmt: skip
    rows.append(forecast_row("**BNO, E2: from August 2023**", f[f["fund"].eq("BNO") & f["source"].eq("E2")]))
    return md(rows)


def every_day(e: pd.DataFrame) -> str:
    rows = []
    for (k, h), g in e.groupby(["fund", "horizon"]):
        for name, x in (("to 2019", g[g["date"].le(C.LEARN_END)]), ("January 2020 to April 2024", g[g["date"].gt(C.LEARN_END)])):  # fmt: skip
            err = (x["behind"] - x["said"]).abs()
            rows.append({"fund": k, "trading days ahead": h, "years": name, "days": len(x), "size of what happened": n(x["behind"].abs().mean()), "error": n(err.mean()), "middle error": n(err.median()), "within 1 point": f"{100 * err.le(1).mean():.0f}%"})  # fmt: skip
    return md(rows)


def misses(f: pd.DataFrame) -> str:
    x = f[f["source"].ne("learn")].assign(err=lambda d: (d["behind"] - d["said"]).abs()).nlargest(8, "err")
    return md([{"fund": r.fund, "from": f"{r.date:%d %b %Y}", "to": f"{r.until:%d %b %Y}", "said": n(r.said, 1, True), "true": n(r.behind, 1, True), "quoted price": n(r.oil, 1, True)} for r in x.itertuples()])  # fmt: skip


def up_and_lost(f: pd.DataFrame) -> pd.DataFrame:
    """Months in which the quoted price rose and the fund's value fell, and whether the evening's distance had said so."""
    x = f.dropna(subset=["said"])
    x = x[x["oil"].gt(0) & x["nav"].lt(0)]
    return x.assign(warned=x["said"].ge(0.5))


def pairs(t: pd.DataFrame) -> str:
    rows = []
    who = {
        "A": "A: distance 1% or more",
        "B": "B: always",
        "C": "C: holder changes funds, distance 1% or more",
    }
    years = {"learn": "to 2019", "exam": "2020 to 2026", "exam without spring 2020": "2020 to 2026 without March to June 2020"}  # fmt: skip
    m = t[t["check"].eq("main")].set_index(["pair", "rule", "years"])
    for w in ("oil", "gas"):
        for r, name in who.items():
            for y, yn in years.items():
                v = m.loc[(w, r, y)]
                rows.append({"pair": w, "rule": name, "years": yn, "months on": int(v["months"]), "episodes": n(v.get("episodes"), 0), "distance": n(v.get("distance")), "before costs": n(v.get("gross"), 2, True), "spreads": n(v.get("cost")), "borrowing": n(v.get("fee")),
                             "left a month, %": n(v.get("net"), 2, True), "range": f"{n(v['low'], 2, True)} to {n(v['high'], 2, True)}" if not pd.isna(v["low"]) else "", "months with a gain": n(v.get("with a gain"), 0), "worst month": n(v.get("worst"), 1)})  # fmt: skip
    return md(rows)


def pair_checks(t: pd.DataFrame) -> str:
    rows = []
    for c, name in CHECKS.items():
        r = {"": name}
        for w in ("oil", "gas"):
            for y, yn in (("learn", "to 2019"), ("exam without spring 2020", "2020 on, without spring 2020")):
                v = t[t["check"].eq(c) & t["rule"].eq("A") & t["pair"].eq(w) & t["years"].eq(y)].iloc[0]
                r[f"{w}, {yn}"] = n(v["net"], 2, True) + ("" if pd.isna(v["low"]) else f" ({n(v['low'], 2, True)} to {n(v['high'], 2, True)})")  # fmt: skip
        rows.append(r)
    return md(rows)


def load(s: Settings) -> dict:
    d = s.path("derived") / "oilgas"
    t = pd.read_parquet(d / "split_daily.parquet")
    return {"split": {f: g.drop(columns="fund").set_index("date") for f, g in t.groupby("fund")}, "f": pd.read_parquet(d / "forecasts.parquet"),
            "e": pd.read_parquet(d / "forecasts_every_day.parquet"), "p": T.pair_table(pd.read_parquet(d / "pairs_all.parquet"))}  # fmt: skip


def mark(r: dict, k: str) -> str:
    if k == "b" and not r["said 1 or more"]:
        return "no case"
    return "met" if r[f"mark {k}"] else "not met"


def ran_ahead(f: pd.DataFrame) -> tuple[int, int]:
    """Added after the result: the mirror of mark (b), months in which the fund was said to do at least 1% better."""
    x = f[f["said"].le(-1)]
    return int(x["behind"].le(-0.5).sum()), len(x)


def examples(sp: dict) -> str:
    """The question itself: the same 20 trading days or years in the news and in the fund."""
    cases = [("USO", "2016-02-08", "2016-03-08"), ("USO", "2008-12-31", "2009-12-31"), ("USO", "2015-12-31", "2016-12-31"), ("UNG", "2019-12-31", "2020-12-31"), ("UNG", "2024-10-15", "2024-11-12"), ("BNO", "2015-12-31", "2016-12-31"), ("USO", "2025-12-31", str(C.LAST_DAY.date()))]  # fmt: skip
    rows = []
    for f, a, b in cases:
        d = sp[f]
        r, i, j = example(d, a, b), usable(d, a), usable(d, b)
        rows.append({"fund": f, "from": f"{i:%d %b %Y}", "to": f"{j:%d %b %Y}", "quoted price": n(r["oil"], 1, True), "change of contracts": n(r["contracts_change"], 1, True), "interest": n(r["interest"], 1, True), "fee": n(r["fee"], 1, True), "rest": n(r["rest"], 1, True) if d.loc[i:j].iloc[1:]["contracts"].eq("prices").mean() > 0.9 else "", "price against value": n(r["gap"], 1, True), "**the ETF**": f"**{n(r['end'] - 100, 1, True)}**"})  # fmt: skip
    return md(rows)


def rest_table(sp: dict) -> str:
    rows = []
    for f in ("USO", "UNG"):
        x = sp[f].iloc[1:]
        x = x[x["contracts"].eq("prices")]
        g = 100 * x["rest"].groupby(x.index.year).sum()
        g = g[x.groupby(x.index.year).size() >= 200]
        bad = g[g.abs() >= 0.5]
        rows.append({"fund": f, "full years with contract prices": len(g), "rest below 0.5%": int((g.abs() < 0.5).sum()), "years above": ", ".join(f"{y} ({v:+.1f}%)" for y, v in bad.items()) or "none", "middle of a day": f"{1e2 * x['rest'].abs().median():.3f}%"})  # fmt: skip
    return md(rows)


def already_changed(s: Settings, f: pd.DataFrame) -> dict:
    """Share of USO that had moved to the next contract at the settlement of the decision day, equal steps supposed."""
    days = C.navs(s, C.LAST_DAY)["USO"].dropna().index
    w = C.next_share("USO", days, C.expiries("CL", s))
    x = f[f["fund"].eq("USO") & f["source"].eq("E2")]
    return {k: 100 * float(w.reindex(g).mean()) for k, g in (("2024 and 2025", x.loc[x["date"].lt("2026"), "date"]), ("2026", x.loc[x["date"].ge("2026"), "date"]))}  # fmt: skip


def page(s: Settings) -> str:
    x = load(s)
    sp, f, e, p = x["split"], x["f"], x["e"], x["p"]
    f = f.dropna(subset=["said", "average", "last month"])  # the same cases everywhere on the page
    done = already_changed(s, f)
    old = pd.read_csv(s.path("runs") / FIRST_RUN / "forecasts.csv", parse_dates=["date"])
    first = T.score(old[old["fund"].eq("BNO")])  # before the review
    bl = pd.read_parquet(s.path("derived") / "oilgas" / "pairs_learn.parquet")
    bl = bl[bl["pair"].eq("gas") & bl["rule"].eq("B") & bl["check"].eq("main")]
    sc = {(k, src): T.score(f[f["fund"].eq(k) & f["source"].eq(src)]) for k, src in (("USO", "learn"), ("USO", "E1"), ("USO", "E2"), ("UNG", "learn"), ("UNG", "E1"), ("UNG", "E2"), ("BNO", "E2"))}  # fmt: skip
    u = up_and_lost(f)
    ahead, ahead_n = ran_ahead(f)
    big = f[f["said"].ge(1)]
    crash = f[f["fund"].eq("USO") & f["date"].eq("2020-04-07")].iloc[0]
    pm = p[p["check"].eq("main")].set_index(["pair", "rule", "years"])
    now = example(sp["USO"], "2025-12-31", str(C.LAST_DAY.date()))
    ung1, uso1, uso2, bno2 = sc[("UNG", "E1")], sc[("USO", "E1")], sc[("USO", "E2")], sc[("BNO", "E2")]
    oa, ga = pm.loc[("oil", "A", "learn")], pm.loc[("gas", "A", "learn")]
    spring = pm.loc[("oil", "A", "exam")]
    return f"""# P26: US oil and gas ETFs, spot against future

Internal. Made by `python -m esw.oilgas.report` from `data/derived/oilgas/`. Rules and marks: `config/oilgas_rule.md`, committed before 2020 to 2026 was opened. "Quoted price" is the near futures contract, the oil or gas price in the news. All figures are in % or in dollars on $100, not in rupees.

## 1. The answers

**"Oil rose 10%, why did USO rise only 4%?"** Because the fund holds futures and changes them every month. If the next contract is dearer, the quoted price jumps to it and the fund does not. The split below is exact between any two days.

**It also works the other way.** From {usable(sp["USO"], "2025-12-31"):%d %B %Y} to {C.LAST_DAY:%d %B %Y} the quoted oil price rose {now["oil"]:.0f}% and USO {now["end"] - 100:.0f}%, because the next contract was cheaper at every change of contracts we have prices for.

**"How far will it fall behind next month?"** Today's distance between two contracts says it, without any model.
- **Gas (UNG), 2020 to March 2024, never looked at before:** average error {ung1["error"]:.2f} points; the best simple method {ung1["simple error"]:.2f}. When it said 1% or more, the fund did fall behind in {ung1["came true"]} of {ung1["said 1 or more"]} months. Both marks **met**.
- **Oil (USO), 2020 to March 2024:** error {uso1["error"]:.2f} against {uso1["simple error"]:.2f}. Mark (a) **not met**, as expected: USO held several months at once then. Since April 2024 it holds the near contract again: {uso2["error"]:.2f} against {uso2["simple error"]:.2f}, mark (a) met, but then most of its change is already made on the day of the forecast (section 3).
- **Brent (BNO), from August 2023:** {bno2["error"]:.2f} against {bno2["simple error"]:.2f}, mark (a) met.
- **"The price rose and I still lost":** in {len(u)} of {len(f)} fund-months the quoted price rose and the holder lost. In {int(u["warned"].sum())} of them the distance had said beforehand that the fund would fall behind by 0.5% or more (it said so in {int(f["said"].ge(0.5).sum())} fund-months altogether).

**"Can a pair earn it?" No.** Selling the near fund and buying the 12-month fund when the distance is 1% or more left {n(oa["net"], 2, True)}% a month in oil ({n(oa["low"], 2, True)} to {n(oa["high"], 2, True)}) and {n(ga["net"], 2, True)}% in gas ({n(ga["low"], 2, True)} to {n(ga["high"], 2, True)}) up to 2019. The range includes a loss for every rule tried. Since 2020 the oil pair was on in {int(spring["months"])} months only, and its gain is the crash of spring 2020, one event.

**Why the distance is no free money:** it is seen by everybody. In oil the pair met a distance of {oa["distance"]:.1f}% a month and got {oa["gross"]:.1f}% of it before costs, in gas {ga["distance"]:.1f}% and {ga["gross"]:.1f}%. The rest was not there to earn: prices of near and far contracts move against each other, and the 12-month fund pays for changes of contracts too.

## 2. The exact split

$100 in the ETF:

{examples(sp)}

Every line adds up to the ETF's own closing price. "Interest" is what the fund earns on its cash. "Price against value" is the ETF's premium and the hour and a half between 2:30 PM (settlement) and 4:00 PM (close).

**How much stays unexplained** (only where prices of single contracts exist):

{rest_table(sp)}

Mark "below 0.5% in every full year": {"met" if largest_rest(sp["USO"]) < 0.5 else "not met"} for USO, {"met" if largest_rest(sp["UNG"]) < 0.5 else "not met"} for UNG.

### USO by year

{year_table(sp["USO"], "USO")}

The columns are dollars on $100 put in at the start of the year, taken one after the other, not percent a year. So the same fee looks larger in a year in which the money grew and smaller in one in which most of it was lost.

### UNG by year

{year_table(sp["UNG"], "UNG")}

### BNO by year

{year_table(sp["BNO"], "BNO")}

\\* Not a full year. "Contracts from prices": the change of contracts is computed from the contracts' own prices and the rest is what nobody can explain. "NAV": no free prices of single contracts, or USO held several months; the change of contracts is then what the NAV leaves after price, interest and fee, and there is no rest. 20 April 2020, when oil closed at -$37.63, cannot be a first or last day.

## 3. How far will the fund fall behind in 20 trading days?

One case per fund and month, two weeks before the near contract ends. A quarter of the change is made at that day's settlement, the rest is still ahead; for USO since 2024 see below. In points of log %, close to normal % for small figures. Minus = the fund did better than the quoted price.

{forecasts(f)}

- **USO since 2024 is easier than it looks.** It now changes at the start of the month. On the decision day it had already moved {done["2024 and 2025"]:.0f}% (2024 and 2025) and {done["2026"]:.0f}% (2026) of its money. What the distance then says is mostly that the price in the news is about to switch to a contract the fund already holds. True, and useful to know, but not a warning of a cost still to come.
- USO, 2020 to March 2024, mark b: "met" rests on {uso1["said 1 or more"]} months, {int(T.score(f[f["fund"].eq("USO") & f["source"].eq("E1")])["said 1 or more"] - T.score(T.without_spring(f[f["fund"].eq("USO") & f["source"].eq("E1")]))["said 1 or more"])} of them in spring 2020.
- The archive copies hold settlements of zero to a few trading days before the decision day. This makes the forecast a little worse, not better.
- January to March 2009 is left out, because USO then changed all contracts on one day.
- **Mark a:** average error at most half of the best simple method's, whole range of the difference below 0. **Mark b:** when it says 1% or more, the fund falls behind by at least 0.5% in 9 of 10 months.
- All years and funds together: said 1% or more in {len(big)} months, came true in {int(big["behind"].ge(0.5).sum())}. *Added after the result:* said at least 1% **better** than the quoted price in {ahead_n} months, came true in {ahead}.
- UNG since April 2024 has only {sc[("UNG", "E2")]["cases"]} months, because the archive has few copies of the gas page. One Brent copy (8 December 2024) was dropped after the review, because no second source has its price; with it {first["cases"]} months and an error of {first["error"]:.2f}.

**Largest misses since 2020:**

{misses(f)}

From 7 April to 6 May 2020 the quoted oil price rose {np.expm1(crash["oil"] / 100) * 100:.0f}% and the value of USO fell {-np.expm1(crash["nav"] / 100) * 100:.0f}%. The distance had said {crash["said"]:.0f} points behind. Right in direction, far too small.

**Asked on any day**, not only two weeks before the change; neighbouring days overlap:

{every_day(e)}

**What it does not say:** where oil goes. Falling behind is not the same as losing money.

## 4. Can a pair earn it?

Sell the near fund short, buy the 12-month fund (USO and USL, UNG and UNL), both at the closing price of the day after the decision; sized so that it does not bet on oil. % of the near leg, per month.

{pairs(p)}

Ranges: 95% for A, 98.3% for B and C (extra tries); quarters drawn again; none with fewer than 8 months. Mark: whole range above 0 up to 2019 and the same sign since 2020 without spring 2020. **Not met by any rule, in oil or gas.**

The rule file says {float(bl["net"].mean()):+.2f}% for rule B in gas up to 2019; the table has one month more (decision of December 2019).

**Rule A under other assumptions:**

{pair_checks(p)}

UNL traded less than $20,000 on one of the two days in {int(ga["thin months"])} of {int(ga["months"])} months of rule A up to 2019, so even these costs are friendly.

## 5. Limits

- Free prices (Yahoo, agency, archive copies) are for research only.
- The forecast is arithmetic every futures trader knows. Its use is for people who buy the ETF and look at the oil price in the news.
- Borrowing fees and spreads of earlier years are not public; today's are used.
- The yearly returns of the funds and the crash of 2020 were known before the rule was written.
- Change of contracts for Brent cannot be checked against contract prices.
- An independent reviewer (an AI assistant) recomputed forecasts, split and pair with own code from the raw files; the figures agreed. Not checked by the reviewer: spreads, borrowing fees, distances rebuilt from the fund after April 2024 (used only to switch the pair on or off).

{DISCLAIMER}
"""


if __name__ == "__main__":
    st = get_settings()
    text = page(st)
    assert_output_ok(text)
    p = st.root / OUT
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    print(p, RULE_HASH[:12])
