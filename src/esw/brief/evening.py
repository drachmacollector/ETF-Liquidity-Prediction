"""One evening as a reader sees it: `evening(desk, day)` gives every figure and sentence of the daily brief and of the pages that show
an evening. Only rows up to that evening are read, and records count only outcomes known by then (`esw.brief.records`)."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from esw.brief import afternoon_note, dates, records
from esw.brief.desk import FIRST
from esw.config import Settings, get_settings
from esw.explain.reasons import percent
from esw.value import market_alarm as ma
from esw.value import overpaid as op
from esw.value import premium_call as pc
from esw.value import price_chain as ch

METALS = ("gold", "silver")
OWN = {"gold": "GOLDETF", "silver": "SILVERAG"}
RIVAL = {"gold": "GOLDBEES", "silver": "SILVERBEES"}
RULES_SINCE = pd.Timestamp("2026-12-23")  # D-072: alarm and "another fund" were written down that day
FAR = 100.0  # bps: the middle fund, or Mirae's, is far from its usual level
BUDGET_NEAR = 3  # trading days
CLOSE_TO = 10.0  # bps: "about its usual level"
LINKS = {
    "global_price": "world price", "rupee": "rupee", "duty": "import duty", "domestic_premium": "price in India against import cost",
    "nav_vs_spot": "NAV against metal", "etf_premium": "ETF against NAV",
}  # fmt: skip
STAR = "*"  # rule found after 2024 to 2026 had been looked at


# ---------------------------------------------------------------- numbers to words
def pct(bps: float, digits: int = 1) -> str:
    return f"{abs(bps) / 100:.{digits}f}%"


def signed(bps: float, digits: int = 1) -> str:
    """ "+1.3%"; what rounds to zero is "0.0%", never "-0.0%"."""
    r = round(bps / 100, digits)
    return f"{0:.{digits}f}%" if r == 0 else f"{r:+.{digits}f}%"


def clock(t) -> str:
    """ "6:16 PM"."""
    return f"{t:%I:%M %p}".lstrip("0")


def metal_for(prem_bps: float) -> float:
    """Rupees of metal (NAV) that Rs 1 lakh buys at this premium."""
    return 1e5 / (1 + prem_bps / 1e4)


def rupees(bps: float) -> str:
    """On metal worth Rs 1 lakh, to the nearest Rs 10."""
    return f"Rs {round(abs(bps) * 10, -1):,.0f}"


def dearer(bps: float) -> str:
    if not np.isfinite(bps):
        return "no new NAV"
    if abs(bps) < CLOSE_TO:
        return "at its usual level"
    return f"{pct(bps)} dearer than usual" if bps > 0 else f"{pct(bps)} below its usual level"


def date(d) -> str:
    d = pd.Timestamp(d)
    return f"{d.day} {d:%b %Y}"


def month_names(text: str) -> str:
    """ "2027-02" -> "Feb 2027", "Rs -71 lakh" -> "minus Rs 71 lakh": texts of the frozen templates as people write them."""
    text = re.sub(r"\b(20\d\d)-(\d\d)\b(?!-)", lambda m: f"{pd.Timestamp(m[0] + '-01'):%b %Y}", text)
    return re.sub(r"Rs -(\d)", r"minus Rs \1", text)


def rounded(c: dict) -> tuple[dict, float]:
    """The links to one decimal so that they add up to the shown total. The rest goes to the link that was rounded most, never to the
    world price, which is also shown by itself."""
    total = round(c["etf"], 1) + 0.0
    v = {k: round(x, 1) + 0.0 for k, x in c["points"].items()}
    while abs(rest := round(total - sum(v.values()), 1)) >= 0.1:
        step = 0.1 if rest > 0 else -0.1
        k = max((k for k in v if k != "global_price"), key=lambda k: (c["points"][k] - v[k]) * step)
        v[k] = round(v[k] + step, 1) + 0.0
    return v, total


def _upper(s: str) -> str:
    return s[:1].upper() + s[1:]


def _plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n:,} {one if n == 1 else many or one + 's'}"


# ---------------------------------------------------------------- pieces
def fund_rows(d: dict, day: pd.Timestamp) -> pd.DataFrame:
    """All funds of the evening with forecast, chances and level; Mirae first, then the dearest."""
    f = d["funds"][d["funds"]["date"].eq(day) & d["funds"]["close"].notna()]
    c = d["calls"][d["calls"]["date"].eq(day)]
    said = c.pivot(index="instrument_id", columns="horizon", values="said").reindex(columns=[1, 3, 5])
    said.columns = [f"said_{h}" for h in said]
    r = d["risk"].loc[d["risk"]["date"].eq(day), ["instrument_id", "p_1", "p_3", "p_5", "level_1", "level_3", "level_5", "running"]]  # fmt: skip
    f = f.merge(said, left_on="instrument_id", right_index=True, how="left").merge(
        r, on="instrument_id", how="left"
    )
    f["call"] = f["unusual"] & f["dev_bps"].ge(pc.CALL_BPS)
    f["liquid"] = f["usual_crore"] >= op.LIQUID_CRORE
    f["all_in"] = (f["prem_bps"] + f["cost_bps"]).where(
        f["liquid"] & f["valid"]
    )  # price above NAV plus purchase and sale
    return f.sort_values(["mirae", "gap_bps"], ascending=[False, False], ignore_index=True)


def cheapest(funds: pd.DataFrame, metal: str) -> pd.Series | None:
    x = funds[funds["metal"].eq(metal) & funds["all_in"].notna()]
    return x.loc[x["all_in"].idxmin()] if len(x) else None


def level_with(funds: pd.DataFrame, best: pd.Series, within: float = 2.0) -> str:
    """Funds that cost practically the same as the cheapest: within 2 bps, Rs 20 on Rs 1 lakh."""
    x = funds[funds["metal"].eq(best["metal"]) & funds["fund"].ne(best["fund"]) & (funds["all_in"] <= best["all_in"] + within)]  # fmt: skip
    names = x.sort_values("all_in")["fund"].tolist()
    return "" if not names else f", level with {names[0]}" + (f" and {len(names) - 1} more" if len(names) > 1 else "")  # fmt: skip


def stage_view(d: dict, day: pd.Timestamp, metal: str) -> dict | None:
    x = d["stages"]
    x = x[x["metal"].eq(metal) & x["date"].eq(day)]
    if x.empty:
        return None
    r, limit = x.iloc[0], round(100 * ma.TOP)

    def busier(v, say="more than on"):
        if not np.isfinite(v):
            return "not known yet"
        return (
            f"{say} any evening since 2010" if v >= 1 else f"{say} {min(round(100 * v), 99)}% of all evenings"
        )

    reasons = [
        f"Trading in {metal} ETFs is {r['busy']:.1f} times normal, {busier(r['busy_place'])} (limit {limit}%).",
        f"Metal in India is dearer against its import cost {busier(r['india_place'], 'than on')} (limit {limit}%)." if np.isfinite(r["india_place"]) else "The price of metal in India is not known for this evening.",
        f"{100 * r['share_high']:.0f}% of the {metal} ETFs are at HIGH (limit {100 * ma.SHARE_HIGH:.0f}%)." if np.isfinite(r["share_high"]) else "The share of funds at HIGH is not known for this evening.",
    ]  # fmt: skip
    say = {
        "calm": "No sign of market-wide stress.",
        "PRESSURE": "Pressure is building: premiums can rise first and break away within days.",
        "ALARM": "Half or more of the funds are at HIGH: the market is breaking away or about to.",
    }[r["stage"]]
    return {"metal": metal, "stage": r["stage"], "say": say, "reasons": reasons, "gap": r["gap"], "side": r["side"], "busy": r["busy"],
            "busy_place": r["busy_place"], "india_place": r["india_place"], "share_high": r["share_high"], "funds": int(r["funds"])}  # fmt: skip


def chain_of(d: dict, fund_id: str, start, end) -> dict | None:
    x = d["chain"]
    x = x[x["instrument_id"].eq(fund_id) & x["date"].le(pd.Timestamp(end))]
    if x.empty or pd.Timestamp(start) < x["date"].min():
        return None
    c = ch.between(x, start, end)
    return c if c["from"] < c["to"] else None


def chain_sentence(c: dict, fund: str, metal: str) -> str:
    """ "GOLDETF rose 1.2%. World price +0.9, rupee +0.1, ... The largest part: world price." """
    v, _ = rounded(c)
    move = "did not move" if abs(c["etf"]) < 0.05 else f"{'rose' if c['etf'] > 0 else 'fell'} {abs(c['etf']):.1f}%"  # fmt: skip
    parts = ", ".join(f"{LINKS[k]} {x:+.1f}" for k, x in v.items() if x)
    big = LINKS[max(c["points"], key=lambda k: abs(c["points"][k]))]
    world = f" {metal.capitalize()} in the world, in dollars: {signed(100 * c['world'])}."
    return f"{fund} {move} from {date(c['from'])} to {date(c['to'])}.{world}" + (f" Points: {parts}. Largest part: {big}." if parts else "")  # fmt: skip


def record_calls(r: dict, end: pd.Timestamp, own: bool = False) -> str:
    """The record of the premium call in one sentence. `own`: Mirae's two funds."""
    n, k = ("mirae", "mirae_right") if own else ("calls", "right")
    a, b = r["exam"], r["new"]
    if not a[n] and not b[n]:
        return "No finished call since January 2024."
    share = lambda x: f"{100 * x['right'] / x['calls']:.0f}%"  # noqa: E731
    more = ""
    if not own and a[n] >= 20:
        more = f" ({share(a)}, {_plural(a['events'], 'event')}; after 1 day {share(r['day1'])}, after 3 days {share(r['day3'])})"
    out = f"{a[k]} of {a[n]} less dear 5 trading days later, since January 2024{more}"
    late = "" if own or not b[n] else f", all on {_plural(b['evenings'], 'evening')}" if b["evenings"] < 10 else f" on {b['evenings']} evenings"  # fmt: skip
    return out + (f", {b[k]} of {b[n]} after {date(end)}{late}." if b[n] else ".")


