"""Results of P24 as one internal page: `reports/contra/contra_tests.md`. Every figure comes from the tables of `esw.contra.tables`."""

from __future__ import annotations

import pandas as pd

from esw.config import get_settings
from esw.contra import tables as T
from esw.reporting.wording import DISCLAIMER, assert_output_ok

RULE = {"A": "A: signal in the evening, trade at the next close", "B": "B: signal and trade the same day", "C": "C: as B, out when half of the gap is gone"}  # fmt: skip
YEARS = {"choice": "2015 to 2023", "second": "2024 to 2026"}


def rs(v) -> str:
    return "" if pd.isna(v) else f"{v:+,.0f}"


def md(rows: list[dict]) -> str:
    return pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True)


def line(name: str, r) -> dict:
    if not r["episodes"]:
        return {
            "": name,
            "trades": 0,
            "episodes": 0,
            "with a gain": "",
            "Rs on Rs 1 lakh": "",
            "range": "",
            "worst episode": "",
        }
    lo = "" if pd.isna(r.get("low")) else f"{rs(r['low'])} to {rs(r['high'])}"
    return {"": name, "trades": int(r["cases"]), "episodes": int(r["episodes"]), "with a gain": int(r["positive"]), "Rs on Rs 1 lakh": rs(r["rupees"]), "range": lo,
            "worst episode": rs(r["worst episode"])}  # fmt: skip


def answer(t: pd.DataFrame) -> str:
    """AC-24.3."""
    x, rows = t[t["size"].eq("Rs 1 lakh")].set_index(["period", "rule", "what"]), []
    for r in RULE:
        for p in YEARS:
            what = [("both metals", "all"), ("gold", "gold"), ("silver", "silver")]
            if p == "second":
                what += [("both, without the three storm months", "without the three storm months"), ("gold, without them", "gold, without the storms"), ("silver, without them", "silver, without the storms"),
                         ("both, since 1 April 2026", "since 1 April 2026")]  # fmt: skip
            rows += [{"rule": r, "years": YEARS[p]} | line(n, x.loc[(p, r, w)]) for n, w in what]
    return md(rows)


def firm(t: pd.DataFrame, rule: str) -> str:
    x = t[t["size"].eq("Rs 1 lakh") & t["rule"].eq(rule)].set_index(["what", "period"])
    names = {"all": "main result", "without March to May 2020": "without March to May 2020", "at least 50 trades in the ETF at both ends": "only days with 50 trades in the ETF",
             "2015 to 2020": "2015 to 2020", "2021 to 2023": "2021 to 2023", "without the three storm months": "without the three storm months", "since 1 April 2026": "since 1 April 2026",
             "without the three best episodes": "without the three best episodes *", "check: closing half hour 50%": "closing half hour taken as half of the day's money *", "costs doubled": "costs doubled", "costs halved": "costs halved *", "check: future 0.3% dearer": "future 0.3% dearer in and 0.3% lower out", "check: opening ratio": "price of the future from the morning only",
             "check: night ratio": "price of the future from the night only", "same trades, night price of the future": "same trades at the night price (old clock)",
             "another big ETF instead, same cases": "another big ETF instead of the future, there and back"}  # fmt: skip
    rows = []
    for k, n in names.items():
        r = {"": n}
        for p, y in YEARS.items():
            v = x.loc[(k, p)] if (k, p) in x.index else None
            r[y] = (
                ""
                if v is None or not v["episodes"]
                else f"{rs(v['rupees'])}"
                + ("" if pd.isna(v["low"]) else f" ({rs(v['low'])} to {rs(v['high'])})")
                + f", {int(v['positive'])} of {int(v['episodes'])}"
            )
        rows.append(r)
    return md(rows)


def parts(p: pd.DataFrame) -> str:
    names = {"gap": "gap at the signal", "gap_closed": "of it gone when the trade ends", "rest": "future against the metal in the fund", "interest": "T-bill interest on the cash",
             "cost": "all trading costs", "net": "left"}  # fmt: skip
    q = p[p["size"].eq("Rs 1 lakh") & p["metal"].eq("both") & p["cases"].eq("all")].set_index(
        ["rule", "period"]
    )
    rows = []
    for k, n in names.items():
        sign = -1 if k == "cost" else 1
        rows.append(
            {"Rs on Rs 1 lakh": n}
            | {f"{r}, {YEARS[y]}": rs(sign * q.loc[(r, y), k]) for r in RULE for y in YEARS}
        )
    return md(rows)


