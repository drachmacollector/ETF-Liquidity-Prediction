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
CHECKS = {"main": "main result", "costs halved": "spreads halved", "costs doubled": "spreads doubled", "borrowing halved": "borrowing fee halved", "borrowing doubled": "borrowing fee doubled", "at NAV": "as if traded at the value"}  # fmt: skip


def md(rows) -> str:
    return pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True)


def n(v, d: int = 2, sign: bool = False) -> str:
    return "" if pd.isna(v) else f"{v + 0.0:{'+' if sign else ''},.{d}f}".replace("-0.00", "0.00") if d == 2 else f"{v:{'+' if sign else ''},.{d}f}"  # fmt: skip


def usable(d: pd.DataFrame, x: str) -> pd.Timestamp:
    """The last day with prices on or before `x`."""
    return d.index[d.index <= pd.Timestamp(x)][-1]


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
            "said 1% or more, came true": f"{r['came true']} of {r['said 1 or more']}", "largest miss": n(r["worst"], 1), "mark a / b": f"{'met' if r['mark a'] else 'not met'} / {'met' if r['mark b'] else 'not met'}" if ok else "not judged"}  # fmt: skip


def forecasts(f: pd.DataFrame) -> str:
    rows = []
    for k in ("USO", "UNG"):
        x = f[f["fund"].eq(k)]
        e1 = x[x["source"].eq("E1")]
        rows += [forecast_row(f"{k}, learning years to 2019", x[x["source"].eq("learn")], False), forecast_row(f"**{k}, E1: January 2020 to March 2024**", e1), forecast_row(f"{k}, E1 without March to June 2020", T.without_spring(e1), False)]  # fmt: skip
        if k == "USO":
            rows.append(forecast_row("USO, only while it held several months", e1[e1["until"].gt(C.MIXED[0])], False))  # fmt: skip
        rows.append(forecast_row(f"**{k}, E2: from April 2024**", x[x["source"].eq("E2")]))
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
                r[f"{w}, {yn}"] = f"{n(v['net'], 2, True)} ({n(v['low'], 2, True)} to {n(v['high'], 2, True)})" if v["months"] else ""  # fmt: skip
        rows.append(r)
    return md(rows)


def load(s: Settings) -> dict:
    d = s.path("derived") / "oilgas"
    t = pd.read_parquet(d / "split_daily.parquet")
    return {"split": {f: g.drop(columns="fund").set_index("date") for f, g in t.groupby("fund")}, "f": pd.read_parquet(d / "forecasts.parquet"),
            "e": pd.read_parquet(d / "forecasts_every_day.parquet"), "p": T.pair_table(pd.read_parquet(d / "pairs_all.parquet"))}  # fmt: skip


def page(s: Settings) -> str:
    raise NotImplementedError


if __name__ == "__main__":
    st = get_settings()
    text = page(st)
    assert_output_ok(text)
    p = st.root / OUT
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    print(p, RULE_HASH[:12], DISCLAIMER, np.nan)