def record_alarm(r: dict, end: pd.Timestamp) -> str:
    def one(x):
        parts = [
            (x["right"], "right"),
            (x["false"], "false"),
            (x["with"], "with or after a break"),
            (x["open"], "still open"),
        ]
        return f"on {_plural(x['times'], 'time')}: " + ", ".join(f"{n} {w}" for n, w in parts if n)

    if not r["exam"]["times"] and not r["new"]["times"]:
        return "Not on since January 2024."
    out = f"Since January 2024 {one(r['exam'])}." if r["exam"]["times"] else ""
    return (out + (f" After {date(end)} {one(r['new'])}." if r["new"]["times"] else "")).strip()


def record_other(r: dict, end: pd.Timestamp) -> str:
    a, b = r["exam"], r["new"]
    if not a["episodes"]:
        return "No finished case since January 2024."
    out = f"Better in {a['better']} of {a['episodes']} episodes since January 2024, on average Rs {round(a['rupees'], -1):,.0f} on Rs 1 lakh after costs ({a['purchases_better']} of {a['purchases']} single purchases)."  # fmt: skip
    return out + (f" After {date(end)}: {b['better']} of {b['episodes']}." if b["episodes"] else "")


# ---------------------------------------------------------------- the signals with their reasons (G6)
def points_table(row: pd.Series, config: dict) -> list[dict]:
    """The whole card of one fund and evening: every signal in words with its points, most points first."""
    from esw.explain.reasons import fill

    side = 1.0 if row["gap_bps"] >= 0 else -1.0
    out = []
    for s, up in config["card"]["signals"].items():
        if f"pts_{s}" not in row or not np.isfinite(row[f"pts_{s}"]):
            continue
        p = float(row[f"pts_{s}"])
        text = fill(s, row[f"v_{s}"], side, "IN", up * int(np.sign(p)))
        out.append({"signal": s, "text": text, "points": p})
    return sorted(out, key=lambda x: -abs(x["points"]))


