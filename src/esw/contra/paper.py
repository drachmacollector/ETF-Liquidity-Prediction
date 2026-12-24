"""Paper log of rule B of `config/contra_rule.md` (D-092): sell the dear ETF, buy the future, both at 3:00 to 3:30 PM of the same day. No order is
ever placed. `python -m esw.contra.paper`; started by `scripts/daily_log.py` after the evening log is safe.

MCX's file of a day comes the next morning, so the lines of a day are written at about 7:15 AM of the next day: after the trade would have
been opened, 20 trading days before its result. The rule has no freedom, so nobody can choose. A line counts when it was written before
the close of the next trading day. Lines are added to `outputs/forward_log/contra_paper.csv`, never changed.

World metal: COMEX futures by 5 minutes (Yahoo) instead of spot by the minute; only its moves within a day matter."""

from __future__ import annotations

import datetime as dt
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.contra import trade as T
from esw.contra.clock import World, factor, ratios
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.value.metals import METAL, event_id, fund_days

FIRST_DAY = pd.Timestamp("2026-12-24")
SIZE, RULE, ENOUGH = "Rs 1 lakh", T.RULES["B"], 10
RESULTS = "contra_paper_results.csv"  # beside the scorecard: every finished paper trade
COLUMNS = ["date", "written_at", "in_time", "metal", "kind", "fund", "dearer_pct", "etf_price", "future", "future_price", "one_way_cost_pct", "text", "code", "disclaimer"]  # fmt: skip


def log_file(s: Settings) -> Path:
    return s.root / "outputs" / "forward_log" / "contra_paper.csv"


def read_log(s: Settings) -> pd.DataFrame:
    p = log_file(s)
    return pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame(columns=COLUMNS)


def fetch_world(s: Settings, now: dt.datetime, back: int = 5) -> int:
    """COMEX gold and silver by 5 minutes of the last days, saved like the other prices of `esw.ingest.yf_hours`."""
    from esw.ingest import yf_hours as Y
    from esw.runlog import append_ingest_log, iso_utc, sha256_file

    got = [
        x
        for x in (Y._bars(k, "5m", f"{now - dt.timedelta(days=back):%Y-%m-%d}") for k in ("GC=F", "SI=F"))
        if x is not None
    ]
    if not got:
        return 0
    x = pd.concat(got, ignore_index=True).assign(asked_at=pd.Timestamp(now).as_unit("us"))
    out = Y.raw_dir(s) / f"{now:%Y-%m-%d_%H%M%S}"
    out.mkdir(parents=True, exist_ok=False)
    p = out / "world_5m.parquet"
    x.to_parquet(p, index=False)
    append_ingest_log({"run_id": "", "source": Y.SOURCE, "url": "yfinance:world:5m:paper", "instrument_id": None, "error": None, "ts_utc": iso_utc(), "http_status": None,
                       "bytes": p.stat().st_size, "sha256": sha256_file(p), "path": p.relative_to(s.root).as_posix(), "rows_parsed": len(x), "status": "ok",
                       "date_min": str(x["t"].min()), "date_max": str(x["t"].max())})  # fmt: skip
    return len(x)


def world(s: Settings) -> pd.DataFrame:
    """All saved 5-minute bars of COMEX; the time is that of the end of the bar."""
    from esw.ingest.yf_hours import _read_all

    x = _read_all(s, "world", "5m")
    x["metal"] = x["symbol"].map({"GC=F": "gold", "SI=F": "silver"})
    return x.dropna(subset=["metal", "close"]).assign(t=lambda d: d["t"] + pd.Timedelta(minutes=5))[
        ["t", "close", "metal"]
    ]