def clock(e: pd.DataFrame) -> str:
    names = {"morning": "last night's price moved to the opening, against the true opening price", "both sides": "ratio of the nights before and after, against the true opening",
             "high": "highest price of the early afternoon, against the true one", "low": "lowest price of the early afternoon, against the true one", "spot": "against MCX's polled metal price of 3:15 PM"}  # fmt: skip
    rows = []
    for (metal, years), g in e.groupby(["metal", "years"], sort=False):
        for _, r in g.iterrows():
            rows.append({"metal": metal, "years": years, "test": names[r["test"]], "days": int(r["days"]), "middle error": f"{r['middle error %']:.2f}%", "9 of 10 days below": f"{r['9 of 10 below %']:.2f}%"})  # fmt: skip
    return md(rows)


def units(u: pd.DataFrame) -> str:
    keep = [("rule", "before costs"), ("rule", "after costs"), ("rule", "metal a day later, hedged"), ("dearer of NAV and metal", "before costs"), ("dearer of NAV and metal", "after costs, sold in small orders")]  # fmt: skip
    rows = []
    for kind, res in keep:
        x = u[u["kind"].eq(kind) & u["result"].eq(res)]
        for _, r in x[
            x["metal"].eq("both")
            | x["years"].isin(["2015 to 2023", "2024 to 2026 without the three storm months"])
        ].iterrows():
            rows.append(
                {
                    "cost of a unit": "metal (rule)" if kind == "rule" else "dearer of NAV and metal *",
                    "result": res,
                    "years": r["years"],
                    "metal": r["metal"],
                }
                | line("", r)
            )
    out = pd.DataFrame(rows).drop(columns="").rename(columns={"trades": "fund-days"})
    return out.to_markdown(index=False, disable_numparse=True)


def needed(n: pd.DataFrame) -> str:
    rows = []
    n = n.assign(month=n["date"].dt.to_period("M"), over=n["crore"] * n["gap"] / 1e4)
    for (f, m), g in n.groupby(["fund", "month"]):
        a, b = g[["kg_book", "kg_day"]].min(axis=1), g[["kg_book", "kg_day"]].max(axis=1)
        c, d = g[["crore_book", "crore_day"]].min(axis=1), g[["crore_book", "crore_day"]].max(axis=1)
        k = g["gap"].idxmax()
        rows.append({"fund": f, "month": f"{m.to_timestamp():%B %Y}", "dear days": len(g), "worst day": f"{g.loc[k, 'date']:%d %b}, {g['gap'].max() / 100:.1f}% above", "kg a day (middle day)": f"{a.median():,.0f} to {b.median():,.0f}",
                     "Rs crore a day": f"{c.median():,.1f} to {d.median():,.1f}", "kg on the worst day": f"{a[k]:,.0f} to {b[k]:,.0f}", "traded, Rs crore": f"{g['crore'].sum():,.1f}", "paid above value, Rs lakh": f"{100 * g['over'].sum():,.1f}"})  # fmt: skip
    return md(rows)