CARE = {
    "PRESSURE": "Careful: pressure is building in this market, the premium can rise first.",
    "ALARM": "Careful: this market is breaking away, the premium can rise further before it falls.",
}


def call_card(d: dict, r: pd.Series, stage: str, rec: dict, end: pd.Timestamp) -> dict:
    x = d["closing"]
    x = x[x["instrument_id"].eq(r["instrument_id"]) & x["date"].eq(r["date"])]
    e = x.iloc[0] if len(x) else None
    names = d["funds"].drop_duplicates("instrument_id").set_index("instrument_id")["fund"]
    gone = f"Expected to go: {r['said_1'] / 100:.1f} points in 1 day, {r['said_3'] / 100:.1f} in 3, {r['said_5'] / 100:.1f} in 5 trading days."
    card = {
        "kind": "premium_call", "fund": r["fund"], "metal": r["metal"], "mirae": bool(r["mirae"]), "level": "dear", "star": False,
        "title": f"{r['fund']} is {pct(r['dev_bps'])} dearer than usual", "horizon": "1, 3 and 5 trading days",
        "text": f"For metal worth Rs 1 lakh a buyer pays {rupees(r['dev_bps'])} more than usual. {gone}",
        "care": CARE.get(stage, ""),
        "thin": not bool(r["liquid"]), "value": r["dev_bps"], "said": [r["said_1"], r["said_3"], r["said_5"]], "chance": None, "reasons": [], "points": [], "case": "No comparable case before this day.",
        "record": record_calls(rec, end) + (" Mirae's two funds: " + record_calls(rec, end, True) if r["mirae"] else ""),
        "risk": "The premium can go while the ETF price rises: the ETF then only falls behind its metal. Waiting to buy is a bet on the metal price.",
    }  # fmt: skip
    if e is not None:
        card["chance"] = [e["p_1"], e["p_3"], e["p_5"]]
        card["reasons"] = [e[f"reason_{j}"] for j in (1, 2, 3) if isinstance(e[f"reason_{j}"], str) and e[f"reason_{j}"]]  # fmt: skip
        card["row"] = e
        if isinstance(e["case_fund"], str):
            closed = "was closed by half" if e["case_closed"] else "was not closed by half"
            who = names.get(e["case_fund"], e["case_fund"])
            card["case"] = f"Most similar past day: {who}, {date(e['case_date'])}, {pct(e['case_gap_bps'])} {'dearer' if e['case_gap_bps'] > 0 else 'less dear'} than usual. The gap {closed} within 5 days. Of the 20 most similar days {int(e['similar_closed'])} were closed by half."  # fmt: skip
    return card