def markets(s: Settings, live: Settings, minutes: pd.DataFrame) -> tuple[list[dict], dict]:
    """The dictionaries of `esw.contra.trade.markets` from the live store."""
    from esw.evaluation import held_out
    from esw.trading.dear_etf import CONTRACTS, _fee, contract_index
    from esw.trading.labels import LIQUID_INR, _costs, _rate
    from esw.value.live import _cost_model
    from esw.value.study import STORE

    fut = pd.read_parquet(live.path("curated") / "futures_daily.parquet")
    p = fund_days(live, "2026-06-01")
    cm = _costs(live)
    model = _cost_model(held_out.settings_for(STORE, s), live, pd.Timestamp(s.params.DATA_CUTOFF))
    _, symbols, half = CONTRACTS[SIZE]
    out, tables = [], {}
    for group, metal in METAL.items():
        w = World(minutes, metal)
        r = ratios(fut[fut["date"].ge(minutes["t"].min().tz_localize(None))], w, metal)
        tables[metal] = r
        q = T.early_signal(p[p["group"].eq(group)], partial(T.fund_value_move, fut, w, r, metal))
        index, at_315 = contract_index(symbols[group], live, p["date"].max()), factor(r, w)
        for fund, g in q.groupby("fund"):
            g = g.set_index("date").sort_index()
            i = g.index
            one_way = model.estimate(g["instrument_id"], i, 1e5)["central"].to_numpy()
            traded = g["traded_value"].fillna(0).gt(0) & g["lock_class"].ne("confirmed_locked")
            px, liquid = np.log(g["close"].where(traded)), g["adv"].ge(LIQUID_INR).to_numpy()
            night = index["log"].reindex(i).ffill().to_numpy()
            out.append({"fund": fund, "group": group, "metal": metal, "date": i.to_numpy(), "early": g["gap_early"].to_numpy(float), "value": g["value_early"].to_numpy(float), "dev": g["gap_bps"].to_numpy(float),
                        "prem": g["prem_bps"].to_numpy(float), "etf": px.to_numpy(), "etf_last": px.ffill().to_numpy(), "true_night": night,
                        "between": night + at_315.reindex(i).to_numpy(), "rolls": index["roll"].reindex(i).fillna(0).cumsum().to_numpy(), "one_way": one_way,
                        "known_liquid": np.r_[False, liquid[:-1]], "known_cost": np.r_[np.nan, one_way[:-1]], "etf_fee": _fee(cm, "etf", "etf_commodity", i),
                        "future_turn": _fee(cm, "future", "commodity_future", i) + 2 * half, "bill": _rate(live, "in_tbill91", i), "trades": np.full(len(i), np.nan)})  # fmt: skip
    return out, tables


def ready(day: pd.Timestamp, funds: list[dict], tables: dict, metal: str) -> str:
    """Empty when everything for `day` is here, else what is missing."""
    if day not in tables[metal].index:
        return "MCX's prices of the day are not here"
    if not any(_known(f, day) for f in funds if f["metal"] == metal):
        return "no world price at MCX's opening or in the afternoon, or no NAV of the day before"
    return ""


def _known(f: dict, day: pd.Timestamp) -> bool:
    """Value before 3:00 PM and both prices of the trade are there."""
    k = pd.DatetimeIndex(f["date"]).get_indexer([day])[0]
    return bool(
        k > 0 and np.isfinite(f["value"][k]) and np.isfinite(f["etf"][k]) and np.isfinite(f["between"][k])
    )


def signals(funds: list[dict], day: pd.Timestamp, metal: str) -> list[dict]:
    """Funds that meet the rule on `day`."""
    out = []
    for f in funds:
        k = pd.DatetimeIndex(f["date"]).get_indexer([day])[0]
        if f["metal"] != metal or k < 1:
            continue
        if (
            f["early"][k] >= RULE.gap_bps
            and f["known_liquid"][k]
            and f["known_cost"][k] <= RULE.max_cost_bps
            and _known(f, day)
        ):
            out.append(
                {
                    "fund": f["fund"],
                    "gap": f["early"][k],
                    "etf": float(np.exp(f["etf"][k])),
                    "cost": f["known_cost"][k],
                }
            )
    return sorted(out, key=lambda x: -x["gap"])


def lines(
    day: pd.Timestamp, funds: list[dict], tables: dict, now: dt.datetime, next_day: pd.Timestamp, code: str
) -> pd.DataFrame:
    rows, close = [], (next_day + pd.Timedelta(hours=15, minutes=30)).to_pydatetime()
    for metal in ("gold", "silver"):
        base = {"date": str(day.date()), "written_at": now.strftime("%Y-%m-%d %I:%M:%S %p"), "in_time": now.replace(tzinfo=None) < close, "metal": metal, "code": code, "disclaimer": DISCLAIMER}  # fmt: skip
        why = ready(day, funds, tables, metal)
        if why:
            rows.append(base | {"kind": "not possible", "text": f"No answer for {metal}: {why}."})
            continue
        r = tables[metal].loc[day]
        future = float(np.exp(factor(tables[metal].loc[[day]], tables[f"{metal} world"]).iloc[0])) * r["F1"]
        base |= {"future": r["contract_id"], "future_price": round(future, 0)}
        found = signals(funds, day, metal)
        if not found:
            rows.append(
                base | {"kind": "nothing dear", "text": f"No {metal} ETF was 2% dear before 3:00 PM."}
            )
        for x in found:
            text = (f"{x['fund']} was {x['gap'] / 100:.1f}% dearer than usual before 3:00 PM. On paper: sell candidate at the close, future instead, back after {RULE.hold} trading days. "
                    "Paper log only: this trade is not proven (D-091).")  # fmt: skip
            rows.append(base | {"kind": "paper trade", "fund": x["fund"], "dearer_pct": round(x["gap"] / 100, 2), "etf_price": round(x["etf"], 2), "one_way_cost_pct": round(x["cost"] / 100, 3), "text": text})  # fmt: skip
    out = pd.DataFrame(rows).reindex(columns=COLUMNS)
    for t in out["text"]:
        assert_output_ok(f"{t} {DISCLAIMER}")
    return out


