"""The desk tables: everything the daily brief and the dashboard show, in one small folder (`data/desk/`).

| file | rows | content |
|---|---|---|
| `funds` | fund and day since 2024 | price, NAV, premium, usual level, distance from usual, trading, cost of a purchase and sale |
| `calls` | unusual gap and horizon | said and real change of the premium (G1) |
| `stages` | metal and day since 2010 | calm, PRESSURE, ALARM and the figures behind it (G2) |
| `other` | dear fund with a cheaper one beside it | which fund to take instead, and how that went (G3) |
| `chain` | fund and day since 2010 | every link of the price chain (G4) |
| `gold`, `gold_book`, `basis` | day, contract | metal or future, what followed, mispricing of the futures (G5) |
| `risk`, `closing` | fund and day since 2024 | points, chances, reasons, past case (G6) |
| `exam_risk` | fund and day since 2014 | forecast and outcome, for the records |
| `breakdowns` | lasting breakdown since 2024, exam years | first and last day, largest distance |
| `us`, `us_exam` | US commodity fund and day since 2024; unusual gaps of 2020 to 2026 | background |

Two parts: the research store up to 16 November 2026 (`base_*.parquet`, built once) and the live store after it (built
every day). Every row holds only what was known that evening. The brief and the dashboard read these tables and compute no signal of their own."""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from esw.brief import cards
from esw.config import Settings, get_settings
from esw.value import premium_call as pc
from esw.value import price_chain as ch
from esw.value.metals import CRORE, KEY, event_id, fund_days
from esw.value.study import STORE

FOLDER = "data/desk"
EXAM_RUN, US_RUN = "20261223-092953_lockbox_in_all", "20261223-084731_lockbox_us"
FIRST = pd.Timestamp("2024-01-01")
GROUPS = ("IN_GOLD", "IN_SILVER", "IN_INTL")
WORKERS = 3
TABLES = (
    "funds",
    "calls",
    "stages",
    "other",
    "chain",
    "gold",
    "basis",
    "risk",
    "closing",
    "exam_risk",
    "us",
    "us_exam",
    "breakdowns",
)
ORDER_INR = 1e5  # the order size behind `cost_bps`
FUND_COLUMNS = [
    *KEY, "metal", "fund", "mirae", "close", "avg", "nav", "prem_bps", "b_bps", "dev_bps", "gap_bps", "dev_avg", "z",
    "band_lo_bps", "band_hi_bps", "unusual", "nav_old", "valid", "lock_class", "crore", "usual_crore", "cost_bps",
]  # fmt: skip


def folder(settings: Settings | None = None) -> Path:
    return (settings or get_settings()).root / FOLDER


# ---------------------------------------------------------------- one store -> tables
def overseas_days(settings: Settings, start: pd.Timestamp) -> pd.DataFrame:
    """The overseas ETFs in the same form as `fund_days`. Their premium stays for years because new units are stopped, so
    nothing is forecast for them."""
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=[*KEY, "low", "high", "close", "volume", "traded_value", "nav", "valid", "lock_class", "prem_bps", "b_bps", "dev_bps", "z", "band_lo_bps", "band_hi_bps"],
        filters=[("group", "==", "IN_INTL"), ("date", ">=", start)],
    )  # fmt: skip
    inst = pd.read_parquet(settings.path("curated") / "instrument.parquet").set_index("instrument_id")
    avg = p["traded_value"] / p["volume"].where(p["volume"] > 0)
    avg = avg.where(avg.between(0.995 * p["low"], 1.005 * p["high"]))
    return p.assign(
        metal="overseas", fund=p["instrument_id"].map(inst["ticker"]), mirae=p["instrument_id"].map(inst["is_mirae"]).eq(True),
        avg=avg, crore=p["traded_value"].fillna(0) / CRORE, unusual=False, nav_old=False, gap_bps=p["dev_bps"], dev_avg=np.nan,
    )  # fmt: skip


