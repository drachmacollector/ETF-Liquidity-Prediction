"""P18: the two money rules explain themselves: signal, reasons, record, risk, closest past case. The rules are frozen (Part
B, `esw.trading.gold_switch`, `esw.trading.dear_etf`); this module only reads them.

Every record and past case of a day uses contracts and trades that had ended before that day.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.explain.reasons import money, templates
from esw.monitors.switch import metal_or_future
from esw.trading.dear_etf import MARGIN, DearRule, trades
from esw.trading.gold_switch import Costs, Market, cost_rule
from esw.trading.gold_switch_study import per_contract

MIN_RECORD = 5
CALENDAR_DAYS = 28  # 20 trading days
SETTLE_DAYS = 2
METAL = {"IN_GOLD": "gold", "IN_SILVER": "silver"}


def _date(d) -> str:
    return f"{pd.Timestamp(d):%d %b %Y}"


# ---------------------------------------------------------------- metal or futures
def contract_book(m: Market, costs: Costs | None = None) -> pd.DataFrame:
    """One row per past contract change: gap and T-bill yield that day, what followed, and when it ended."""
    costs = costs or Costs()
    c = per_contract(m, cost_rule(m, costs), costs)
    start = pd.to_datetime(c["contract change"])
    bill = pd.Series(m.interest, index=m.dates)
    out = pd.DataFrame(
        {"start": start, "end": start.shift(-1), "gap": c["future cheaper by (bps)"], "signal": c["signal"],
         "rule": c["rule: Rs lakh per 100 crore"], "future": c["always futures: Rs lakh"],
         "bill": bill.reindex(start).to_numpy()}
    )  # fmt: skip
    out = out.dropna(subset=["end", "gap"])
    # the result is measured on the week around the contract change, so it is known two trading days after it
    at = m.dates.get_indexer(out["end"]) + SETTLE_DAYS
    out = out[at < len(m.dates)]
    return out.assign(known=m.dates[at[at < len(m.dates)]])


def gold_days(m: Market, costs: Costs | None = None, start: str = "2015-01-01") -> pd.DataFrame:
    """One row per day with every part of the explanation."""
    costs = costs or Costs()
    book, t = contract_book(m, costs), templates()
    rule = cost_rule(m, costs)
    d = metal_or_future(m, costs)
    d = d[d["asof_date"].ge(start)]
    pos = m.dates.get_indexer(d["asof_date"])
    prem = (
        pd.DataFrame(1e4 * (m.log_mid - m.log_metal[:, None]))
        .rolling(rule.n_days, min_periods=5)
        .mean()
        .to_numpy()
    )
    ids = [c.split(":")[-1][:7] for c in m.contracts]
    rows = []
    for r, i in zip(d.itertuples(index=False), pos, strict=True):
        name = r.text.split("(")[1].split(")")[0]
        over, gap, bill = prem[i, ids.index(name)], r.value, m.interest[i]
        past = book[book["known"].le(r.asof_date)]
        went = past[past["signal"].eq("futures")]
        rec = metal_record(past) if r.direction == "metal" else gold_record(went, r.asof_date)
        case = t["case"]["none"]
        if len(past):
            k = ((past["gap"] - gap).abs() / 40 + (past["bill"] - bill).abs() * 100).idxmin()
            q = past.loc[k]
            res = f"Holding the future instead of metal {'gained' if q.future > 0 else 'lost'} Rs {abs(q.future):.0f} lakh per Rs 100 crore."
            case = t["case"]["gold"].format(
                date=_date(q.start), gap=money(q.gap), side="cheaper" if q.gap > 0 else "dearer", result=res
            )
        rows.append(
            {
                "date": r.asof_date, "signal": r.direction, "gap_bps": gap,
                "headline": t["headline"]["gold"][r.direction].format(contract=name, gap=money(gap)),
                "reason_1": f"T-bills pay {bill:.1%} a year, which is {(gap + over) / 100:.1f}% until this contract ends (average of the last 10 days).",
                "reason_2": f"The future costs {abs(over) / 100:.1f}% {'more' if over > 0 else 'less'} than metal.",
                "reason_3": f"One change in and one change out cost about {rule.enter / 100:.2f}% (our assumption).",
                "record": rec, "case": case,
                "risk": t["risk"]["gold_metal" if r.direction == "metal" else "gold"],
            }
        )  # fmt: skip
    return pd.DataFrame(rows)


def metal_record(past: pd.DataFrame) -> str:
    t, x = templates()["record"], past[past["signal"].eq("metal")]["future"]
    if len(x) < MIN_RECORD:
        return t["few"].format(n=len(x))
    return t["gold_metal"].format(won=int((x < 0).sum()), n=len(x), avg=x.mean())


def gold_record(went: pd.DataFrame, day) -> str:
    t = templates()["record"]
    if len(went) < MIN_RECORD:
        return t["few"].format(n=len(went))
    x = went[went["start"].ge(pd.Timestamp(day) - pd.DateOffset(years=3))]["rule"]
    late = t["gold_late"].format(won=int((x > 0).sum()), n=len(x), avg=x.mean()) if len(x) else t["gold_none"]
    return t["gold"].format(
        won=int((went["rule"] > 0).sum()), n=len(went), avg=went["rule"].mean(), late=late
    )


# ---------------------------------------------------------------- the ETF you hold is dear
def dear_days(funds: dict[str, list[dict]], rule: DearRule | None = None) -> pd.DataFrame:
    """`funds`: order size -> `esw.trading.dear_etf.fund_days`. One row per fund, day and order size on which the rule
    says sell candidate. The record is that of gold and silver together, the closest case of the same metal."""
    rule, t, rows = rule or DearRule(), templates(), []
    for size, fs in funds.items():
        book, wide = trades(fs, rule), {g: _dear_funds(fs, g) for g in METAL}
        for f in fs:
            on = (
                f["liquid"]
                & (f["gap"] >= rule.gap_bps)
                & (f["one_way"] <= rule.max_cost_bps)
                & np.isfinite(f["etf"])
            )
            for i in np.nonzero(on)[0]:
                day, gap = f["date"][i], f["gap"][i]
                past = book[book["exit"].lt(day)]
                same = past[past["group"].eq(f["group"])]
                case = t["case"]["none"]
                if len(same):
                    q = same.loc[(same["gap"] - gap).abs().idxmin()]
                    case = t["case"]["dear"].format(
                        fund=q.fund, date=_date(q.date), gap=money(q.gap), net=signed_money(q.net)
                    )
                cost = f["etf_fee"][i] + 2 * f["one_way"][i] + _changes(f, i, rule.hold) * f["future_turn"][i]
                cash = 1e4 * f["bill"][i] * CALENDAR_DAYS / 365 * (1 - MARGIN)
                dear, known = wide[f["group"]].get(day, (0, 1))
                metal = METAL[f["group"]]
                risk = t["risk"]["dear"].format(
                    worst=money(past["net"].min()) if len(past) else "", metal=metal
                )
                if len(past) < MIN_RECORD or past["net"].min() >= 0:
                    risk = risk.replace(risk[risk.index(" The worst") : risk.index(" If ")], "")
                rows.append(
                    {
                        "date": day, "fund": f["fund"], "group": f["group"], "order": size, "gap_bps": gap,
                        "headline": t["headline"]["dear"].format(fund=f["fund"], gap=money(gap), metal=metal),
                        "reason_1": f"The gap is above the rule's limit of 2% and {gap / cost:.1f} times what the whole trade costs, "
                        f"about {money(cost)}.",
                        "reason_2": f"The sale money earns about {money(cash)} in T-bills meanwhile.",
                        "reason_3": _others(dear - 1, known - 1, metal),
                        "record": dear_record(past, day, size), "case": case, "risk": risk,
                    }
                )  # fmt: skip
    return pd.DataFrame(rows).sort_values(["date", "fund", "order"], ignore_index=True)


def _others(dear: int, known: int, metal: str) -> str:
    if known < 1:
        return f"No other {metal} fund to compare with that day."
    if dear == 0:
        return f"None of the {known} other {metal} funds is also at least 1% dearer than usual."
    return f"{dear} of {known} other {metal} funds {'is' if dear == 1 else 'are'} also at least 1% dearer than usual."


def _changes(f: dict, i: int, hold: int, look: int = 250) -> float:
    """Usual number of round trips in the future: one, plus the contract changes of `hold` days at last year's pace."""
    n = min(i, look)
    return 1 + ((f["rolls"][i] - f["rolls"][i - n]) / n * (hold - 1) if n >= 60 else (hold - 1) / 42)