def judge(log: pd.DataFrame, funds: list[dict], days: pd.DatetimeIndex) -> pd.DataFrame:
    """Results of the logged paper trades by the code of the test: only logged signals count, one open trade per fund, after costs."""
    x = log[log["kind"].eq("paper trade") & log["in_time"].astype(str).eq("True")]
    keep = set(zip(pd.to_datetime(x["date"]), x["fund"], strict=True))
    only = [
        f
        | {
            "early": np.where(
                [(d, f["fund"]) in keep for d in pd.DatetimeIndex(f["date"])], f["early"], np.nan
            )
        }
        for f in funds
    ]
    o = T.trades(only, RULE)
    if o.empty:
        return pd.DataFrame(columns=["fund", "metal", "date", "exit", "net", "event"])
    return o.assign(event=event_id(o["date"], o["metal"], days))


def scorecard(log: pd.DataFrame, o: pd.DataFrame, days: pd.DatetimeIndex, last: pd.Timestamp) -> str:
    seen, rows = set(log["date"]), []
    due = days[(days >= FIRST_DAY) & (days <= last)]
    in_time = (
        log[log["in_time"].astype(str).eq("True") & log["kind"].ne("not possible")].groupby("date").size()
    )
    for m in ("gold", "silver"):
        y, z = log[log["metal"].eq(m) & log["kind"].eq("paper trade")], o[o["metal"].eq(m)]
        e = z.groupby("event")["net"].mean() if len(z) else pd.Series(dtype=float)
        rows.append({"metal": m, "signals": len(y), "finished trades": len(z), "episodes": len(e), "with a gain": int((e > 0).sum()), "Rs on Rs 1 lakh": f"{10 * e.mean():+,.0f}" if len(e) else "",
                     "enough to judge": "yes" if len(e) >= ENOUGH else "too early"})  # fmt: skip
    missing = [f"{d:%d %b %Y}" for d in due if str(d.date()) not in seen]
    text = f"""# Scorecard of the paper log: dear ETF against future

No money, no orders. Rule B of `config/contra_rule.md`: a gold or silver ETF is 2% dearer than usual before 3:00 PM; on paper it is sold at the close and the MCX future bought in the same half hour, back after 20 trading days. Tested on old years it met its mark but was not firm (`reports/contra/contra_tests.md`), so it is watched here and recommended to nobody.

Days since {FIRST_DAY:%d %B %Y}: {len(due)}, written in time {len(in_time)}{", missing: " + ", ".join(missing) if missing else ""}.

{pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True)}

A line counts when it was written before the close of the next trading day. Result after costs, before tax. First judgement after {ENOUGH} episodes; that can take a year or more.

{DISCLAIMER}
"""
    assert_output_ok(text)
    return text


def main(now: dt.datetime | None = None, download: bool = True) -> dict:
    from esw.afternoon.live import trading_days
    from esw.monitors.live import live_settings
    from esw.runlog import git_commit

    s = get_settings()
    live, now = live_settings(s), now or dt.datetime.now().astimezone()
    log, days = read_log(s), trading_days(live)
    fut_last = pd.read_parquet(live.path("curated") / "futures_daily.parquet", columns=["date"])["date"].max()
    due = [d for d in days[(days >= FIRST_DAY) & (days <= fut_last)] if str(d.date()) not in set(log["date"])]
    res = {"written": 0, "days": [str(d.date()) for d in due], "paper_trades": 0}
    if not due and not log["kind"].eq("paper trade").any():
        return res
    if download and due:
        fetch_world(s, now.astimezone(dt.UTC))
    minutes = world(s)
    funds, tables = markets(s, live, minutes)
    tables |= {f"{m} world": World(minutes, m) for m in ("gold", "silver")}
    have = max(pd.Timestamp(f["date"][-1]) for f in funds)
    new = [
        lines(d, funds, tables, now, days[days.get_loc(d) + 1], git_commit(s.root)[:7])
        for d in due
        if d <= have
    ]
    if new:
        x = pd.concat(new, ignore_index=True)
        p = log_file(s)
        x.to_csv(p, mode="a", header=not p.exists(), index=False, lineterminator="\n")
        res |= {"written": len(x), "paper_trades": int(x["kind"].eq("paper trade").sum())}
        log = read_log(s)
    if len(log):
        out = s.path("reports") / "forward" / "contra_paper_scorecard.md"
        o = judge(log, funds, days)
        out.write_text(scorecard(log, o, days, min(fut_last, have)), encoding="utf-8", newline="\n")
        o[["fund", "metal", "date", "exit", "net", "event"]].to_csv(out.with_name(RESULTS), index=False, date_format="%Y-%m-%d", float_format="%.2f", lineterminator="\n")  # fmt: skip
    return res


if __name__ == "__main__":
    print(main())
