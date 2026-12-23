"""Run the monitors for one day or all days after DATA_CUTOFF and append to `outputs/forward_log/monitors.csv`.

The file is append-only. A key is (asof_date, monitor, id). A day already logged is skipped; `rerun=True` checks it
again and adds a new line with `revision` + 1 where a value changed, or a "withdrawn" line where a monitor no longer
fires. Old lines are never touched.

`backfilled` is true when the line was written after the decision time of its day (08:00 in the listing market on the
next trading day). Only lines with `backfilled = False` are evidence that a statement came before the outcome.
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import dev_end
from esw.monitors.live import live_settings
from esw.monitors.rules import ELEVATED_GROUPS, MonitorParams, triggers
from esw.monitors.switch import live_market, metal_or_future
from esw.runlog import git_commit

DISCLAIMER = "Model estimate for internal research. Not investment advice."
KEY = ["asof_date", "monitor", "id"]
LOG_COLUMNS = [
    "asof_date", "market", "monitor", "id", "name", "direction", "value", "unit", "threshold", "text",
    "data_through", "decision_time_utc", "logged_at_utc", "backfilled", "revision", "git_commit", "disclaimer",
]  # fmt: skip
MARKETS = {"US": ("XNYS", "America/New_York"), "IN": ("XNSE", "Asia/Kolkata")}
EVERY_DAY = ("cheapest_fund", "metal_or_future", "market_alarm")  # logged daily by design, not a firing
VALUE_MONITORS = ("market_alarm", "premium_call", "buy_other_fund")  # `esw.value.live`
MIN_FUND_SHARE = 0.5  # a day is logged only when at least half of the market's usual funds have price and NAV


def log_path(settings: Settings | None = None) -> Path:
    return (settings or get_settings()).path("outputs") / "forward_log" / "monitors.csv"


def read_log(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=LOG_COLUMNS)
    return pd.read_csv(path, dtype={"id": str, "name": str}, keep_default_na=False, na_values={"value": [""]})


def decision_time(asof: pd.Timestamp, days: pd.DatetimeIndex, tz: str) -> pd.Timestamp:
    """08:00 local on the next trading day (Spec §4.1)."""
    nxt = days[days > asof]
    day = nxt[0] if len(nxt) else asof + pd.offsets.BDay(1)
    return (day + pd.Timedelta(hours=8)).tz_localize(tz).tz_convert("UTC")


def _forecast(text: pd.Series) -> np.ndarray:
    """The three figures of a premium call ("1.1 points in 1 day, 1.4 in 3, 1.6 in 5"); empty for every other line."""
    return text.fillna("").astype(str).str.extract(r"([\d.]+ points in 1 day, [\d.]+ in 3, [\d.]+ in 5)")[0].fillna("").to_numpy()  # fmt: skip


def new_lines(old: pd.DataFrame, rows: pd.DataFrame, not_run: tuple = ()) -> pd.DataFrame:
    """The lines to append: unseen keys, changed values (next revision), and withdrawn firings of the same days. Lines of
    monitors that could not run today (`not_run`) are neither confirmed nor withdrawn."""
    rows = rows.assign(value=rows["value"].astype(float).round(2))
    if old.empty:
        return rows.assign(revision=0)
    last = old.sort_values("revision", kind="stable").drop_duplicates(KEY, keep="last").set_index(KEY)
    ix = pd.MultiIndex.from_frame(rows[KEY])
    prev = last.reindex(ix)
    seen = prev["revision"].notna().to_numpy()
    before = pd.to_numeric(prev["value"]).to_numpy(float)
    now, drawn = (
        rows["value"].to_numpy(float),
        prev["text"].astype(str).str.startswith("Withdrawn").to_numpy(),
    )
    same = seen & (np.isclose(before, now, atol=0.005) | (np.isnan(before) & np.isnan(now) & ~drawn))
    same &= prev["name"].eq(rows["name"].to_numpy()).to_numpy()
    # a stage, a signal or the fund to take instead can change while the number stays the same (I-027)
    same &= prev["direction"].fillna("").astype(str).eq(rows["direction"].fillna("").astype(str).to_numpy()).to_numpy()  # fmt: skip
    same &= _forecast(prev["text"]) == _forecast(rows["text"])
    rev = np.where(seen, pd.to_numeric(prev["revision"]).fillna(0).to_numpy(float) + 1, 0).astype(int)
    out = [rows.assign(revision=rev)[~same]]
    gone = last[last.index.get_level_values(0).isin(set(rows["asof_date"])) & ~last.index.isin(ix)]
    gone = gone[~gone["text"].astype(str).str.startswith("Withdrawn")].reset_index()
    gone = gone[gone["market"].isin(set(rows["market"])) & ~gone["monitor"].isin(not_run)]
    if len(gone):
        g = gone[[c for c in rows.columns if c in gone and c != "revision"]].assign(
            value=np.nan, revision=pd.to_numeric(gone["revision"]) + 1,
            text="Withdrawn: with today's data this monitor no longer fires for that day.",
        )  # fmt: skip
        stamp = ["data_through", "decision_time_utc", "logged_at_utc", "backfilled", "git_commit"]
        for c in (c for c in stamp if c in rows):
            g[c] = g["asof_date"].map(rows.drop_duplicates("asof_date").set_index("asof_date")[c])
        out.append(g)
    return pd.concat(out, ignore_index=True)


def append(path: Path, rows: pd.DataFrame, not_run: tuple = ()) -> int:
    """Append `rows` to the log; returns the number of lines written."""
    add = new_lines(read_log(path), rows, not_run).reindex(columns=LOG_COLUMNS)
    if add.empty:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    add.to_csv(buf, index=False, header=not path.exists(), lineterminator="\n")
    with open(path, "a", encoding="utf-8", newline="") as fh:
        fh.write(buf.getvalue())
    return len(add)


def _load(live: Settings) -> dict:
    cur, der = live.path("curated"), live.path("derived")
    if not (der / "pricing" / "pricing_panel.parquet").exists():
        raise FileNotFoundError("no live store: run `update_live` first")
    inst = pd.read_parquet(cur / "instrument.parquet")
    return {
        "panel": pd.read_parquet(der / "pricing" / "pricing_panel.parquet"),
        "basis": pd.read_parquet(der / "basis" / "basis_daily.parquet"),
        "ticker": inst.set_index("instrument_id")["ticker"].to_dict(),
        "calendar": pd.read_parquet(cur / "calendar.parquet", columns=["market", "date", "is_trading"]),
        "switch": metal_or_future(live_market(live)),
    }


def _value_lines(live: Settings, base: Settings) -> tuple[pd.DataFrame | None, str]:
    """The three signals of P20 (`esw.value.live`). A failure must not stop the other monitors, but it is reported."""
    from esw.value.live import value_rows

    try:
        return value_rows(live, base), "ok"
    except Exception as exc:  # noqa: BLE001
        return None, f"NOT LOGGED, {type(exc).__name__}: {exc}"[:200]


def _data_through(tab: dict, market: str, day: pd.Timestamp) -> str:
    """Last date, up to `day`, of each input the monitors of this market used."""
    p, b = tab["panel"], tab["basis"]
    p, b = p[p["market"].eq(market) & (p["date"] <= day)], b[b["date"] <= day]
    b = b[b["underlying"].str.startswith("mcx_") == (market == "IN")].dropna(subset=["mispr_bps"])
    last = {"price": p.loc[p["close"].notna(), "date"].max(), "nav": p.loc[p["nav"].notna(), "date"].max()}
    if market == "IN":
        last["layer1"] = p.loc[p["lp_bps"].notna(), "date"].max()
    last |= b.groupby("underlying")["date"].max().to_dict()
    return json.dumps({k: str(v.date()) for k, v in last.items() if pd.notna(v)})


def _complete_days(panel: pd.DataFrame, market: str) -> pd.DatetimeIndex:
    ok = panel[panel["market"].eq(market)].groupby("date")["valid"].sum()
    usual = ok.rolling(60, min_periods=20).median().shift(1)
    return pd.DatetimeIndex(ok.index[ok >= MIN_FUND_SHARE * usual])


def rows_for(
    days: dict[str, list[pd.Timestamp]], settings: Settings, tab: dict | None = None
) -> pd.DataFrame:
    """Log lines for the given days per market: every firing plus one `run_summary` line per market and day, whose
    value is the number of firings, so that a quiet day is on record too."""
    tab = tab or _load(live_settings(settings))
    panel = tab["panel"][tab["panel"]["group"].isin(ELEVATED_GROUPS)]
    trig = triggers(panel, tab["basis"], MonitorParams.from_settings(settings), tab["ticker"])
    more = [tab[k] for k in ("switch", "value") if tab.get(k) is not None and len(tab[k])]
    trig = pd.concat([trig, *more], ignore_index=True)
    now, commit, out = pd.Timestamp.now(tz="UTC").floor("s"), git_commit(settings.root), []
    for market, dates in days.items():
        code, tz = MARKETS[market]
        cal = tab["calendar"]
        open_days = pd.DatetimeIndex(cal[cal["market"].eq(code) & cal["is_trading"]]["date"]).sort_values()
        for day in dates:
            t = trig[trig["market"].eq(market) & trig["asof_date"].eq(day)]
            fired = t[~t["monitor"].isin(EVERY_DAY)]
            here = panel[panel["market"].eq(market) & panel["date"].eq(day)]
            n = int(here["valid"].sum())
            gone = here[~here["valid"].astype(bool) & here["prem_bps"].notna()]["instrument_id"]
            left = ", ".join(sorted(tab["ticker"].get(i, i) for i in gone))
            note = (
                f" Left out, price without a distribution that the NAV still includes: {left}."
                if left
                else ""
            )
            kinds = ", ".join(f"{k} {v}" for k, v in fired["monitor"].value_counts().sort_index().items())
            s = {
                "asof_date": day, "market": market, "monitor": "run_summary", "id": f"{market}:ALL",
                "name": "All monitors", "direction": "", "value": float(len(fired)), "unit": "firings",
                "threshold": np.nan,
                "text": f"Monitors ran on {n} funds: " + (kinds + "." if kinds else "nothing unusual.") + note,
            }  # fmt: skip
            tau = decision_time(day, open_days, tz)
            out.append(
                pd.concat([pd.DataFrame([s]), t], ignore_index=True).assign(
                    data_through=_data_through(tab, market, day),
                    decision_time_utc=tau.strftime("%Y-%m-%dT%H:%M:%SZ"), backfilled=bool(now > tau),
                )
            )  # fmt: skip
    if not out:
        return pd.DataFrame(columns=LOG_COLUMNS)
    r = pd.concat(out, ignore_index=True).assign(
        logged_at_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"), git_commit=commit, disclaimer=DISCLAIMER
    )
    return r.assign(asof_date=r["asof_date"].dt.strftime("%Y-%m-%d"))


def _run(want, settings: Settings, rerun: bool, path: Path | None) -> dict:
    path = path or log_path(settings)
    tab = _load(live_settings(settings))
    old = read_log(path)
    done = {(r.market, r.asof_date) for r in old[old["monitor"].eq("run_summary")].itertuples()}
    # an Indian day counts as done only with its P20 signals, so that a failure is made up for at the next run
    signals = set(old.loc[old["monitor"].eq("market_alarm"), "asof_date"])
    # nor does a day whose gold signal can be computed now but was never logged (futures file late, I-025)
    gold = set(old.loc[old["monitor"].eq("metal_or_future"), "asof_date"])
    late = set() if tab["switch"] is None else set(tab["switch"]["asof_date"].dt.strftime("%Y-%m-%d")) - gold
    done = {(m, d) for m, d in done if m != "IN" or (d in signals and d not in late)}
    cut = pd.Timestamp(settings.params.DATA_CUTOFF)
    days, incomplete = {}, {}
    for market, (code, _) in MARKETS.items():
        full = _complete_days(tab["panel"], market)
        cal = tab["calendar"]
        last_px = (
            tab["panel"].loc[tab["panel"]["market"].eq(market) & tab["panel"]["close"].notna(), "date"].max()
        )
        d = pd.DatetimeIndex(cal[cal["market"].eq(code) & cal["is_trading"]]["date"])
        d = d[(d > cut) & (d <= last_px)]  # the log never reaches back into the evaluation data
        d = [x for x in d if want is None or x == want]
        incomplete[market] = [str(x.date()) for x in d if x not in full]
        days[market] = [x for x in d if x in full and (rerun or (market, f"{x:%Y-%m-%d}") not in done)]
    value = "nothing to log"
    if days["IN"]:
        tab["value"], value = _value_lines(live_settings(settings), settings)
    rows = rows_for(days, settings, tab)
    failed = VALUE_MONITORS if value.startswith("NOT LOGGED") else ()
    n = append(path, rows, failed) if len(rows) else 0
    return {
        "days": {k: len(v) for k, v in days.items()}, "incomplete_days": incomplete, "lines_written": n, "value_signals": value,
        "missing": missing_daily(rows),
    }  # fmt: skip


def missing_daily(rows: pd.DataFrame) -> list[str]:
    """Indian days of this run without one of the signals that belong to every day."""
    x = rows[rows["market"].eq("IN")] if len(rows) else rows
    have = set(zip(x["asof_date"], x["monitor"], strict=True)) if len(x) else set()
    return [f"{m} {d}" for d in sorted({d for d, _ in have}) for m in EVERY_DAY if (d, m) not in have]


def run_monitors(
    asof, settings: Settings | None = None, rerun: bool = False, path: Path | None = None
) -> dict:
    """Log one day (both markets where complete). `asof` must be after DATA_CUTOFF."""
    settings, day = settings or get_settings(), pd.Timestamp(asof)
    if day <= pd.Timestamp(settings.params.DATA_CUTOFF):
        raise ValueError("the forward log only holds days after DATA_CUTOFF")
    return _run(day, settings, rerun, path)


def run_all(settings: Settings | None = None, rerun: bool = False, path: Path | None = None) -> dict:
    """Log every complete day after DATA_CUTOFF that is not logged yet."""
    return _run(None, settings or get_settings(), rerun, path)


def development_counts(settings: Settings | None = None) -> pd.DataFrame:
    """Firings on development data (US to 2019, India to 2023), from the frozen store: descriptive only."""
    s = settings or get_settings()
    p = pd.read_parquet(s.path("derived") / "pricing" / "pricing_panel.parquet")
    b = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
    end = {m: dev_end(m, s) for m in MARKETS}
    p = p[p["date"] <= p["market"].map(end)]
    b = b[b["date"] <= b["underlying"].str.startswith("mcx_").map({True: end["IN"], False: end["US"]})]
    p = p[p["group"].isin(ELEVATED_GROUPS)]
    t = triggers(p, b, MonitorParams.from_settings(s))
    metal = p["group"].map({"IN_GOLD": "gold", "IN_SILVER": "silver"})
    group = p.drop_duplicates("instrument_id").set_index("instrument_id")["group"]
    t = t[t["monitor"].ne("cheapest_fund")]  # logged every day by design
    t["scope"] = t["id"].map(group).fillna(t["id"])
    base = pd.concat(
        [
            p[p["z"].notna()].groupby("group").size(),
            p[p["lp_bps_med5"].notna()].groupby(metal)["date"].nunique(),
            b[b["mispr_z"].notna()].groupby("underlying").size(),
        ]
    )
    t = t.sort_values(["monitor", "id", "asof_date"])
    gap = t.groupby(["monitor", "id"])["asof_date"].diff().dt.days
    t["start"] = gap.isna() | (gap > 5)  # a new spell after more than 5 calendar days without a firing
    out = t.groupby(["monitor", "scope"]).agg(
        firings=("id", "size"), spells=("start", "sum"), names=("id", "nunique"),
        first=("asof_date", "min"), last=("asof_date", "max"),
    ).reset_index()  # fmt: skip
    out["days_or_fund_days"] = out["scope"].map(base)
    out["share_pct"] = 100 * out["firings"] / out["days_or_fund_days"]
    return out