def alarm_card(s: dict, rec: dict, end: pd.Timestamp, day: pd.Timestamp, days: pd.DatetimeIndex) -> dict:
    past = rec["spells"]
    case, now = "No earlier case since January 2024.", ""
    if len(past):
        own = past[past["metal"].eq(s["metal"]) & past["last evening"].eq(day)]
        if len(own) and own.iloc[-1]["first evening"] < day:
            now = f"On since {date(own.iloc[-1]['first evening'])}, {_plural(int(own.iloc[-1]['evenings on']), 'evening')} so far. "
        q = past[records.known(past["last evening"], day, days, ma.AHEAD)]
        if len(q):
            q = q.iloc[-1]
            what = {"right": f"a break followed after {q['days to the break']:.0f} trading days", "false": "no break followed", "same day": "the break came the same day", "after a break": "it only followed an earlier break"}[q["outcome"]]  # fmt: skip
            span = date(q["first evening"]) + ("" if q["first evening"] == q["last evening"] else f" to {date(q['last evening'])}")  # fmt: skip
            case = f"{now}Last finished case: {q['metal']}, {span}: {what}."
        else:
            case = now + case
    a, b = rec["exam"], rec["new"]
    wrong = a["false"] + b["false"] > a["right"] + b["right"]
    return {
        "kind": "market_alarm", "fund": f"Indian {s['metal']} ETFs", "metal": s["metal"], "mirae": False, "level": s["stage"], "star": True,
        "title": f"{s['metal'].capitalize()} ETFs: {s['stage']}", "horizon": f"{ma.AHEAD} trading days", "text": s["say"], "care": "",
        "value": 100 * s["share_high"], "said": None, "chance": None, "reasons": s["reasons"], "points": [], "case": case, "record": record_alarm(rec, end),
        "risk": "The alarm is young" + (", and it was wrong more often than right" if len(past) and wrong else "") + ". Breaks of a single day come without it.",
    }  # fmt: skip


SMALL = 10.0  # Rs crore a day