def _dear_funds(fs: list[dict], group: str) -> dict:
    """day -> (funds at least 1% dearer than usual, funds with a price that day)."""
    x = pd.concat(
        [pd.DataFrame({"date": f["date"], "dear": f["gap"] >= 100, "known": np.isfinite(f["etf"])}) for f in fs if f["group"] == group]
        or [pd.DataFrame({"date": [], "dear": [], "known": []})]
    )  # fmt: skip
    x = x[x["known"].astype(bool)].groupby("date").sum()
    return {np.datetime64(k): (int(a), int(b)) for k, a, b in x[["dear", "known"]].itertuples()}


def dear_record(past: pd.DataFrame, day, size: str) -> str:
    t = templates()["record"]
    if len(past) < MIN_RECORD:
        return t["few"].format(n=len(past))
    late = past[past["date"].ge(pd.Timestamp(day) - pd.DateOffset(years=3))]["net"]
    recent = (
        t["dear_late"].format(won=int((late > 0).sum()), n=len(late), avg=signed_money(late.mean()))
        if len(late)
        else t["dear_none"]
    )
    won, avg = int((past["net"] > 0).sum()), signed_money(past["net"].mean())
    return t["dear"].format(won=won, n=len(past), avg=avg, size=size, late=recent)


def signed_money(bps: float) -> str:
    return ("+" if bps >= 0 else "-") + money(bps).replace("(Rs ", f"({'+' if bps >= 0 else '-'}Rs ")
