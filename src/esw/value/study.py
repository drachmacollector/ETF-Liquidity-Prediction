"""P20: all numbers behind the business-value report, from stored forecasts and the opened Indian store. `esw value build`.

Claims "on years the system had not seen" rest on the frozen forecasts of runs/20261223-092953_lockbox_in_all and on cards
fitted only on earlier years. What was chosen later is listed in D-072 and named in the report."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.value import market_alarm as ma
from esw.value import overpaid as op
from esw.value import premium_call as pc
from esw.value import price_chain as ch
from esw.value.metals import KEY, ahead, event_id, fund_days

STORE, FIRST, LAST = "in_all", "2024-01-01", "2026-11-16"
WORKERS = 3
RIVALS = {
    "gold": ["GOLDBEES", "TATAGOLD", "HDFCGOLD", "GOLDIETF", "SBIGOLD", "LICMFGOLD", "GOLDBETA"],
    "silver": ["SILVERBEES", "TATSILV", "SILVERIETF", "HDFCSILVER", "SBISILVER", "SILVERBETA", "SILVER"],
}
PERIODS = [("2026-01-29", "2026-10-30"), ("2023-12-29", "2024-12-31"), ("2024-12-31", "2025-12-31"), ("2025-12-31", "2026-11-13"),
           ("2025-10-01", "2025-10-15"), ("2025-10-15", "2025-10-27"), ("2026-01-29", "2026-02-02"), ("2026-05-12", "2026-05-15")]  # fmt: skip


def _limit() -> None:
    from threadpoolctl import threadpool_limits

    global _KEEP
    _KEEP = threadpool_limits(2)


def _chances(years: list[int]) -> pd.DataFrame:
    from esw.config import use_settings
    from esw.evaluation import held_out
    from esw.models.inputs import signal_table

    s = held_out.settings_for(STORE, get_settings())
    use_settings(s)
    t, out = signal_table("IN", s), []
    for y in years:
        out.append(ma.fund_chances(s, t[t["date"].dt.year.eq(y)], ma.yearly_card(s, y)))
    return pd.concat(out, ignore_index=True)


def all_chances(years=range(2014, 2027)) -> pd.DataFrame:
    """Chance of a breakdown for every fund and evening, each year with the card fitted on the years before it."""
    parts = [list(years)[i::WORKERS] for i in range(WORKERS)]
    with ProcessPoolExecutor(WORKERS, initializer=_limit) as pool:
        return pd.concat(pool.map(_chances, parts), ignore_index=True)


def same_as_exam(chances: pd.DataFrame, runs: list[Path]) -> float:
    """Largest difference to the forecasts stored by the exam, where both exist."""
    o = pd.concat(
        [pd.read_parquet(r / "oof" / "y_h5_IN_all.parquet", columns=[*KEY, "p_card"]) for r in runs]
    )
    m = chances.merge(o, on=KEY)
    return float((m["chance"] - m["p_card"]).abs().max())


def calls(p: pd.DataFrame, runs: list[Path], days: pd.DatetimeIndex) -> pd.DataFrame:
    """Every unusual premium with its forecast, 1, 3 and 5 days."""
    f = pc.read_forecasts(runs).merge(p.loc[~p["nav_old"], [*KEY, "metal", "fund", "mirae", "dev_bps", "prem_bps"]], on=KEY, validate="m:1")  # fmt: skip
    return pc.forecast(pc.shares(f, f["dev_bps"]), days)


def _call_tables(
    x: pd.DataFrame, p: pd.DataFrame, stage: pd.DataFrame, days: pd.DatetimeIndex, seed: int
) -> dict:
    from esw.evaluation.bootstrap import ci, mean_boot

    x = x.merge(stage[["metal", "date", "stage"]], on=["metal", "date"], how="left")
    dear = x[x["dev_bps"] >= pc.CALL_BPS]
    unseen = dear[dear["date"].ge(FIRST)].copy()
    unseen["event"] = event_id(unseen["date"], unseen["metal"], days)
    five = unseen[unseen["horizon"].eq(5)]
    t: dict = {}

    def many(x, by, **k):
        return pd.DataFrame({n: pc.summary(g, **k) for n, g in x.groupby(by, observed=True, sort=False)}).T

    t["call_days_ahead"] = many(unseen, "horizon")
    size = pd.cut(
        five["size"],
        [100, 200, 300, 500, 1e5],
        right=False,
        labels=["1 to 2%", "2 to 3%", "3 to 5%", "5% or more"],
    )
    t["call_by_size"] = many(five.assign(b=size).sort_values("b"), "b")
    t["call_by_stage"] = many(five.sort_values("stage"), "stage")
    t["call_by_metal"] = many(five, "metal")
    other = five["stage"].eq("PRESSURE") & five["fund"].ne("TATSILV")
    t["call_pressure_without_tatsilv"] = pd.DataFrame(
        {"pressure, without TATSILV": pc.summary(five[other])}
    ).T
    t["call_by_fund"] = many(five, "fund").join(five.groupby("fund")[["metal", "mirae"]].first())
    t["call_by_fund"] = t["call_by_fund"].sort_values(["mirae", "cases"], ascending=False)
    t["call_mirae"] = pd.DataFrame({"Mirae's two funds": pc.summary(five[five["mirae"]])}).T
    t["call_wrong"] = five[five["fell"] <= 0].sort_values("fell")[
        ["fund", "date", "size", "said", "fell", "stage"]
    ]
    m = five["date"].dt.to_period("M").astype(str)
    b = mean_boot(np.column_stack([five["fell"] > 0, five["fell"], five["fell"] >= 0.5 * five["size"]]).astype(float), m, 2000, seed)  # fmt: skip
    t["call_range"] = pd.DataFrame([ci(b[:, j]) for j in range(3)], index=["came down", "fell by", "half gone"], columns=["low", "high"])  # fmt: skip
    # what a plain rule would have said: 1% dear is always a call, and the whole gap always goes
    q = ahead(p)
    q = q[q["date"].ge(FIRST) & q["crore"].gt(0) & q["fell_5"].notna() & q["gap_bps"].notna()]
    rest = q["dev_bps"].ge(pc.CALL_BPS) & ~pd.MultiIndex.from_frame(q[KEY]).isin(
        pd.MultiIndex.from_frame(five[KEY])
    )
    groups = {"called": q["dev_bps"].ge(pc.CALL_BPS) & ~rest, "1% dear, not called": rest, "any day, 0 to 1% dear": q["dev_bps"].between(0, pc.CALL_BPS, inclusive="left"), "every 1% dear day": q["dev_bps"].ge(pc.CALL_BPS)}  # fmt: skip
    t["call_or_not"] = pd.DataFrame({n: {"cases": int(i.sum()), "dearer by": q.loc[i, "dev_bps"].mean(), "fell by": q.loc[i, "fell_5"].mean(), "came down": (q.loc[i, "fell_5"] > 0).mean()} for n, i in groups.items()}).T  # fmt: skip
    rows = []
    for name, lo, hi in (("2014 to 2019", "2014", "2019-12-31"), ("2020 to 2023", "2020", "2023-12-31"), ("2024 to 2026", FIRST, LAST)):  # fmt: skip
        for h, g in dear[dear["date"].between(lo, hi)].groupby("horizon"):
            err = {n: (g[c] - g["fell"]).abs().mean() for n, c in (("now", "said"), ("card as frozen", "card_said"), ("simple method", "simple_said"), ("all of it goes", "size"))}  # fmt: skip
            rows.append({"years": name, "days ahead": h, "cases": len(g), "fell by": g["fell"].mean(), "said now": g["said"].mean(), "said as frozen": g["card_said"].mean(), **{f"error, {k}": v for k, v in err.items()}})  # fmt: skip
    t["call_size_error"] = pd.DataFrame(rows)
    cheap = x[x["dev_bps"].le(-pc.CALL_BPS) & x["date"].ge(FIRST) & x["horizon"].eq(5)]
    t["call_cheap"] = pd.DataFrame({"cheap by 1% or more": pc.summary(cheap.assign(event=event_id(cheap["date"], cheap["metal"], days)))}).T  # fmt: skip
    t["path"] = _path(p, five)
    # the premium can fall because the ETF falls or because NAV rises
    g = p.sort_values(KEY).groupby("instrument_id")
    z = p.assign(
        price=100 * (g["close"].shift(-5) / p["close"] - 1), nav5=100 * (g["nav"].shift(-5) / p["nav"] - 1)
    )
    z = five[KEY].merge(z[[*KEY, "price", "nav5"]], on=KEY)
    t["call_price"] = pd.DataFrame([{"calls": len(z), "ETF price lower after 5 days": (z["price"] < 0).mean(), "ETF price, %": z["price"].mean(), "NAV, %": z["nav5"].mean()}])  # fmt: skip
    share = five.assign(g=np.minimum(five["fell"], five["size"]))
    t["call_spread"] = pd.DataFrame([{"evenings": five["date"].nunique(), "share in the three busiest months": five.groupby(five["date"].dt.to_period("M")).size().nlargest(3).sum() / len(five),
                                      "fell by, at most the whole gap": share["g"].mean(), "within 0.5% of usual after 5 days": ((five["size"] - five["fell"]).abs() <= 50).mean(), "calls since April 2026": int(five["date"].ge("2026-04-01").sum())}])  # fmt: skip
    return t


def _path(p: pd.DataFrame, five: pd.DataFrame, before: int = 5, after: int = 10) -> pd.DataFrame:
    """Average distance from the level that was usual on the call day, 5 days before to 10 days after."""
    q = p.sort_values(KEY, ignore_index=True)
    g, rows = q.groupby("instrument_id")["prem_bps"], {}
    call = pd.MultiIndex.from_frame(q[KEY]).isin(pd.MultiIndex.from_frame(five[KEY]))
    for k in range(-before, after + 1):
        v = (g.shift(-k) - q["b_bps"])[call]
        rows[k] = {"all": v.mean(), "Mirae": v[q.loc[call, "mirae"]].mean(), "cases": int(v.notna().sum())}
    return pd.DataFrame(rows).T


def _alarm_tables(d: pd.DataFrame, p: pd.DataFrame) -> dict:
    d = d.assign(break_soon=ma.break_soon(d))
    both = d["pressure"] | d["alarm"]
    signals = {"pressure or alarm": both, "pressure": d["pressure"], "alarm (frozen card)": d["alarm"], "simple: gap already 1%": d["gap"].ge(100),
               "simple: heavy trading only": d["busy_place"].ge(ma.TOP), "simple: dear in India only": d["india_place"].ge(ma.TOP)}  # fmt: skip
    t: dict = {}
    t["alarm_score"] = pd.DataFrame([{"signal": n, "years": y} | ma.score(d, on, lo, hi) for n, on in signals.items()
                                     for y, lo, hi in (("2014 to 2023", "2014-01-01", "2023-12-31"), ("2024 to 2026", FIRST, LAST))])  # fmt: skip
    t["alarm_spells"] = ma.spells(d, both, FIRST, LAST)
    t["alarm_breaks"] = ma.breaks(d, both, FIRST, LAST)
    rows = []
    for a in (0.8, 0.85, 0.9, 0.95):
        for b in (0.8, 0.85, 0.9, 0.95):
            r = ma.score(d, d["busy_place"].ge(a) & d["india_place"].ge(b), FIRST, LAST)
            rows.append({"heavy trading from": a, "dear in India from": b, **{k: r[k] for k in ("evenings on", "times on", "right", "false", "warned", "days before")}})  # fmt: skip
    t["alarm_limits"] = pd.DataFrame(rows)
    q = p[p["crore"].gt(0) & p["gap_bps"].notna()].sort_values(KEY)
    big = q["gap_bps"].abs().ge(ma.BREAK_BPS).astype(float)
    g = big.groupby(q["instrument_id"])
    q = q.assign(now=big, soon=np.fmax.reduce([g.shift(-k).to_numpy() for k in range(1, ma.AHEAD + 1)]))
    q = q.merge(d[["metal", "date", "pressure", "alarm"]], on=["metal", "date"])
    q = q[q["now"].eq(0) & q["soon"].notna()]
    years = pd.cut(q["date"].dt.year, [2010, 2013, 2019, 2023, 2026], labels=["2011 to 2013", "2014 to 2019", "2020 to 2023", "2024 to 2026"])  # fmt: skip
    f = q.groupby([years, "metal", "pressure"], observed=True).agg(fund_days=("soon", "size"), evenings=("date", "nunique"), two_pct_off_within_10_days=("soon", "mean"))  # fmt: skip
    t["alarm_fund_level"] = f.reset_index()
    return t


def _money_tables(p: pd.DataFrame, d: pd.DataFrame, chain: pd.DataFrame, settings: Settings, days: pd.DatetimeIndex) -> dict:  # fmt: skip
    from esw.evaluation.bootstrap import ci, mean_boot

    q = op.against_other_funds(op.evening_before(p, d))
    q["inside"] = q["date"].between(FIRST, LAST)
    z = q[q["inside"]].assign(
        year=lambda x: x["date"].dt.year, month=lambda x: x["date"].dt.to_period("M").astype(str)
    )
    t = {"money_total": op.sums(z, "inside"), "money_by_metal": op.sums(z, "metal"), "money_by_year": op.sums(z, ["year", "metal"]),
         "money_by_month": op.sums(z, "month").sort_values("overpaid", ascending=False), "money_check": op.behind_metal(q, chain), "money_funds": op.fund_table(z),
         "money_mirae_against": op.mirae_against(z, RIVALS)}  # fmt: skip
    v = op.paid_off_usual(z, z["over_mid"])
    t["money_other_yardstick"] = pd.DataFrame([{"yardstick": "against the middle fund of the metal that day", "overpaid": v[z["over_mid"] >= op.FROM_BPS].sum(), "given away": -v[z["over_mid"] <= -op.FROM_BPS].sum()}])  # fmt: skip
    lost = op.lost_to_metal(q, chain, 20)
    day = z["date"]
    oct25, jan26 = day.between("2025-10-01", "2025-10-31"), day.between("2026-01-01", "2026-02-28")
    parts = {"all": day.notna(), "without 20 and 21 January 2026": ~day.isin(pd.to_datetime(["2026-01-20", "2026-01-21"])), "without October 2025": ~oct25,
             "without January and February 2026": ~jan26, "without both storms": ~(oct25 | jan26), "since the NAV rule of 1 April 2026": day.ge("2026-04-01")}  # fmt: skip
    t["money_without_storms"] = op.concentration(z, lost, parts)
    o = op.other_fund(p, settings, days)
    late = op.other_fund(p, settings, days, delay=2)
    rows = []
    for name, lo, hi in (("2010 to 2023", "2010-01-01", "2023-12-31"), ("2024 to 2026", FIRST, LAST)):
        for m in ("gold", "silver"):
            y, w = (a[a["metal"].eq(m) & a["date"].between(lo, hi) & a["buyer"].notna()] for a in (o, late))
            if y.empty:
                continue
            e = y.groupby("event")[["buyer", "holder"]].mean()
            b = mean_boot(e.to_numpy(), np.arange(len(e)).astype(str), 4000, settings.params.SEED)
            for j, who in enumerate(("buyer", "holder")):
                lo2, hi2 = ci(b[:, j])
                rows.append({"years": name, "metal": m, "who": who, "fund-days": len(y), "events": len(e), "better": int((e[who] > 0).sum()), "rupees on 1 lakh": 10 * e[who].mean(), "low": 10 * lo2, "high": 10 * hi2, "worst event": 10 * e[who].min(),
                             "single purchases better": int((y[who] > 0).sum()), "average per purchase": 10 * y[who].mean(), "bought a day later": 10 * w.groupby("event")[who].mean().mean()})  # fmt: skip
    return t | {"other_fund": pd.DataFrame(rows), "other_fund_rows": o}


def india_call(settings: Settings, least: float = 200.0, quiet: int = 10, h: int = 20) -> pd.DataFrame:
    """Metal itself is dear in India: its price against import cost (5-day middle) is at least 2% above usual and twice its
    usual swing. One row per event, judged from its first evening: is the extra smaller `h` trading days later, and by how much did it rise
    before? Beside it, how often that happens on all other evenings."""
    a = pd.read_parquet(settings.path("derived") / "waterfall" / "layer1_daily.parquet").sort_values("date")
    rows = []
    for m, x in a[a["date"].ge("2010")].groupby("metal"):
        x = x.reset_index(drop=True)
        v = x["lp_bps_med5"]
        dev, fell = v - x["lp_b"], v - v.shift(-h)
        top = v[::-1].rolling(h, min_periods=1).max()[::-1].shift(-1) - v  # highest level of the next h days
        on = dev.ge(least) & x["lp_z"].ge(2) & fell.notna()
        i = np.nonzero(on.to_numpy())[0]
        first = i[np.r_[True, np.diff(i) > quiet]]
        other = (fell[fell.notna() & ~on] > 0).mean()
        for k in first:
            rows.append({"metal": m, "first evening": x["date"][k], "dearer by": dev[k], f"fell by, {h} days": fell[k], "rose first by": max(top[k], 0.0), "smaller on other evenings": other})  # fmt: skip
    return pd.DataFrame(rows)


def run(settings: Settings, runs: list[Path], refit: bool = True) -> dict[str, pd.DataFrame]:
    """`settings`: the normal ones; the study reads the opened Indian store. Tables also go to `data/derived/value/`."""
    from esw.evaluation import held_out
    from esw.evaluation.splits import market_days

    s = held_out.settings_for(STORE, settings)
    out = settings.path("derived") / "value"
    out.mkdir(parents=True, exist_ok=True)
    p, days = fund_days(s), market_days("IN", s)
    if refit or not (out / "chances.parquet").exists():
        all_chances().to_parquet(out / "chances.parquet", index=False)
    chances = pd.read_parquet(out / "chances.parquet")
    f = pd.read_parquet(s.path("derived") / "features" / "features_in.parquet", columns=[*KEY, "f6_lp_z"])
    d = ma.pressure(ma.pressure_inputs(p, f))
    d = ma.stages(d, ma.alarm(chances, p, s.params_v2.THR_HIGH["IN"][5]))
    chain = pd.read_parquet(s.path("derived") / "waterfall" / "waterfall_daily.parquet", columns=[*KEY, "k", "domestic_spot_inr"])  # fmt: skip
    x = calls(p, runs, days)
    t = _call_tables(x, p, d, days, s.params.SEED) | _alarm_tables(d, p) | _money_tables(p, d, chain, s, days)
    for fund in ("GOLDBEES", "SILVERBEES", "GOLDETF", "SILVERAG"):
        t[f"chain_{fund}"] = ch.table(ch.load(s, fund), PERIODS)
    t["india_call"] = india_call(s)
    t["checks"] = pd.DataFrame([{"check": "largest difference of the refitted cards to the exam", "value": same_as_exam(chances, runs)}])  # fmt: skip
    t["stages"] = d
    d.to_parquet(out / "stages.parquet", index=False)
    x.to_parquet(out / "calls.parquet", index=False)
    from esw.monitors.live import live_settings
    from esw.value.live import newest_days

    return t | newest_days(live_settings(settings), settings)