def other_card(r: pd.Series, rec: dict, end: pd.Timestamp, own: str, crore: float, also_dear: float) -> dict:
    gold = r["metal"] == "gold"
    size = f"; it trades about Rs {crore:,.0f} crore a day" + (", so for small orders only" if crore < SMALL else "") if np.isfinite(crore) else ""  # fmt: skip
    also = f" {r['other']} is itself {dearer(also_dear)}, but less dear." if also_dear >= FAR else ""
    return {
        "kind": "buy_other_fund", "fund": r["fund"], "metal": r["metal"], "mirae": r["fund"] == own, "level": r["other"], "star": True,
        "title": f"{r['fund']} is {pct(r['dear'])} dearer than usual" + (f": buy candidate instead: {r['other']}" if gold else f", {r['other']} costs less tonight"), "horizon": f"{op.SWITCH_HOLD} trading days",
        "dear": r["dear"], "size": size, "text": f"{r['other']} costs {pct(r['cheaper by'])} less against NAV after trading costs, {rupees(r['cheaper by'])} on metal worth Rs 1 lakh{size}.{also}" + ("" if gold else " In silver taking the other fund has not paid reliably, so this is information only."),
        "care": "", "value": r["cheaper by"], "said": None, "chance": None, "points": [],
        "reasons": [f"{r['fund']} stands {pct(r['dear'])} above its usual premium.", f"Premium and trading costs of {r['other']} are together {pct(r['cheaper by'])} lower.", "Both hold the same metal, so this is no bet on its price."],
        "record": record_other(rec, end), "case": "",
        "risk": "Holders: a switch candidate only for those who pay little or no tax on the sale. Large orders in small funds cost more.",
    }  # fmt: skip


def gold_card(r: pd.Series) -> dict:
    title = {"futures": "Gold fund: futures candidate", "metal": "Gold fund: hold metal", "no change": "Gold fund: keep what you hold"}[r["signal"]]  # fmt: skip
    return {
        "kind": "metal_or_future", "fund": "Gold fund", "metal": "gold", "mirae": False, "level": r["signal"], "star": False, "title": title,
        "horizon": "until the next contract change", "text": month_names(r["headline"].split(". ", 1)[-1]), "care": "", "value": r["gap_bps"], "said": None, "chance": None,
        "reasons": [r["reason_1"], r["reason_2"], r["reason_3"]], "points": [], "record": month_names(r["record"]), "case": month_names(r["case"]), "risk": r["risk"],
    }  # fmt: skip


def futures_rows(d: dict, day: pd.Timestamp) -> list[dict]:
    """The nearest future against its fair value (metal plus T-bill interest), MCX and COMEX."""
    b = d["basis"]
    b = b[b["date"].le(day) & b["mispr_bps"].notna()].sort_values("date").groupby("underlying").tail(1)
    out = []
    for u, name in (("mcx_gold", "MCX gold"), ("mcx_silver", "MCX silver"), ("comex_gold", "COMEX gold"), ("comex_silver", "COMEX silver")):  # fmt: skip
        x = b[b["underlying"].eq(u)]
        if x.empty or (day - x["date"].iloc[0]).days > 7:
            continue
        r = x.iloc[0]
        interest = 100 * (r["fair"] / r["S"] - 1)
        state = "normal" if not abs(r["mispr_z"]) > 3 else "unusually dear" if r["mispr_z"] > 0 else "unusually cheap"  # fmt: skip
        out.append({"key": u, "name": name, "date": r["date"], "ends": r["T1"], "over_metal": r["basis_pct"], "interest": interest, "off_fair": r["mispr_bps"], "usual": r["mispr_b"], "state": state, "old": r["date"] < day})  # fmt: skip
    return out


# ---------------------------------------------------------------- the whole evening
def last_evening(d: dict) -> pd.Timestamp:
    return pd.Timestamp(d["meta"]["last_evening"])


def evenings(d: dict) -> pd.DatetimeIndex:
    """All evenings that can be shown: since 2024, with gold and silver figures."""
    s = d["stages"]
    return pd.DatetimeIndex(sorted(s.loc[s["date"].ge(FIRST), "date"].unique()))


def far_off(s: dict | None) -> bool:
    return s is not None and np.isfinite(s["side"]) and abs(s["side"]) >= FAR


