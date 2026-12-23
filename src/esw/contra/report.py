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
             "costs doubled": "costs doubled", "check: future 0.3% dearer": "future 0.3% dearer in and 0.3% lower out", "check: opening ratio": "price of the future from the morning only",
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
                else f"{rs(v['rupees'])} ({rs(v['low'])} to {rs(v['high'])}), {int(v['positive'])} of {int(v['episodes'])}"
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
    names = {"morning": "last night's price moved to 9:00 AM, against the true opening", "both sides": "ratio of the nights before and after, against the true opening",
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
    passed = [k for k in v if v[k]["holds"]]
    text = f"""# P24: the contra trade with prices of the same hour, and creating units

Internal. Made by `python -m esw.contra.report` from `data/derived/contra/`. Rules and pass marks: `config/contra_rule.md`, committed before any result. All rupees are on Rs 1 lakh, per episode (signals of one metal within 5 trading days count once), after trading costs and before tax, unless it says otherwise.

## 1. The answer: {"rules " + ", ".join(passed) + " hold" if passed else "no rule holds. The contra trade with futures does not pay reliably"}

"This ETF is dear, futures are available, I sell it, buy the future and change back: what is my possible earning?" On average {rs(a["net"])} rupees on Rs 1 lakh in 2015 to 2023 and {rs(b["net"])} in 2024 to 2026 (rule A). Both ranges reach from a loss to a gain. By the rule written before, that is a no: {"; ".join(f"rule {k} {'passed' if v[k]['choice'] else 'missed'} the mark on 2015 to 2023" for k in v)}.

{answer(t)}

Ranges: 95% for A; 98.3% for B and C, because they are extra tries. The three storm months are October 2025, January and February 2026. The years 2024 to 2026 were known before: a second look with better prices, no proof. A positive figure for B or C there does not rescue them, because they missed the mark on the years on which the choice is made.

Mirae's own two funds (too few cases to judge):

{md(ours) if ours else "No cases."}

## 2. Where the money goes

{parts(p)}

Only part of the gap goes away while the trade is open: by the time one can sell, some of it is already gone, and a fund that was dear often stays a little dear. The interest is earned mostly to pay for the future, because the next contracts cost more. The trading costs take most of the rest: four trades in and out, plus a change of the contract.

## 3. How firm is the no?

Average, range, and episodes with a gain.

**Rule A**

{firm(t, "A")}

**Rule B**

{firm(t, "B")}

At Rs 10 lakh the picture is the same (`trade_table.csv`). The same hour did not turn the trade into a gain: in 2024 to 2026 the good average of the old night prices came from the clock itself.

"Another big ETF" here means: the holder leaves the dear fund for the most traded other one and comes back 20 days later, paying four times. This is another question than P23, where a buyer simply chooses the other fund, or a holder changes once.

## 4. How good is the price of the future at 3:15 PM?

{clock(e)}

The mark was a middle error clearly below the gap of 2%, target 0.3%. Gold is below it in all years, silver until 2023; silver from 2024 on is at the mark and in the storms far above it. World prices from two sources differ by {src_mid.loc["gold", "median"] / 100:.2f}% (gold, {int(src_mid.loc["gold", "count"])} days) and {src_mid.loc["silver", "median"] / 100:.2f}% (silver, {int(src_mid.loc["silver", "count"])} days) in the middle.

## 5. Creating units: what a market maker could have earned on paper

Signal before 3:00 PM at least 1% above the metal in the unit; units sold at the close, metal bought at the same hour; 10% of the day's trading in whole blocks; metal at 0.28%.

{units(u)}

\\* Added after the result was seen (D-090). Indian metal was often cheaper than import cost, but the fund takes only bars of the London standard. So a unit costs the dearer of the two, and most "gaps" of 2024 and 2025 were no premium.

- **By the written mark this is a no as well.** On the days with a signal, on average little was left at the close, and selling a tenth of a day's trading in one order costs more than that. That cost is scaled up from orders of Rs 1 lakh and uncertain; the lines "sold in small orders" show the kind case, and they are not positive either.
- **October 2025, silver:** the one large and lasting gap. There is no proof that units could be created then: the fund houses said metal was hard to get. It is not counted.
- These are public prices, not a dealer's screen. A market maker who sees both prices live may do better; we cannot show it.

## 6. What the fund house needs: how many units would have calmed GOLDETF and SILVERAG?

Days on which the fund closed at least 1% above the dearer of NAV and metal value, and the units that would have brought this down to 0.5%.

{needed(n)}

One block is 1 kg of gold (GOLDETF) or 30 kg of silver (SILVERAG). The range comes from two rough ways, the order book and a whole day's trading; a crowd that goes on buying needs more. **On {one} of {len(gold)} dear days of GOLDETF up to 2024 a single block of 1 kg was enough by both ways.** On 23 July 2024 the import duty was cut during the day, so price and value of that day (and the days around it) do not describe the same moment. So the dear days of a quiet market were not a shortage of metal but of somebody who sold one block. January 2026 was another matter.

## 7. What is left for whoever asks "can I make money from this?"

- **Buyers:** choose the other fund (P23, `reports/afternoon/afternoon_tests.md`).
- **Holders of a dear fund:** the future does not pay reliably. Changing the fund once does better than going there and back.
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
