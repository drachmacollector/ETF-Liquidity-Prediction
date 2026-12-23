"""One evening as a reader sees it: `evening(desk, day)` gives every figure and sentence of the daily brief and of the pages that show
an evening. Only rows up to that evening are read, and records count only outcomes known by then (`esw.brief.records`)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.brief import dates, records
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
CLOSE_TO = 10.0  # bps: "about its usual level"
LINKS = {
    "global_price": "world price", "rupee": "rupee", "duty": "import duty", "domestic_premium": "price in India against import cost",
    "nav_vs_spot": "NAV against metal", "etf_premium": "ETF against NAV",
}  # fmt: skip
STAR = "*"  # rule found after 2024 to 2026 had been looked at


# ---------------------------------------------------------------- numbers to words
def pct(bps: float, digits: int = 1) -> str:
    return f"{abs(bps) / 100:.{digits}f}%"


def rupees(bps: float) -> str:
    """On Rs 1 lakh, to the nearest Rs 10."""
    return f"Rs {round(abs(bps) * 10, -1):,.0f}"


def dearer(bps: float) -> str:
    if not np.isfinite(bps):
        return "no new NAV"
    if abs(bps) < CLOSE_TO:
        return "at its usual level"
    return f"{pct(bps)} {'dearer' if bps > 0 else 'less dear'} than usual"


def date(d) -> str:
    d = pd.Timestamp(d)
    return f"{d.day} {d:%b %Y}"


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


def stage_view(d: dict, day: pd.Timestamp, metal: str) -> dict | None:
    x = d["stages"]
    x = x[x["metal"].eq(metal) & x["date"].eq(day)]
    if x.empty:
        return None
    r, limit = x.iloc[0], round(100 * ma.TOP)

    def busier(v):
        return "not known yet" if not np.isfinite(v) else f"more than on {100 * v:.0f}% of all evenings"

    reasons = [
        f"Trading in {metal} ETFs is {r['busy']:.1f} times normal, {busier(r['busy_place'])} (limit {limit}%).",
        f"Metal in India is dearer against its import cost than on {100 * r['india_place']:.0f}% of all evenings (limit {limit}%)." if np.isfinite(r["india_place"]) else "The price of metal in India is not known for this evening.",
        f"{100 * r['share_high']:.0f}% of the {metal} ETFs are at HIGH (limit {100 * ma.SHARE_HIGH:.0f}%)." if np.isfinite(r["share_high"]) else "The share of funds at HIGH is not known for this evening.",
    ]  # fmt: skip
    say = {
        "calm": "No sign of market-wide stress.",
        "PRESSURE": "Pressure is building: premiums can rise first and break away within days.",
        "ALARM": "Half or more of the funds are at HIGH: the market is breaking away or about to.",
    }[r["stage"]]
    return {"metal": metal, "stage": r["stage"], "say": say, "reasons": reasons, "gap": r["gap"], "busy": r["busy"],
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
    v = {k: round(x, 1) + 0.0 for k, x in c["points"].items()}
    move = "did not move" if abs(c["etf"]) < 0.05 else f"{'rose' if c['etf'] > 0 else 'fell'} {abs(c['etf']):.1f}%"  # fmt: skip
    parts = ", ".join(f"{LINKS[k]} {x:+.1f}" for k, x in v.items() if x)
    big = LINKS[max(c["points"], key=lambda k: abs(c["points"][k]))]
    world = f" {metal.capitalize()} in the world, in dollars: {c['world']:+.1f}%."
    return f"{fund} {move} from {date(c['from'])} to {date(c['to'])}.{world}" + (f" Points: {parts}. Largest part: {big}." if parts else "")  # fmt: skip


def record_calls(r: dict, end: pd.Timestamp, own: bool = False) -> str:
    """The record of the premium call in one sentence. `own`: Mirae's two funds."""
    n, k = ("mirae", "mirae_right") if own else ("calls", "right")
    a, b = r["exam"], r["new"]
    if not a[n] and not b[n]:
        return "No finished call since January 2024."
    out = f"{a[k]} of {a[n]} came down within 5 trading days since January 2024" + (f" ({100 * a[k] / a[n]:.0f}%)" if a[n] >= 20 else "")  # fmt: skip
    return out + (f", {b[k]} of {b[n]} after {date(end)}." if b[n] else ".")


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


