"""Results of P23 as one internal page: `reports/afternoon/afternoon_tests.md`. Every figure comes from the tables."""

from __future__ import annotations

import pandas as pd

from esw.afternoon import tables as T
from esw.config import get_settings
from esw.ingest.yf_hours import compare_with_nse, store_dir
from esw.monitors.live import live_settings
from esw.reporting.wording import DISCLAIMER, assert_output_ok

RESULT = {
    "now_20": "bought the same afternoon, all purchases",
    "now_same_20": "the same, only purchases that also have a next close",
    "next_20": "bought at the next close",
    "faster_20": "gain from being a day earlier",
    "open_20": "bought at the next day's opening price (shares no price with the signal)",
    "avg_20": "bought at the next day's average price (shares no price with the signal)",
    "holder_20": "holder who switches the same afternoon (before tax)",
    "holder_double_20": "the same holder, trading costs twice as high",
    "now_1": "same afternoon, sold after 1 day",
    "now_5": "same afternoon, sold after 5 days",
    "big_20": "simple alternative: always the most traded other fund",
}


def rows(t: pd.DataFrame, test: str, metal: str, cases: str = "all", results=tuple(RESULT)) -> str:
    x = t[t["test"].eq(test) & t["metal"].eq(metal) & t["cases"].eq(cases)].set_index("result")
    out = [
        {
            "": RESULT[k],
            "purchases": int(r["purchases"]),
            "episodes": int(r["episodes"]),
            "better": int(r["better"]),
            "Rs on Rs 1 lakh": f"{r['rupees']:+,.0f}",
            "range": f"{r['low']:+,.0f} to {r['high']:+,.0f}",
            "worst episode": f"{r['worst episode']:+,.0f}",
        }
        for k in results
        if k in x.index
        for r in [x.loc[k]]
    ]
    return pd.DataFrame(out).to_markdown(index=False, disable_numparse=True) if out else "No cases."


def side(t: pd.DataFrame, items: list[tuple[str, str, str, str]]) -> str:
    out = []
    for name, test, metal, cases in items:
        x = t[t["test"].eq(test) & t["metal"].eq(metal) & t["cases"].eq(cases)].set_index("result")
        if "now_20" not in x.index:
            out.append({"check": name, "episodes": 0, "better": "", "same afternoon": "", "range": "", "next close": "", "a day earlier": ""})  # fmt: skip
            continue
        n, z, f = x.loc["now_same_20"], x.loc["next_20"], x.loc["faster_20"]
        out.append({"check": name, "episodes": int(n["episodes"]), "better": int(n["better"]), "same afternoon": f"{n['rupees']:+,.0f}", "range": f"{n['low']:+,.0f} to {n['high']:+,.0f}",
                    "next close": f"{z['rupees']:+,.0f}", "a day earlier": f"{f['rupees']:+,.0f} ({f['low']:+,.0f} to {f['high']:+,.0f})"})  # fmt: skip
    return pd.DataFrame(out).to_markdown(index=False, disable_numparse=True)


EXAM_DATA_TO = pd.Timestamp("2026-12-23")  # the page tells the exam as run; the price store grows daily


def _until_exam(x: pd.DataFrame) -> pd.DataFrame:
    return x[pd.to_datetime(x["date"]) <= EXAM_DATA_TO]


def source_check() -> dict:
    s = get_settings()
    px = pd.read_parquet(live_settings(s).path("curated") / "px_daily.parquet", columns=["instrument_id", "date", "high", "low", "close", "volume"])  # fmt: skip
    m = compare_with_nse(_until_exam(pd.read_parquet(store_dir(s) / "in_hours.parquet")), px)
    b = m[m["where"].eq("both")]
    q = b["d_close"].abs()
    return {"days": len(b), "missing": int(m["where"].eq("left_only").sum()), "missing_dates": m.loc[m["where"].eq("left_only"), "date"].nunique(), "over": (q > 20).mean(), "far": (q > 100).mean(), "middle": q.median(), "funds": b["instrument_id"].nunique()}  # fmt: skip


def closing_share() -> tuple[float, float]:
    """Share of the day's money traded from 3:00 PM on, middle and average fund-day, 5-minute bars since September 2026."""
    m = _until_exam(pd.read_parquet(store_dir(get_settings()) / "in_minutes.parquet"))
    v = m["volume"] * (m["high"] + m["low"] + m["close"]) / 3
    k = [m["fund"], m["date"]]
    x = v.where(m["hm"].ge("15:00"), 0).groupby(k).sum() / v.groupby(k).sum().where(lambda z: z > 0)
    return float(x.median()), float(x.mean())