def headline(e: dict) -> str:
    """The evening in a few sentences: alarm, which way the whole market is off, the dearest funds, a Budget that is near."""
    loud, out = [s for s in e["stage"].values() if s and s["stage"] != "calm"], []
    if len(loud) == 2 and loud[0]["stage"] == loud[1]["stage"]:
        out.append(f"Gold and silver ETFs: {loud[0]['stage']}{STAR}. {loud[0]['say']}")
    else:
        out += [f"{s['metal'].capitalize()} ETFs: {s['stage']}{STAR}. {s['say']}" for s in loud]
    for s in e["stage"].values():
        if far_off(s):
            own = [
                m["row"]
                for m in e["mirae"]
                if m["row"]["metal"] == s["metal"] and np.isfinite(m["row"]["gap_bps"])
            ]
            out.append(f"The middle {s['metal']} ETF is {dearer(s['side'])}" + (f", {own[0]['fund']} {pct(own[0]['gap_bps']) if own[0]['gap_bps'] * s['side'] > 0 else dearer(own[0]['gap_bps'])}." if own else "."))  # fmt: skip
    calls = [c for c in e["signals"] if c["kind"] == "premium_call"]
    if calls:
        top = max([c for c in calls if c["mirae"] or not c["thin"]] or calls, key=lambda c: c["value"])
        own = [c for c in calls if c["mirae"] and c is not top]
        dearest = (
            max(c["value"] for c in calls) <= top["value"]
        )  # a fund that hardly trades can stand further out
        most = "most of all" if dearest else "of the busier ones most of all"
        text = f"{_plural(len(calls), 'fund is', 'funds are')} unusually dear, {most} {top['fund']} with {pct(top['value'])}" if len(calls) > 1 else f"One fund is unusually dear: {top['fund']} with {pct(top['value'])}"  # fmt: skip
        out.append(text + ("; Mirae's " + " and ".join(f"{c['fund']} {pct(c['value'])}" for c in own) if own else "") + ".")  # fmt: skip
    gap = len(e["no_nav"])
    if not out:
        out.append("No gold or silver ETF with a NAV is unusually dear, and the market alarm is off for both metals." if gap else "A quiet evening. No gold or silver ETF is unusually dear, and the market alarm is off for both metals.")  # fmt: skip
    elif not loud:
        out.insert(0, "The market alarm is off for both metals.")
    if gap:
        out.append(f"{gap} of {len(e['funds'])} funds have no NAV for this evening.")
    b = e["dates"][e["dates"]["event"].eq("union_budget") & e["dates"]["trading_days"].le(BUDGET_NEAR)]
    if len(b):
        n = int(b.iloc[0]["trading_days"])
        out.append(f"Union Budget {'on the next trading day' if n == 1 else f'in {n} trading days'}: import duty can change overnight, and no price shows that in advance.")  # fmt: skip
    return " ".join(out)


def todo(e: dict) -> list[tuple[str, str]]:
    """Who does what. Candidates only; every line follows from a signal of the evening."""
    out = []
    best = {m: cheapest(e["funds"], m) for m in METALS}
    dear = [c for c in e["signals"] if c["kind"] == "buy_other_fund" and c["metal"] == "gold"]
    if dear:
        x = dear[0]  # Mirae's own fund first, then the dearest
        more = f" The same holds for {_plural(len(dear) - 1, 'other gold ETF', 'other gold ETFs')} tonight." if len(dear) > 1 else ""  # fmt: skip
        out.append(("Buyer of gold", f"{x['fund']} is {pct(x['dear'])} dearer than usual. Buy candidate instead: {x['level']}, {rupees(x['value'])} less for metal worth Rs 1 lakh, after costs{STAR}{x['size']}.{more}"))  # fmt: skip
        out.append(("Holder of gold", f"Switch candidate: {x['fund']} into {x['level']}, only for those who pay little or no tax on the sale{STAR}."))  # fmt: skip
    text = [f"{m} {b['fund']} ({signed(b['prem_bps'])} to NAV{level_with(e['funds'], b)})" for m, b in best.items() if b is not None and not (dear and m == "gold")]  # fmt: skip
    if text:
        out.append(("Buyer", "Lowest price tonight, trading costs included, among funds with Rs 1 crore a day: " + ", ".join(text) + "."))  # fmt: skip
    rows = [m["row"] for m in e["mirae"]]
    low = [r for r in rows if np.isfinite(r["gap_bps"]) and r["gap_bps"] <= -FAR]
    if low:
        out.append(("Seller", " ".join(f"{r['fund']} is {dearer(r['gap_bps'])}: a sale tonight gives away about {rupees(r['gap_bps'])} on metal worth Rs 1 lakh." for r in low)))  # fmt: skip
    loud = {m: s for m, s in e["stage"].items() if s and s["stage"] != "calm"}
    under = [m for m, s in loud.items() if far_off(s) and s["side"] < 0]
    over = [m for m in loud if m not in under]
    if over:
        out.append(("Mirae, product", f"{' and '.join(over).capitalize()}: tell investors today's fair price, ask market makers for more units, show orders above Rs 25 crore the direct route{STAR}."))  # fmt: skip
    if under:
        out.append(("Mirae, product", f"{' and '.join(under).capitalize()}: tell holders today's fair price, ask market makers to buy units and redeem them{STAR}."))  # fmt: skip
    own = [c for c in e["signals"] if c["kind"] == "premium_call" and c["mirae"]]
    if own:
        out.append(("Mirae, sales", "Tell buyers: " + " ".join(f"{c['fund']} costs {pct(c['value'])} more than usual tonight, about {c['said'][2] / 100:.1f} points are expected to go within 5 trading days." for c in own) + " Orders above Rs 25 crore: the direct route."))  # fmt: skip
    if not own and not low and not loud and len(rows) == 2 and all(abs(r["gap_bps"]) < 50 for r in rows):
        out.append(("Mirae", "Nothing to do: both funds trade near their usual level."))
    return out