def funds_table(p: pd.DataFrame, settings: Settings, model) -> pd.DataFrame:
    """`p`: `metals.fund_days`. Adds the overseas funds, usual trading (middle of 20 days) and the measured cost of one
    purchase and one sale of Rs 1 lakh."""
    x = pd.concat([p, overseas_days(settings, p["date"].min())], ignore_index=True).sort_values(KEY, ignore_index=True)  # fmt: skip
    x["usual_crore"] = x.groupby("instrument_id")["crore"].transform(lambda s: s.rolling(20, min_periods=20).median())  # fmt: skip
    x["cost_bps"] = 2 * model.estimate(x["instrument_id"], x["date"], ORDER_INR)["central"].to_numpy()
    return x.reindex(columns=FUND_COLUMNS)


def chain_table(settings: Settings, start: str) -> pd.DataFrame:
    d = pd.read_parquet(
        settings.path("derived") / "waterfall" / "waterfall_daily.parquet",
        columns=[*KEY, *ch.NEED, "spot_source", "wf_parity_to_spot", "wf_spot_to_nav", "wf_nav_to_price", "wf_total"],
        filters=[("group", "in", ["IN_GOLD", "IN_SILVER"]), ("date", ">=", pd.Timestamp(start))],
    )  # fmt: skip
    return true_duty(d.dropna(subset=ch.NEED).sort_values(KEY, ignore_index=True))


# The research store knows no T-bill auction after this day (I-028). The live store has them all and gives the same gold signal, so the
# metal-or-future rows of the evenings after it come from there, with the right interest.
LAST_BILL = pd.Timestamp("2026-09-23")
# From 2 Feb 2018 to 1 Feb 2021 a surcharge of 3% of the duty was due on gold and silver (notification 12/2018-Customs); the frozen
# duty table leaves it out (I-029). The cards were fitted with that table, so it stays; only the price chain shown to people is put right.
SURCHARGE = (("2018-02-02", "2019-07-05", 10.0, 10.3), ("2019-07-06", "2021-02-01", 12.5, 12.875))