def call_card(d: dict, r: pd.Series, stage: str, rec: dict, end: pd.Timestamp) -> dict:
    x = d["closing"]
    x = x[x["instrument_id"].eq(r["instrument_id"]) & x["date"].eq(r["date"])]
    e = x.iloc[0] if len(x) else None
    names = d["funds"].drop_duplicates("instrument_id").set_index("instrument_id")["fund"]
    gone = f"Expected to be gone: {r['said_1'] / 100:.1f} points in 1 day, {r['said_3'] / 100:.1f} in 3, {r['said_5'] / 100:.1f} in 5 trading days."
    card = {
        "kind": "premium_call", "fund": r["fund"], "metal": r["metal"], "mirae": bool(r["mirae"]), "level": "dear", "star": False,
        "title": f"{r['fund']} is {pct(r['dev_bps'])} dearer than usual", "horizon": "1, 3 and 5 trading days",
        "text": f"A buyer pays {rupees(r['dev_bps'])} more than usual on Rs 1 lakh. {gone}",
        "care": "Careful: pressure is building in this market, the premium can rise first." if stage == "PRESSURE" else "",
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


def other_card(r: pd.Series, rec: dict, end: pd.Timestamp, own: str) -> dict:
    gold = r["metal"] == "gold"
    return {
        "kind": "buy_other_fund", "fund": r["fund"], "metal": r["metal"], "mirae": r["fund"] == own, "level": r["other"], "star": True,
        "title": f"{r['fund']} is {pct(r['dear'])} dearer than usual" + (f": buy candidate instead: {r['other']}" if gold else f", {r['other']} costs less tonight"), "horizon": f"{op.SWITCH_HOLD} trading days",
        "text": f"{r['other']} is {pct(r['cheaper by'])} cheaper after trading costs, {rupees(r['cheaper by'])} on Rs 1 lakh." + ("" if gold else " In silver taking the other fund has not paid reliably, so this is information only."),
        "care": "", "value": r["cheaper by"], "said": None, "chance": None, "points": [],
        "reasons": [f"{r['fund']} stands {pct(r['dear'])} above its usual premium.", f"Premium and trading costs of {r['other']} are together {pct(r['cheaper by'])} lower.", "Both hold the same metal, so this is no bet on its price."],
        "record": record_other(rec, end), "case": "",
        "risk": "Holders: a switch candidate only for those who pay little or no tax on the sale. Large orders in small funds cost more.",
    }  # fmt: skip


def gold_card(r: pd.Series) -> dict:
    title = {"futures": "Gold fund: futures candidate", "metal": "Gold fund: hold metal", "no change": "Gold fund: keep what you hold"}[r["signal"]]  # fmt: skip
    return {
        "kind": "metal_or_future", "fund": "Gold fund", "metal": "gold", "mirae": False, "level": r["signal"], "star": False, "title": title,
        "horizon": "until the next contract change", "text": _upper(r["headline"].split(": ", 1)[-1]), "care": "", "value": r["gap_bps"], "said": None, "chance": None,
        "reasons": [r["reason_1"], r["reason_2"], r["reason_3"]], "points": [], "record": r["record"], "case": r["case"], "risk": r["risk"],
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


def headline(e: dict) -> str:
    """The evening in one or two sentences."""
    loud = [s for s in e["stage"].values() if s and s["stage"] != "calm"]
    if len(loud) == 2 and loud[0]["stage"] == loud[1]["stage"]:
        out = f"Gold and silver ETFs: {loud[0]['stage']}. {loud[0]['say']}"
    else:
        out = " ".join(f"{s['metal'].capitalize()} ETFs: {s['stage']}. {s['say']}" for s in loud)
    calls = [c for c in e["signals"] if c["kind"] == "premium_call"]
    if calls:
        first = max(calls, key=lambda c: c["value"])
        own = [c for c in calls if c["mirae"] and c is not first]
        out += f" {_plural(len(calls), 'fund is', 'funds are')} unusually dear, most of all {first['fund']} with {pct(first['value'])}" if len(calls) > 1 else f" One fund is unusually dear: {first['fund']} with {pct(first['value'])}"  # fmt: skip
        out += (
            "; Mirae's " + " and ".join(f"{c['fund']} {pct(c['value'])}" for c in own) if own else ""
        ) + "."
    if not out:
        return "A quiet evening. No gold or silver ETF is unusually dear, and the market alarm is off for both metals."
    return out.strip() if loud else "The market alarm is off for both metals." + out


def todo(e: dict) -> list[tuple[str, str]]:
    """Who does what. Candidates only; every line follows from a signal of the evening."""
    out = []
    best = {m: cheapest(e["funds"], m) for m in METALS}
    dear = [c for c in e["signals"] if c["kind"] == "buy_other_fund" and c["metal"] == "gold"]
    if dear:
        x = dear[0]
        more = f" The same holds for {_plural(len(dear) - 1, 'other gold ETF', 'other gold ETFs')} tonight." if len(dear) > 1 else ""  # fmt: skip
        out.append(("Buyer of gold", f"{x['fund']} is {x['title'].split(' is ')[1].split(':')[0]}. Buy candidate instead: {x['level']}, {rupees(x['value'])} cheaper on Rs 1 lakh after costs{STAR}.{more}"))  # fmt: skip
        out.append(("Holder of gold", f"Switch candidate: {x['fund']} into {x['level']}, only for those who pay little or no tax on the sale{STAR}."))  # fmt: skip
    text = [f"{m} {b['fund']} ({b['prem_bps'] / 100:+.1f}% to NAV)" for m, b in best.items() if b is not None and not (dear and m == "gold")]  # fmt: skip
    if text:
        out.append(("Buyer", "Cheapest to own after trading costs, among funds with Rs 1 crore a day: " + ", ".join(text) + "."))  # fmt: skip
    loud = [s["metal"] for s in e["stage"].values() if s and s["stage"] != "calm"]
    if loud:
        out.append(("Mirae, product", f"{' and '.join(loud).capitalize()}: tell investors today's fair price, ask market makers for more units, show orders above Rs 25 crore the direct route{STAR}."))  # fmt: skip
    own = [c for c in e["signals"] if c["kind"] == "premium_call" and c["mirae"]]
    if own:
        out.append(("Mirae, sales", " ".join(f"{c['fund']} is {pct(c['value'])} dearer than usual: tell buyers." for c in own)))  # fmt: skip
    if (
        not own
        and not loud
        and len(e["mirae"]) == 2
        and all(abs(m["row"]["gap_bps"]) < 50 for m in e["mirae"])
    ):
        out.append(("Mirae", "Nothing to do: both funds trade near their usual level."))
    return out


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
               "stage": {m: stage_view(d, day, m) for m in METALS}, "before_rules": day < RULES_SINCE - pd.offsets.BDay(1), "is_last": day == all_[-1]}  # fmt: skip
    rec = {"calls": records.calls(d, day, days, end), "alarm": records.alarm(d, day, days, end), "other": {m: records.other(d, day, days, end, m) for m in METALS}}  # fmt: skip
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
    o = d["other"][d["other"]["date"].eq(day)].sort_values(["metal", "dear"], ascending=[True, False])
    cards += [other_card(r, rec["other"][r["metal"]], end, OWN[r["metal"]]) for _, r in o.iterrows()]
    g = d["gold"][d["gold"]["date"].eq(day)]
    e["gold"] = gold_card(g.iloc[0]) if len(g) else None
    e["signals"], e["futures"] = cards, futures_rows(d, day)
    e["mirae"], e["chain"] = [], []
    for m in METALS:
        own = metal_funds[metal_funds["fund"].eq(OWN[m])]
        if own.empty:
            continue
        r, rival = own.iloc[0], metal_funds[metal_funds["fund"].eq(RIVAL[m])]
        q = rival.iloc[0]["prem_bps"] - r["prem_bps"] if len(rival) else np.nan
        same = metal_funds[metal_funds["metal"].eq(m) & metal_funds["all_in"].notna()].sort_values("all_in")
        rank = int(np.nonzero(same["fund"].eq(OWN[m]).to_numpy())[0][0]) + 1 if OWN[m] in set(same["fund"]) else None  # fmt: skip
        e["mirae"].append({"row": r, "rival": RIVAL[m], "against": q, "rank": rank, "of": len(same)})
        for name, a in (("day", prev), ("since", since)):
            c = chain_of(d, r["instrument_id"], a, day)
            if c:
                e["chain"].append({"fund": OWN[m], "metal": m, "span": name, **c, "text": chain_sentence(c, OWN[m], m)})  # fmt: skip
    e["overseas"] = f[f["metal"].eq("overseas") & f["mirae"]].sort_values("fund").to_dict("records")
    e["dates"] = dates.coming(day, days, settings)
    e["duty"] = {m: dates.duty_now(day, settings, m) for m in METALS}
    e["headline"], e["todo"] = headline(e), todo(e)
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