def last_call(d: dict, day: pd.Timestamp, days: pd.DatetimeIndex) -> str:
    """Mirae's last finished premium call before this evening: what was said, what came."""
    x = records.dear_calls(d["calls"])
    x = x[x["mirae"] & x["fell"].notna() & records.known(x["date"], day, days, 5)].sort_values("date")
    if x.empty:
        return ""
    r = x.iloc[-1]
    went = f"{r['fell'] / 100:.1f} went" if r["fell"] > 0 else f"it became {-r['fell'] / 100:.1f} dearer"
    return f"Mirae's last finished call: {date(r['date'])}, {r['fund']} {pct(r['dev_bps'])} dearer than usual. Said: {r['said'] / 100:.1f} points would go in 5 trading days; {went}."  # fmt: skip


def evening(d: dict, day=None, since=None, settings: Settings | None = None) -> dict:
    """Everything about one evening. `since`: start of the second price chain (default: the last trading day of the year before)."""
    settings = settings or get_settings()
    day = last_evening(d) if day is None else pd.Timestamp(day)
    all_, days, end = evenings(d), pd.DatetimeIndex(d["days"]["date"]), pd.Timestamp(d["meta"]["research_end"])  # fmt: skip
    if day not in all_:
        raise ValueError(f"no figures for {day:%Y-%m-%d}; the last evening is {all_[-1]:%Y-%m-%d}")
    prev = all_[all_ < day][-1] if day > all_[0] else day
    since = pd.Timestamp(since) if since is not None else days[days < f"{day.year}-01-01"][-1]
    if since >= day:
        since = days[days < f"{day.year - 1}-01-01"][-1]
    f = fund_rows(d, day)
    metal_funds = f[f["metal"].isin(METALS)].reset_index(drop=True)
    e: dict = {"day": day, "prev": prev, "next": days[days > day][0], "since": since, "end": end, "funds": metal_funds,
               "no_nav": metal_funds.loc[metal_funds["nav"].isna(), "fund"].tolist(), "stage": {m: stage_view(d, day, m) for m in METALS}, "before_rules": day < RULES_SINCE - pd.offsets.BDay(1), "is_last": day == all_[-1]}  # fmt: skip
    calls = records.calls(d, day, days, end)
    calls |= {f"day{h}": records.calls(d, day, days, end, h)["exam"] for h in (1, 3)}
    rec = {"calls": calls, "alarm": records.alarm(d, day, days, end), "other": {m: records.other(d, day, days, end, m) for m in METALS}}  # fmt: skip
    e["records"] = rec
    e["record_text"] = {
        "calls": record_calls(rec["calls"], end), "mirae": record_calls(rec["calls"], end, True), "alarm": record_alarm(rec["alarm"], end),
        "other": record_other(rec["other"]["gold"], end),
    }  # fmt: skip
    stage = {m: (s or {}).get("stage", "calm") for m, s in e["stage"].items()}
    cards = [
        alarm_card(s, rec["alarm"], end, day, days) for s in e["stage"].values() if s and s["stage"] != "calm"
    ]
    dear = metal_funds[metal_funds["call"]].sort_values(["mirae", "dev_bps"], ascending=False)
    cards += [call_card(d, r, stage[r["metal"]], rec["calls"], end) for _, r in dear.iterrows()]
    o = d["other"][d["other"]["date"].eq(day)]
    o = o.assign(own=o["fund"].isin(OWN.values())).sort_values(
        ["metal", "own", "dear"], ascending=[True, False, False]
    )
    by = metal_funds.set_index("fund")
    cards += [
        other_card(
            r,
            rec["other"][r["metal"]],
            end,
            OWN[r["metal"]],
            by["usual_crore"].get(r["other"], np.nan),
            by["gap_bps"].get(r["other"], np.nan),
        )
        for _, r in o.iterrows()
    ]
    g = d["gold"][d["gold"]["date"].eq(day)]
    e["gold"] = gold_card(g.iloc[0]) if len(g) else None
    e["signals"], e["futures"] = cards, futures_rows(d, day)
    e["mirae"], e["chain"] = [], []
    for m in METALS:
        own = metal_funds[metal_funds["fund"].eq(OWN[m])]
        if own.empty:
            continue
        r, rival = own.iloc[0], metal_funds[metal_funds["fund"].eq(RIVAL[m])]
        q = (
            metal_for(r["prem_bps"]) - metal_for(rival.iloc[0]["prem_bps"]) if len(rival) else np.nan
        )  # Rs of metal
        both = d["funds"][d["funds"]["fund"].isin([OWN[m], RIVAL[m]]) & d["funds"]["date"].le(day)]
        both = both.pivot(index="date", columns="fund", values="prem_bps").tail(250).dropna()
        usual = (metal_for(both[OWN[m]]) - metal_for(both[RIVAL[m]])).median() if len(both.columns) == 2 and len(both) >= 60 else np.nan  # fmt: skip
        past = None
        if isinstance(r["level_5"], str) and r["level_5"] != "NORMAL":
            v2 = settings.params_v2
            past = records.breakdown(
                d, day, days, r["level_5"], (v2.THR_WATCH["IN"][5], v2.THR_HIGH["IN"][5]), m
            )
        e["mirae"].append({"row": r, "rival": RIVAL[m], "against": q, "past": past, "usual_against": usual})
        for name, a in (("day", prev), ("since", since)):
            c = chain_of(d, r["instrument_id"], a, day)
            if c:
                e["chain"].append({"fund": OWN[m], "metal": m, "span": name, **c, "text": chain_sentence(c, OWN[m], m)})  # fmt: skip
    e["overseas"] = f[f["metal"].eq("overseas") & f["mirae"]].sort_values("fund").to_dict("records")
    e["dates"] = dates.coming(day, days, settings)
    e["duty"] = {m: dates.duty_now(day, settings, m) for m in METALS}
    e["headline"], e["todo"], e["last_call"] = headline(e), todo(e), last_call(d, day, days)
    e["afternoon"] = afternoon_note.note(day, metal_funds, settings)  # empty before 24 December 2026
    return e