def build() -> str:
    s = get_settings()
    t = T.table(T.load(), s.params.SEED)
    t.to_csv(s.path("derived") / "afternoon" / "table.csv", index=False)
    v, c, (mid, avg) = T.verdict(t), source_check(), closing_share()
    e = pd.read_csv(s.path("derived") / "afternoon" / "value_now.csv").set_index(["metal", "period"])
    yes = lambda b: "MET" if b else "NOT MET"  # noqa: E731
    err = [{"metal": m, "years": p, "days": int(r["days"]), "middle error": f"{r['err_nav middle'] / 100:.2f}%", "9 of 10 days below": f"{r['err_nav 9 of 10 below'] / 100:.2f}%", "without the estimate (yesterday's NAV)": f"{r['plain middle'] / 100:.2f}%"} for (m, p), r in e.iterrows()]  # fmt: skip
    o = T.load()
    o1 = o[o["test"].eq("E1")]
    split = o1[o1["now_20"].notna() & o1["next_20"].isna()]
    lost = o1[o1["now_20"].isna()]
    named = "; ".join(f"{r.fund} on {r.date:%d %B %Y}, Rs {10 * r.now_20:+,.0f}" for r in split.itertuples())
    lost_named = ", ".join(f"{r.fund} on {r.date:%d %b %Y}" for r in lost.itertuples())
    h = o[o["test"].eq("hours")]
    few = f"The last signal of this rule in the used years is of {h['date'].max():%d %B %Y}. {h['event'].nunique()} episodes prove nothing: one more or one less purchase can halve the figure for the next close."

    def both(test: str, k: str) -> str:
        x = t[t["test"].eq(test) & t["metal"].eq("both") & t["cases"].eq("all") & t["result"].eq(k)]
        return f"{x['rupees'].iloc[0]:+,.0f}"

    text = f"""# P23: tests of the afternoon signal

Internal. Made by `python -m esw.afternoon.report` from `data/derived/afternoon/`. Rule and pass marks: `config/afternoon_rule.md`, committed before the tests. All rupees are on Rs 1 lakh, after trading costs, per episode (signals of one metal within 5 trading days count once), sold 20 trading days later unless it says otherwise. "Better" = episodes in which the other fund did better than the dear one. It is a smaller loss or a larger gain than with the dear fund, not a profit in itself.

## 1. Main test on 2010 to 2023: E1 {yes(v["E1"])}, E2 {yes(v["E2"])}

{rows(t, "E1", "both")}

One purchase has no next close ({named}): the first trading days after a unit split, at the price limit, and no trade on the day after. **Compare the second line with the third, not the first.** {len(lost)} signals have no result after 20 days because the fund stopped trading ({lost_named}); they were positive after 5 days.

**The morning after is nearly as good** (looked at after the result, so an idea): at the next day's opening price {both("E1", "open_20")} here and {both("hours", "open_20")} in the hourly years, against {both("E1", "next_20")} and {both("hours", "next_20")} at the next close. What costs money is waiting until the next close. Openings of thin funds are noisy, and nobody is sure to get that price.

Gold alone:

{rows(t, "E1", "gold", results=("now_20", "now_same_20", "next_20", "faster_20"))}

Silver alone (too few cases to prove anything):

{rows(t, "E1", "silver", results=("now_20", "now_same_20", "next_20", "faster_20"))}

## 2. How firm is it?

Only purchases that have both results.

{side(t, [("main test", "E1", "both", "all"), ("without evening sessions and weeks of a unit split *", "E1", "both", "clean"), ("without days on which a fund touched its price limit *", "E1", "both", "without price limits"), ("without March to May 2020 *", "E1", "both", "without March to May 2020"), ("without the closing half hour, if it was 20% of the money *", "E1 less 20% at the close", "both", "all"), ("the same, if it was 35% *", "E1 less 35% at the close", "both", "all"), ("signal from the opening price", "E1 opening price", "both", "all"), ("only funds with Rs 1 crore a day", "E1 Rs 1 crore", "both", "all"), ("only days with 50 trades in both funds", "E1", "both", "at least 50 trades"), ("2010 to 2016", "E1", "both", "2010 to 2016"), ("2017 to 2023", "E1", "both", "2017 to 2023"), ("rule of the first look", "E1 first look", "both", "all")])}

\\* Added after the result was seen (D-087). The day's average price contains the closing half hour, which is also the purchase. Since September 2026 that half hour held {100 * mid:.0f}% of the money on the middle fund-day and {100 * avg:.0f}% on average; for the test years it is not known. The rule text says that a fund at its price limit is left out; the code did not do it, because the data hold no confirmed case. The line without such days shows the effect.

## 3. Real hourly prices, 2024 to 2026 (used years: an idea, no proof)

{side(t, [("this rule, both metals", "hours", "both", "all"), ("gold", "hours", "gold", "all"), ("silver", "hours", "silver", "all"), ("without October 2025, January and February 2026", "hours", "both", "without the three storm months"), ("since 1 April 2026", "hours", "both", "since April 2026"), ("rule of the first look (F88)", "hours first look", "both", "all"), ("the same, no case left out by later NAVs *", "hours first look, nothing left out", "both", "all"), ("first look without the three storm months", "hours first look", "both", "without the three storm months"), ("first look since 1 April 2026", "hours first look", "both", "since April 2026")])}

{few}

## 4. Value of a fund at 2:15 PM (T23.5)

{pd.DataFrame(err).to_markdown(index=False, disable_numparse=True)}

Shown in the message with its error. The signal does not use it.

## 5. The price source

Yahoo's hourly prices against NSE's day file: {c["funds"]} funds, {c["days"]:,} fund-days. The last price is within 0.2% of NSE's close on {100 * (1 - c["over"]):.0f}% of them and more than 1% off on {100 * c["far"]:.1f}%, mostly on stormy days, because NSE's close is an average of the last half hour. {c["missing"]} fund-days are missing on {c["missing_dates"]} dates, nearly all special sessions.

{DISCLAIMER}
"""
    assert_output_ok(text)
    return text


def main() -> None:
    p = get_settings().path("reports") / "afternoon" / "afternoon_tests.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(build(), encoding="utf-8", newline="\n")
    print(p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