def true_duty(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    for a, b, old, new in SURCHARGE:
        on = d["date"].between(a, b) & np.isclose(d["duty_total_pct"], old)
        d.loc[on, "parity_inr"] *= (1 + new / 100) / (1 + old / 100)
        d.loc[on, "duty_total_pct"] = new
    return d


def missing_calls(p: pd.DataFrame, table: pd.DataFrame, history: pd.DataFrame, change_cards: dict, days) -> pd.DataFrame:  # fmt: skip
    """The exam holds only evenings whose outcome is known. A few unusual gaps of the exam years are therefore missing there;
    that evening nobody knew, so they get their forecast here. Their outcome stays empty: it is in no record and does not enter the
    repair, so every forecast of the exam stays as it was."""
    new = p.loc[p["unusual"] & p["date"].ge(FIRST), [*KEY, "metal", "fund", "mirae", "dev_bps", "prem_bps"]]
    x = new.merge(table.drop(columns=["dev_bps", "prem_bps"], errors="ignore"), on=KEY)
    have = pd.MultiIndex.from_frame(history[[*KEY, "horizon"]])
    parts = []
    for h in pc.HORIZONS:
        y = x[~pd.MultiIndex.from_frame(x[KEY].assign(horizon=h)).isin(have)].assign(horizon=h, d=np.nan)
        for year, i in y.groupby(y["date"].dt.year).groups.items():
            y.loc[i, "card"] = change_cards[year][h].predict(y.loc[i])[:, 1]
        parts.append(y)
    keep = ["horizon", "metal", "fund", "mirae", "dev_bps", "prem_bps", "d", "card", *KEY]
    y = pd.concat(parts, ignore_index=True).reindex(columns=keep)
    y = pc.shares(y, y["dev_bps"])
    drop = ["said_share", "fell", "said", "card_said", "simple_said"]
    both = pd.concat([history.drop(columns=drop, errors="ignore"), y], ignore_index=True)
    return pc.forecast(both, days)


# ---------------------------------------------------------------- the research part
def _limit() -> None:
    from threadpoolctl import threadpool_limits

    global _KEEP
    _KEEP = threadpool_limits(2)


def _store(settings: Settings | None = None) -> Settings:
    from esw.config import use_settings
    from esw.evaluation import held_out

    s = held_out.settings_for(STORE, settings or get_settings())
    use_settings(s)
    return s


def _base_prices(out: Path) -> None:
    from esw.trading.spread import load_model

    s = _store()
    p = fund_days(s, "2023-06-01")
    f = funds_table(p, s, load_model(s))
    f[f["date"] >= FIRST].to_parquet(out / "base_funds.parquet", index=False)
    chain_table(s, "2010-01-01").to_parquet(out / "base_chain.parquet", index=False)
    e = pd.read_parquet(s.path("derived") / "labels" / "episodes.parquet")
    e = e[e["group"].isin(GROUPS) & pd.to_datetime(e["onset"]).ge(FIRST)]
    e = e.rename(columns={"onset": "date"})[[*KEY, "end", "n_days", "direction", "peak_dev_bps"]]
    e.to_parquet(out / "base_breakdowns.parquet", index=False)


def _base_calls(out: Path) -> None:
    from esw.evaluation.splits import market_days
    from esw.models.inputs import signal_table
    from esw.value.live import change_cards

    s = _store()
    p, days, table = fund_days(s, "2023-06-01"), market_days("IN", s), signal_table("IN", s)
    history = pd.read_parquet(s.root / "data" / "derived" / "value" / "calls.parquet")
    years = range(FIRST.year, s.params.DATA_CUTOFF.year + 1)
    c = missing_calls(p, table, history, {y: change_cards(s, y) for y in years}, days)
    c.to_parquet(out / "base_calls.parquet", index=False)
    u = p.loc[p["unusual"] & p["date"].ge(FIRST), [*KEY, "dev_bps"]]
    cards.closing(table, u, s, years, days).to_parquet(out / "base_closing.parquet", index=False)


def _base_risk(out: Path) -> None:
    from esw.models.inputs import signal_table

    s = _store()
    run = s.path("runs") / EXAM_RUN
    group = pd.read_parquet(s.path("curated") / "instrument.parquet").set_index("instrument_id")["group"]
    table = signal_table("IN", s)
    table = table[table["instrument_id"].map(group).isin(GROUPS) & table["date"].ge("2023-12-01")]
    d = cards.breakdown(table, s, range(FIRST.year, s.params.DATA_CUTOFF.year + 1))
    ev = _indicators(get_settings().root)
    i = cards.incidents(
        ev[ev["group"].isin(GROUPS) & ev["date"].ge("2023-12-01")],
        pd.read_parquet(run / "explain" / "library_IN.parquet"),
    )
    d.merge(i, on=KEY, how="left").to_parquet(out / "base_risk.parquet", index=False)


def _base_gold(out: Path) -> None:
    from esw.explain.money import contract_book, gold_days
    from esw.trading.gold_switch import load_market

    m = load_market("gold", _store())
    gold_days(m, start="2015-01-01").to_parquet(out / "base_gold.parquet", index=False)
    contract_book(m).to_parquet(out / "base_gold_book.parquet", index=False)


def build_base(settings: Settings) -> None:
    """Tables up to DATA_CUTOFF, from the opened store and the stored exam. Needed once, and after `esw value build`."""
    from esw.value.report import load_tables

    out, done = folder(settings), folder(settings) / "base.json"
    out.mkdir(parents=True, exist_ok=True)
    done.unlink(missing_ok=True)
    value = settings.path("derived") / "value"
    t, run_id = load_tables(settings)
    t["other_fund_rows"].to_parquet(out / "base_other.parquet", index=False)
    shutil.copyfile(value / "stages.parquet", out / "base_stages.parquet")
    group = pd.read_parquet(settings.path("curated") / "instrument.parquet").set_index("instrument_id")[
        "group"
    ]
    r = cards.exam_outcomes(settings.path("runs") / EXAM_RUN, "y_h5_IN_all")
    r.assign(group=r["instrument_id"].map(group)).to_parquet(out / "base_exam_risk.parquet", index=False)
    us = pd.read_parquet(settings.path("runs") / US_RUN / "oof" / "rev_h5_US_core.parquet", columns=[*KEY, "group", "y"])  # fmt: skip
    us.to_parquet(out / "base_us_exam.parquet", index=False)
    with ProcessPoolExecutor(WORKERS, initializer=_limit) as pool:
        for f in [pool.submit(j, out) for j in (_base_risk, _base_calls, _base_prices, _base_gold)]:
            f.result()
    done.write_text(json.dumps({"value_run": run_id, "exam_run": EXAM_RUN, "last_day": str(settings.params.DATA_CUTOFF)}), encoding="utf-8")  # fmt: skip


# ---------------------------------------------------------------- the live part
def whole_book(m) -> pd.DataFrame:
    """`contract_book` plus the last finished contract, which it leaves out because no later contract has ended."""
    from esw.explain import money as mo
    from esw.trading.gold_switch import Costs, Rule, cost_rule, simulate
    from esw.trading.gold_switch_study import per_contract

    book, costs = mo.contract_book(m), Costs()
    last = per_contract(m, cost_rule(m, costs), costs).iloc[-1]
    ref = simulate(m, Rule(always=True), costs)
    start, end = pd.Timestamp(last["contract change"]), ref.index[ref["action"].eq("roll")][-1]
    at = m.dates.get_loc(end) + mo.SETTLE_DAYS
    if len(book) and start <= book["start"].max() or at >= len(m.dates):
        return book
    row = {"start": start, "end": end, "gap": last["future cheaper by (bps)"], "signal": last["signal"], "rule": last["rule: Rs lakh per 100 crore"],
           "future": last["always futures: Rs lakh"], "bill": pd.Series(m.interest, index=m.dates)[start], "known": m.dates[at]}  # fmt: skip
    return pd.concat([book, pd.DataFrame([row])], ignore_index=True)


def _gold_live(live: Settings, out: Path, after: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """`gold_days` for the new days; record and past case also use the contracts before the live store began."""
    from esw.explain import money as mo
    from esw.monitors.switch import live_market

    m = live_market(live)
    d, old, new = mo.gold_days(m, start=str((after + pd.Timedelta(days=1)).date())), pd.read_parquet(out / "base_gold_book.parquet"), whole_book(m)  # fmt: skip
    book = pd.concat([old, new[new["start"] > old["start"].max()]], ignore_index=True)
    bill, t = pd.Series(m.interest, index=m.dates), mo.templates()
    for i, r in d.iterrows():
        past = book[book["known"].le(r["date"])]
        d.at[i, "record"] = mo.metal_record(past) if r["signal"] == "metal" else mo.gold_record(past[past["signal"].eq("futures")], r["date"])  # fmt: skip
        q = past.loc[((past["gap"] - r["gap_bps"]).abs() / 40 + (past["bill"] - bill[r["date"]]).abs() * 100).idxmin()]  # fmt: skip
        what = f"Holding the future instead of metal {'gained' if q['future'] > 0 else 'lost'} Rs {abs(q['future']):.0f} lakh per Rs 100 crore."
        d.at[i, "case"] = t["case"]["gold"].format(date=f"{q['start']:%d %b %Y}", gap=mo.money(q["gap"]), side="cheaper" if q["gap"] > 0 else "dearer", result=what)  # fmt: skip
    return d, book


def _indicators(root: Path) -> pd.DataFrame:
    """The cause indicators of every Indian fund-day up to DATA_CUTOFF, as the exam stored them."""
    new = pd.read_parquet(root / "runs" / EXAM_RUN / "explain" / "evidence.parquet")
    old = pd.read_parquet(root / "data" / "derived" / "explain" / "evidence_IN.parquet")
    return pd.concat([old[old["date"] < new["date"].min()], new], ignore_index=True)


def live_tables(settings: Settings) -> dict[str, pd.DataFrame]:
    """The same tables for the days after DATA_CUTOFF, from the live store."""
    from esw.evaluation import held_out
    from esw.monitors.live import live_settings
    from esw.value import live as lv

    out, live = folder(settings), live_settings(settings)
    x, store = lv.compute(live, settings), held_out.settings_for(STORE, settings)
    after, p, days, table = x["after"], x["p"], x["days"], x["signals"]
    # an evening is shown when at least half of the funds have price and NAV, the rule of the forward log
    from esw.monitors.log import _complete_days

    panel = pd.read_parquet(live.path("derived") / "pricing" / "pricing_panel.parquet", columns=[*KEY, "market", "valid"])  # fmt: skip
    x["stages"] = x["stages"][x["stages"]["date"].isin(_complete_days(panel, "IN"))]
    years = sorted(table.loc[table["date"] > after, "date"].dt.year.unique())
    inst = pd.read_parquet(live.path("curated") / "instrument.parquet").set_index("instrument_id")
    f = funds_table(p, live, lv._cost_model(store, live, after))
    recent = table[table["date"] > after - pd.Timedelta(days=20)]  # a few days before, for `running`
    risk = cards.breakdown(recent, store, years)
    ev = cards.new_rarity(_indicators(settings.root), table, after)
    ev["group"] = ev["instrument_id"].map(inst["group"])
    old = pd.read_parquet(settings.path("runs") / EXAM_RUN / "explain" / "evidence.parquet")
    old = old[old["group"].isin(GROUPS) & old["date"].gt(after - pd.Timedelta(days=20))]
    lib = pd.read_parquet(settings.path("runs") / EXAM_RUN / "explain" / "library_IN.parquet")
    risk = risk.merge(cards.incidents(pd.concat([old, ev], ignore_index=True), lib), on=KEY, how="left")
    u = p.loc[p["unusual"] & p["date"].gt(after), [*KEY, "dev_bps"]]
    basis = pd.read_parquet(live.path("derived") / "basis" / "basis_daily.parquet")
    us = pd.read_parquet(live.path("derived") / "pricing" / "pricing_panel.parquet", filters=[("market", "==", "US")])  # fmt: skip
    us = us.assign(fund=us["instrument_id"].map(inst["ticker"]), underlying=us["instrument_id"].map(inst["underlying"]))  # fmt: skip
    gold, book = _gold_live(live, out, min(after, LAST_BILL))
    parts = {
        "funds": f, "calls": x["calls"], "stages": x["stages"], "other": x["other"], "chain": chain_table(live, "2024-01-01"),
        "gold": gold, "risk": risk, "closing": cards.closing(table, u, store, years, days) if len(u) else None,
        "basis": basis[basis["underlying"].str.contains("gold|silver")],
        "us": us[[*KEY, "fund", "group", "underlying", "close", "nav", "prem_bps", "b_bps", "dev_bps", "z", "band_lo_bps", "band_hi_bps", "valid"]],
    }  # fmt: skip
    bill = pd.read_parquet(
        live.path("curated") / "series_daily.parquet", filters=[("series_id", "==", "in_tbill91")]
    )
    return parts | {"days": pd.DataFrame({"date": days}), "gold_book": book, "bill_date": bill["date"].max()}


# ---------------------------------------------------------------- both together
def _join(name: str, base: pd.DataFrame | None, new: pd.DataFrame | None, after: pd.Timestamp, days: pd.DatetimeIndex) -> pd.DataFrame:  # fmt: skip
    if base is None:
        return new
    if new is None or not len(new):
        return base
    if name == "gold":
        after = min(after, LAST_BILL)
    old = base[base["date"] <= after]
    if name == "chain":  # a split rescales the history of a fund: bring the older prices to today's units
        old = rescaled(old, new, after)
    if name == "calls":  # outcomes that became known after the research data ended
        k = [*KEY, "horizon"]
        late = new.loc[new["fell"].notna(), [*k, "d", "d_share", "fell"]]
        old = old.set_index(k)
        old = old.fillna(late.set_index(k)).reset_index()
    if name == "other":
        k = [*KEY[1:], "fund", "other"]
        old = old.set_index(k).fillna(new.set_index(k)[["gross", "buyer", "holder"]]).reset_index()
    out = pd.concat([old, new[new["date"] > after]], ignore_index=True)
    if name == "other":  # the live store counts its events from 2024 on
        out["event"] = event_id(out["date"], out["metal"], days)
    return out


def rescaled(old: pd.DataFrame, new: pd.DataFrame, after: pd.Timestamp) -> pd.DataFrame:
    m = old.merge(new[[*KEY, "close"]], on=KEY, suffixes=("", "_now"))
    m = m[m["date"].le(after)].sort_values("date").groupby("instrument_id").tail(1).set_index("instrument_id")
    f = (m["close_now"] / m["close"]).where(lambda r: (r - 1).abs() > 0.01, 1.0)
    f = old["instrument_id"].map(f).fillna(1.0)
    return old.assign(close=old["close"] * f, nav=old["nav"] * f)


def build(settings: Settings | None = None, base: bool = False) -> dict:
    """Write `data/desk/<table>.parquet`. The files are replaced one by one at the end, so a reader never sees a half table."""
    settings = settings or get_settings()
    out, after = folder(settings), pd.Timestamp(settings.params.DATA_CUTOFF)
    from esw.value.report import load_tables

    done = out / "base.json"
    value_run = load_tables(settings)[1]
    if base or not done.exists() or json.loads(done.read_text(encoding="utf-8"))["value_run"] != value_run:
        build_base(settings)
    live = live_tables(settings)
    meta = json.loads(done.read_text(encoding="utf-8"))
    tab = {}
    for n in TABLES:
        b = out / f"base_{n}.parquet"
        tab[n] = _join(
            n,
            pd.read_parquet(b) if b.exists() else None,
            live.get(n),
            after,
            pd.DatetimeIndex(live["days"]["date"]),
        )
    tab |= {"days": live["days"], "gold_book": live["gold_book"]}
    s = tab["stages"]
    meta |= {
        "research_end": str(after.date()), "last_evening": str(s["date"].max().date()),
        "built_utc": f"{dt.datetime.now(dt.UTC):%Y-%m-%dT%H:%M:%SZ}",
        "cards_fitted_before": int(s["date"].max().year),
    }  # fmt: skip
    from esw.brief.dates import duty_check

    metal = tab["funds"].drop_duplicates("instrument_id").set_index("instrument_id")["metal"]
    meta["check"] = duty_check(tab["chain"], metal, s["date"].max(), settings)
    bill = pd.Timestamp(live["bill_date"])
    meta["bill_date"] = str(bill.date())
    if (s["date"].max() - bill).days > 15:
        meta["check"].append(f"the last T-bill auction in the data is of {bill:%d %b %Y}: is the RBI page still read?")  # fmt: skip
    for n, t in tab.items():
        t.to_parquet(out / f"new_{n}.parquet", index=False)
    for n in tab:
        os.replace(out / f"new_{n}.parquet", out / f"{n}.parquet")
    (out / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return meta | {n: len(t) for n, t in tab.items()}


def load(settings: Settings | None = None) -> dict:
    """All desk tables, `meta`, and `value`, the tables behind the one page."""
    from esw.value.report import load_tables

    settings = settings or get_settings()
    f = folder(settings)
    if not (f / "meta.json").exists():
        raise FileNotFoundError("run `esw desk` first")
    d = {n: pd.read_parquet(f / f"{n}.parquet") for n in (*TABLES, "days", "gold_book")}
    return d | {"meta": json.loads((f / "meta.json").read_text(encoding="utf-8")), "value": load_tables(settings)[0]}  # fmt: skip