def aftermath(d: dict, e: dict) -> dict:
    """What happened after an evening of the past. Shown apart from the evening itself, never inside it."""
    days, last = pd.DatetimeIndex(d["days"]["date"]), last_evening(d)
    x = records.dear_calls(d["calls"], 5)
    x = x[x["date"].eq(e["day"])]
    rows = []
    for _, r in d["calls"][d["calls"]["date"].eq(e["day"]) & d["calls"]["instrument_id"].isin(x["instrument_id"])].groupby("fund"):  # fmt: skip
        r = r.set_index("horizon")
        rows.append({"fund": r["fund"].iloc[0], "dearer": r["dev_bps"].iloc[0], **{f"said_{h}": r["said"].get(h, np.nan) for h in pc.HORIZONS}, **{f"fell_{h}": r["fell"].get(h, np.nan) for h in pc.HORIZONS}})  # fmt: skip
    out = {"calls": pd.DataFrame(rows)}
    i = days.searchsorted(e["day"])
    s = d["stages"]
    for m in METALS:
        z = s[
            s["metal"].eq(m) & s["date"].gt(e["day"]) & s["date"].le(days[min(i + ma.AHEAD, len(days) - 1)])
        ]
        b = z[z["break_"]]
        out[m] = {"over": days[min(i + ma.AHEAD, len(days) - 1)] <= last, "break": b["date"].min() if len(b) else None, "largest": z["gap"].max()}  # fmt: skip
    return out


__all__ = ["aftermath", "chain_of", "chain_sentence", "evening", "evenings", "fund_rows", "last_evening", "percent", "points_table"]  # fmt: skip