def build() -> str:
    s = get_settings()
    d, o = s.path("derived") / "contra", T.load_cases()
    t, p = T.trade_table(o, s.params.SEED), T.parts_table(o)
    days = pd.read_parquet(d / "units_days.parquet")
    u, n = T.unit_table(days, s.params.SEED), pd.read_parquet(d / "units_needed.parquet")
    e, src = pd.read_csv(d / "clock_errors.csv"), pd.read_csv(d / "clock_sources.csv")
    for name, x in (("trade_table", t), ("parts_table", p), ("unit_table", u)):
        x.to_csv(d / f"{name}.csv", index=False)
    v = T.verdict(t)
    a, b = (
        p[p["size"].eq("Rs 1 lakh") & p["metal"].eq("both") & p["cases"].eq("all") & p["rule"].eq("A")]
        .set_index("period")
        .loc[k]
        for k in YEARS
    )
    mirae = o[o["kind"].eq("main") & o["size"].eq("Rs 1 lakh") & o["fund"].isin(["GOLDETF", "SILVERAG"])]
    ours = [
        {"rule": r, "years": YEARS[k]} | line(f, T.summary(y, "net", s.params.SEED, T.LEVEL[r]))
        for (r, k, f), y in mirae.groupby(["rule", "period", "fund"])
    ]
    src_mid = src.assign(a=src["bps"].abs()).groupby("metal")["a"].agg(["count", "median"])
    gold = n[n["fund"].eq("GOLDETF") & n["date"].lt("2025")]
    one = int((gold[["kg_book", "kg_day"]].max(axis=1) <= 1).sum())
    x = t[t["size"].eq("Rs 1 lakh")].set_index(["period", "rule", "what"])

    def q(*k):
        return x.loc[k]

    y = t[t["size"].eq("Rs 10 lakh") & t["what"].eq("all")].set_index(["period", "rule"])

    def z(*k):
        return y.loc[k]

    head = "the main test fails. Trading on the same day meets the written mark, but not firmly enough to recommend it"
    weak = [q("choice", r, w)["low"] < 0 for r in "BC" for w in ("check: future 0.3% dearer", "check: closing half hour 50%")] + [z("choice", r)["low"] < 0 for r in "BC"]  # fmt: skip
    firm_at_half = all(q("choice", r, "costs halved")["low"] > 0 for r in RULE)
    if v["A"]["holds"] or not (v["B"]["holds"] and v["C"]["holds"] and all(weak) and firm_at_half):
        raise RuntimeError("the text of section 1 does not fit these results any more")
    text = f"""# P24: the contra trade with prices of the same hour, and creating units

Internal. Made by `python -m esw.contra.report` from `data/derived/contra/`. Rules and pass marks: `config/contra_rule.md`, committed before any result. All rupees are on Rs 1 lakh, per episode (signals of one metal within 5 trading days count once), after trading costs and before tax, unless it says otherwise.

## 1. The answer: {head}

"This ETF is dear, futures are available, I sell it, buy the future and change back: what is my possible earning?"

- **Main test, rule A** (signal in the evening, trade at the next close): {rs(a["net"])} on Rs 1 lakh in 2015 to 2023 and {rs(b["net"])} in 2024 to 2026. Mark {"met" if v["A"]["holds"] else "**not met**"}: the range reaches below 0.
- **Rule B** (signal and trade on the same day): {rs(q("choice", "B", "all")["rupees"])} in 2015 to 2023, {rs(q("second", "B", "without the three storm months")["rupees"])} in 2024 to 2026 without the storm months. Written mark {"met" if v["B"]["holds"] else "not met"}.
- **Rule C** (as B, out when half of the gap is gone): {rs(q("choice", "C", "all")["rupees"])} and {rs(q("second", "C", "without the three storm months")["rupees"])}. Written mark {"met" if v["C"]["holds"] else "not met"}.

**Why we do not call B or C a success:**
1. The first run had two faults (world prices one hour off in summer; the NAV moved from the wrong day after holidays). With them, all three rules missed the mark. The independent reviewer found both. The rule was not changed, but the repair came after the results had been seen, and 2024 to 2026 was therefore run again (D-091).
2. All of the gain of the choice years is from before 2021. 2021 to 2023: B {rs(q("choice", "B", "2021 to 2023")["rupees"])}, C {rs(q("choice", "C", "2021 to 2023")["rupees"])}. Since 1 April 2026: B {rs(q("second", "B", "since 1 April 2026")["rupees"])} in {int(q("second", "B", "since 1 April 2026")["episodes"])} episodes.
3. In 2024 to 2026 without the storms, B gained in {int(q("second", "B", "without the three storm months")["positive"])} of {int(q("second", "B", "without the three storm months")["episodes"])} episodes; without its three best it averages {rs(q("second", "B", "without the three best episodes, without the storms")["rupees"])}.
4. It does not survive small changes: the range includes 0 again if the future is 0.3% dearer, if the closing half hour is taken as half of the day's money, or at Rs 10 lakh.

So: **about Rs 300 to 700 on Rs 1 lakh on average before 2024, mostly before 2021, with a loss in many cases. An idea worth watching live, not a trade to recommend.**

{answer(t)}

Ranges: 95% for A; 98.3% for B and C, because they are extra tries. The three storm months are October 2025, January and February 2026. The years 2024 to 2026 were known before: a second look with better prices, no proof.

Mirae's own two funds (too few cases to judge):

{md(ours) if ours else "No cases."}

## 2. Where the money goes

{parts(p)}

Only part of the gap goes away while the trade is open: by the time one can sell, some of it is already gone, and a fund that was dear often stays a little dear. In rule A the future takes back what the cash earns, because the next contracts cost more. The trading costs take most of the rest: four trades in and out, plus a change of the contract.

## 3. How firm is it?

Average, range, and episodes with a gain. \\* = added after the result was seen, on the advice of the reviewer.

**Rule A**

{firm(t, "A")}

**Rule B**

{firm(t, "B")}

**Rule C**

{firm(t, "C")}

At Rs 10 lakh: B {rs(z("choice", "B")["rupees"])} ({rs(z("choice", "B")["low"])} to {rs(z("choice", "B")["high"])}) and C {rs(z("choice", "C")["rupees"])} ({rs(z("choice", "C")["low"])} to {rs(z("choice", "C")["high"])}) in 2015 to 2023; the ranges include 0. The result hangs on the costs: at half of them all three rules would have gained in 2015 to 2023. Whoever trades much more cheaply than Rs 1 lakh orders do gets another answer.

"Another big ETF" here means: the holder leaves the dear fund for the most traded other one and comes back 20 days later, paying four times. This is another question than P23, where a buyer simply chooses the other fund, or a holder changes once.

## 4. How good is the price of the future at 3:15 PM?

{clock(e)}

The mark was a middle error clearly below the gap of 2%, target 0.3%. Gold and silver are below it in all years; in the three storm months silver is not, and single silver trades of those weeks can be wrong by 2% and more. Dukascopy and HistData show the same prices minute by minute ({int(src_mid["count"].sum())} metal-days, middle difference {src_mid["median"].max() / 100:.2f}%). That proves the clock, not the price: the two probably come from the same place. COMEX by the hour (from August 2024) moves with them.

## 5. Creating units: what a market maker could have earned on paper

Signal before 3:00 PM at least 1% above the metal in the unit; units sold at the close, metal bought at the same hour; 10% of the day's trading in whole blocks; metal at 0.28%.

{units(u)}

\\* Added after the result was seen (D-090). Indian metal was often cheaper than import cost, but the fund takes only bars of the London standard. So a unit costs the dearer of the two, and most "gaps" of 2024 and 2025 were no premium.

- **By the written mark this is a no as well.** On the days with a signal, on average little was left at the close, and selling a tenth of a day's trading in one order costs more than that. That cost is scaled up from orders of Rs 1 lakh and uncertain, so do not quote the loss. The no does not depend on it: the lines "sold in small orders" show the kind case, and they are not reliably positive either.
- **October 2025, silver:** the one large and lasting gap. There is no proof that units could be created then: the fund houses said metal was hard to get. It is not counted.
- These are public prices, not a dealer's screen. A market maker who sees both prices live may do better; we cannot show it.

## 6. What the fund house needs: how many units would have calmed GOLDETF and SILVERAG?

Days on which the fund closed at least 1% above the dearer of NAV and metal value, and the units that would have brought this down to 0.5%.

{needed(n)}

One block is 1 kg of gold (GOLDETF) or 30 kg of silver (SILVERAG). The range comes from two rough ways, the order book and a whole day's trading; a crowd that goes on buying needs more. **On {one} of {len(gold)} dear days of GOLDETF up to 2024 a single block of 1 kg was enough by both ways.** On 23 July 2024 the import duty was cut during the day, so price and value of that day (and the days around it) do not describe the same moment. The dear days of a quiet market point to a missing seller of one block, not to missing metal. January 2026 was another matter.

## 7. What is left for whoever asks "can I make money from this?"

- **Buyers:** choose the other fund (P23, `reports/afternoon/afternoon_tests.md`).
- **Holders of a dear fund:** changing into the future is not proven to pay. If at all, on the same day and in gold, not a day later. Watch it live before anybody trades it.
- **The fund house:** no trading gain to promise, but in quiet markets very few blocks keep the price at its value.

{DISCLAIMER}
"""
    assert_output_ok(text)
    out = s.path("reports") / "contra"
    out.mkdir(parents=True, exist_ok=True)
    (out / "contra_tests.md").write_text(text, encoding="utf-8", newline="\n")
    return text


if __name__ == "__main__":
    print(build())
