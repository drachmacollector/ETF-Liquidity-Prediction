"""The live store behind the forward log: the frozen store plus the days after DATA_CUTOFF.

The research store (`data/curated`, `data/derived`) stays frozen at DATA_CUTOFF. `update_live` downloads the newer days,
and builds a separate store in `data/live/` with the project's own staging, curation, pricing and basis code; only the
paths and the cutoff date of the settings differ. Raw files go to `data/raw/live/<stamp>/` (daily files, which never
change, to `data/raw/live/in_bhav/` and `in_amfi_report/`), so a rebuild of the frozen
store never picks them up. All downloads are logged in the ingest manifest.

Scope: funds of `ELEVATED_GROUPS` (US commodity, Indian gold, silver and international). The live store starts at
`HISTORY_START`, long enough for every trailing window. History comes from the frozen store; only later dates are taken
from the new files, except where a split has rescaled a source's history (`_extend`).

**Indian spot.** MCX refuses scripts, and that is respected. The newest MCX export in `data/manual_drop/in_spot/` is used
as far as it goes. Later days are filled without anyone's help, best source first:
1. IBJA's midday and afternoon rates, blended to 15:15 by the clock and moved to MCX's level (`street_spot`). Tested on
   2014 to 2023: typically 7 bps (gold) and 16 bps (silver) from MCX.
2. The NAVs of Indian metal ETFs, which are struck on the MCX spot since 1 Apr 2026 (`nav_implied_spot`), for days
   without an IBJA rate.
"""

from __future__ import annotations

import calendar
import datetime as dt
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from esw.config import Settings, get_settings
from esw.monitors.rules import ELEVATED_GROUPS

HISTORY_START = pd.Timestamp("2024-01-01")
K_WIN, K_MIN_FUNDS = 20, 3
IBJA_PM_WEIGHT = 0.65  # rates of 12:00 and 17:00 IST, blended to 15:15
LEVEL_WIN, LEVEL_MIN = 60, 20
LATE_NAV_DAYS = 5
SERIES = ["gold_usd_fut", "silver_usd_fut", "usdinr_yf", "ust3m"]
RESCALE_TOL = 0.01
KEYS = ("contract_id", "instrument_id", "series_id", "metal", "market")
IST, NY = ZoneInfo("Asia/Kolkata"), ZoneInfo("America/New_York")


def _with_paths(base: Settings, cutoff: dt.date | None = None, **paths) -> Settings:
    s = base.model_copy(update={"paths": base.paths.model_copy(update=paths)})
    if cutoff:
        s = s.model_copy(update={"params": s.params.model_copy(update={"DATA_CUTOFF": cutoff})})
    return s


def live_settings(
    settings: Settings | None = None, stamp: str = "", cutoff: dt.date | None = None
) -> Settings:
    """Settings whose store is `data/live/`; reference tables, manifest and manual drops are shared."""
    d = "data/live"
    return _with_paths(
        settings or get_settings(), cutoff, raw=f"data/raw/live/{stamp}".rstrip("/"), staged=f"{d}/staged",
        curated=f"{d}/curated", derived=f"{d}/derived", reports=f"{d}/reports",
    )  # fmt: skip


# ----------------------------------------------------------------------------- download
def _bhav(base: Settings, run_id: str, now: dt.datetime) -> int:
    from esw.ingest.india import stage_bhav
    from esw.ingest.nse_bhav import BhavStore

    s = live_settings(base)
    store = BhavStore(s, run_id)
    today = now.astimezone(IST).date()
    # "missing" is only final for old days: a file asked for too early appears later
    store._missing = {d for d in store._missing if d < (today - dt.timedelta(days=5)).isoformat()}
    last = pd.read_parquet(base.path("staged") / "in_bhav" / "bhav_day_summary.parquet")["date"].max()
    days = pd.date_range(last + pd.Timedelta(days=1), pd.Timestamp(today))
    got = [store.fetch(d.date()) for d in days if d.dayofweek < 5 or d.date() in _special_days(base)]
    stage_bhav(s)
    return sum(p is not None for p in got)


def _special_days(base: Settings) -> set[dt.date]:
    c = pd.read_csv(base.path("reference") / "calendar_overrides_in.csv", parse_dates=["date"])
    return set(c["date"].dt.date)


def _amfi(s: Settings, base: Settings, run_id: str, now: dt.datetime) -> int:
    """AMFI's daily report: one file a day with every scheme (the per-fund API throttles 50 requests in a row).
    The last days go to the stamped folder, because late NAVs are still added to them; today's comes after 23:00."""
    from esw.ingest import india
    from esw.ingest import parsers as P
    from esw.ingest.base import stage

    ind = india.load("instruments_in", s)
    want = set(ind[ind["include"] & ind["group"].isin(ELEVATED_GROUPS)]["instrument_id"])
    code = {c: i for c, i in india.amfi_codes(s, include_only=True, predecessors=False).items() if i in want}
    today = pd.Timestamp(now.astimezone(IST).date())
    shared = live_settings(base)
    days = pd.bdate_range(pd.Timestamp(base.params.DATA_CUTOFF) + pd.Timedelta(days=1), today)
    days = days.union(
        pd.DatetimeIndex([d for d in _special_days(base) if days[0].date() <= d <= today.date()])
    )
    frames, ok = [], 0
    for final, store in ((True, shared), (False, s)):
        part = [d.date() for d in days if (d < today - pd.Timedelta(days=LATE_NAV_DAYS)) == final]
        india.fetch_amfi_report(part, store, run_id)
        for d in part:
            p = store.path("raw") / "in_amfi_report" / f"{d:%Y}" / f"{d:%Y%m%d}.txt"
            if p.exists():
                r = P.parse_amfi_nav_report(p.read_bytes())
                r = r[r["amfi_scheme_code"].isin(code) & r["nav"].notna()]
                frames.append(r.assign(raw_path=p.relative_to(s.root).as_posix()))
                ok += 1
    out = pd.concat(frames, ignore_index=True)
    out["instrument_id"], out["source_id"] = out["amfi_scheme_code"].map(code), "in_amfi_report"
    out["ingested_at"] = pd.Timestamp.now(tz="UTC").floor("s")
    out = out.drop_duplicates(["instrument_id", "date"], keep="last")
    stage(out, "in_nav", "in_amfi_report", s)
    return ok


def _us(s: Settings, base: Settings, run_id: str) -> int:
    from esw.ingest import us_issuers as ui
    from esw.ingest.base import Fetcher
    from esw.ingest.us_prices import fetch_tiingo, stage_prices
    from esw.reference import load

    us = load("instruments_us", s)
    us = us[us["include"] & us["group"].isin(ELEVATED_GROUPS)]
    by = us.groupby("nav_source_id")["ticker"].apply(list)
    ids = Path("_probes") / "us_iss_ishares" / "product_screener.json"  # iShares portfolio ids
    (s.path("raw") / ids).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(base.path("raw") / ids, s.path("raw") / ids)
    f = Fetcher(s, run_id)
    jobs = {
        "px": lambda: fetch_tiingo(list(us["ticker"]), s, run_id),
        "gold": lambda: ui.fetch_spdr_gold(by["us_iss_spdr_gold"], s, f),
        "ishares": lambda: ui.fetch_ishares(by["us_iss_ishares"], s, f),
        "uscf": lambda: ui.fetch_uscf(by["us_iss_uscf"], s, f),
        "invesco": lambda: ui.fetch_invesco(by["us_iss_invesco"], s, f),
        "teucrium": lambda: {"all": ui.fetch_teucrium(s, f)},
    }
    with ThreadPoolExecutor(len(jobs)) as ex:  # one host per job
        res = [r for d in ex.map(lambda j: j(), jobs.values()) for r in d.values()]
    stage_prices(s)
    ui.stage_nav(s)
    return sum(r != "failed" for r in res)


def _series(s: Settings, run_id: str) -> int:
    from esw.ingest import market

    st = market.fetch_series(SERIES, s, run_id)
    market.stage_series(s, SERIES)
    return sum(v != "failed" for v in st.values())


def _tbill(s: Settings, base: Settings, run_id: str) -> int:
    """T-bill yields up to the last auction. A job of its own, so that a silent RBI page is reported by name."""
    from esw.ingest import rates_in

    return rates_in.fetch_and_stage(s, run_id, recent=live_settings(base).path("raw") / "in_tbill_rbi")


def _mcx(s: Settings, base: Settings, run_id: str, now: dt.datetime) -> int:
    """Months from the last frozen futures day on, through the same open form as `esw.ingest.mcx.fetch_samco`."""
    from esw.ingest import mcx
    from esw.ingest.base import Fetcher, FetchTask, stage
    from esw.ingest.http import PoliteSession

    last = pd.read_parquet(base.path("staged") / "in_fut" / "mcx.parquet", columns=["date"])["date"].max()
    today, frames = now.astimezone(IST).date(), []
    sess, f = PoliteSession(s, min_seconds=5.0, timeout=180), Fetcher(s, run_id)

    def post(url, params=None, headers=None):
        sess._wait_for_host("www.samco.in")
        return sess.session.post(url, data={**params, "bhavcopy_data[]": "MCX"}, timeout=sess.timeout)

    for m in pd.period_range(last, pd.Timestamp(today), freq="M"):
        end = min(dt.date(m.year, m.month, calendar.monthrange(m.year, m.month)[1]), today)
        path = s.path("raw") / "in_mcx_fut" / "samco" / f"{m.year}{m.month:02d}.zip"
        form = {"start_date": f"{m.year}-{m.month:02d}-01", "end_date": f"{end}", "show_or_down": "2"}
        task = FetchTask("in_mcx_fut_samco", "SERIES:mcx_fut", mcx.SAMCO, path, params=form)
        r = f.run(task, post, validate=lambda b: b[:2] == b"PK")
        if r.path is not None:
            d = mcx.parse_samco_zip(r.path.read_bytes())
            d["source_id"], d["raw_path"] = "in_mcx_fut_samco", r.path.relative_to(s.root).as_posix()
            frames.append(d)
    if frames:
        stage(pd.concat(frames, ignore_index=True)[mcx.COLS], "in_fut", "mcx", s)
    return len(frames)


# ----------------------------------------------------------------------------- extend the frozen tables
def _extend(old: pd.DataFrame, new: pd.DataFrame | None, value: str | None) -> tuple[pd.DataFrame, list[str]]:
    """`old` plus the rows of `new` after each key's last old date. If the two disagree by more than RESCALE_TOL on
    the last common date (a split rescaled the source's history), the key is taken from `new` alone."""
    if new is None or new.empty:
        return old, []
    if old.empty:
        return new, []
    key = next(k for k in KEYS if k in old and k in new)
    new = new.assign(date=new["date"].astype(old["date"].dtype))
    last = new[key].map(old.groupby(key)["date"].max())
    rescaled: list[str] = []
    if value and value in new:
        dates = [key, "date"]
        both = old[[*dates, value]].merge(new[[*dates, value]], on=dates, suffixes=("_o", "_n")).dropna()
        both = both.sort_values("date").groupby(key).tail(1)
        off = (both[f"{value}_n"] / both[f"{value}_o"] - 1).abs() > RESCALE_TOL
        rescaled = sorted(both.loc[off, key].astype(str))
    swap = new[key].astype(str).isin(rescaled)
    add = new[swap | last.isna() | (new["date"] > last)]
    keep = old[~old[key].astype(str).isin(rescaled)]
    return pd.concat([keep, add], ignore_index=True), rescaled


def _ibja(s: Settings, run_id: str) -> int:
    from esw.ingest.base import stage
    from esw.ingest.ibja import fetch_current

    d = fetch_current(s, run_id)
    stage(d, "in_spot_street", "ibja", s)
    return d["date"].nunique()


def street_spot(day: pd.DataFrame, street: pd.DataFrame) -> pd.DataFrame:
    """Domestic spot for the days after the last MCX price, from IBJA rates. `day`: metal, date, price_inr (MCX, one a
    day); `street`: metal, purity, session, date, price_inr. Returns metal, date, price_inr."""
    from esw.pricing.layer1 import street_price

    out = []
    for metal, g in day.groupby("metal"):
        d = g.set_index("date")["price_inr"].sort_index()
        pm = street_price(street, metal).dropna()
        am = street_price(street.assign(session=street["session"].map({"AM": "PM", "PM": "AM"})), metal)
        am = am.reindex(pm.index).fillna(pm)
        blend = pm**IBJA_PM_WEIGHT * am ** (1 - IBJA_PM_WEIGHT)
        ratio = (d / blend).dropna().iloc[-LEVEL_WIN:]
        new = blend[blend.index > d.index[-1]]
        if len(ratio) >= LEVEL_MIN and len(new):
            r = (new * ratio.median()).rename("price_inr").rename_axis("date").reset_index()
            out.append(r.assign(metal=metal))
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["date", "price_inr", "metal"])


def nav_implied_spot(polls: pd.DataFrame, nav: pd.DataFrame, metal_of: dict[str, str]) -> pd.DataFrame:
    """Domestic spot for the days after the last MCX poll, from fund NAVs (see the module notes).

    `polls`: metal, date, price_inr (one price a day); `nav`: instrument_id, date, nav. Returns metal, date, price_inr,
    n_funds, spread_bps (range of the middle half of the funds)."""
    n = nav.assign(metal=nav["instrument_id"].map(metal_of)).dropna(subset=["metal"])
    out = []
    for metal, g in n.groupby("metal"):
        d = polls[polls["metal"].eq(metal)].set_index("date")["price_inr"].sort_index()
        w = g.pivot(index="date", columns="instrument_id", values="nav")
        ratio = w.reindex(d.index[-K_WIN:]).div(d.iloc[-K_WIN:], axis=0)
        k = ratio.median().where(ratio.notna().sum() >= K_WIN // 2)
        est = w[w.index > d.index[-1]].div(k, axis=1)
        q = est.quantile([0.25, 0.75], axis=1).T
        r = pd.DataFrame({"price_inr": est.median(axis=1), "n_funds": est.notna().sum(axis=1)})
        r["spread_bps"] = 1e4 * (q[0.75] - q[0.25]) / r["price_inr"]
        out.append(r[r["n_funds"] >= K_MIN_FUNDS].rename_axis("date").reset_index().assign(metal=metal))
    return pd.concat(out, ignore_index=True)


def _fill_spot(s: Settings, base: Settings) -> pd.DataFrame:
    """Real polls (including a newer manual export), then IBJA days, then NAV-implied days."""
    from esw.ingest.india import stage_spot
    from esw.pricing.layer1 import daily_spot
    from esw.reference import load

    path = s.path("staged") / "in_spot" / "in_spot_mcx.parquet"
    stage_spot(s)
    polls = pd.read_parquet(path)
    polls = polls[polls["date"] >= HISTORY_START]
    day = daily_spot(polls).rename(columns={"domestic_spot_inr": "price_inr"})
    day = day[~day["stale"]]
    ind = load("instruments_in", s)
    metal = {"IN_GOLD": "gold", "IN_SILVER": "silver"}
    g = ind[ind["include"] & ind["group"].isin(metal)]
    nav = [
        pd.read_parquet(s.path("staged") / "in_nav" / f"{n}.parquet")
        for n in ("in_amfi_hist", "in_amfi_report")
    ]
    nav = pd.concat(nav, ignore_index=True)[["instrument_id", "date", "nav"]]
    nav = nav.drop_duplicates(["instrument_id", "date"])
    imp = nav_implied_spot(day, nav, dict(zip(g["instrument_id"], g["group"].map(metal), strict=True)))
    ib = street_spot(day, pd.read_parquet(s.path("staged") / "in_spot_street" / "ibja.parquet"))
    for x in (ib, imp):
        x["date"] = pd.to_datetime(x["date"]).astype("datetime64[ns]")
    have = pd.MultiIndex.from_frame(ib[["metal", "date"]])
    imp = imp[~pd.MultiIndex.from_frame(imp[["metal", "date"]]).isin(have)]
    imp = pd.concat([ib.assign(origin="ibja"), imp.assign(origin="nav")], ignore_index=True)
    unit = polls.groupby("metal")["unit"].last()
    kind = imp["origin"].map({"ibja": "ibja_blend", "nav": "nav_implied_spot"})
    rows = imp.assign(
        polled_at_ist=(imp["date"] + pd.Timedelta(hours=15, minutes=30)).dt.tz_localize(IST),
        spot_time_local="15:30", unit=imp["metal"].map(unit), purity=None, location="", dup_polls=1,
        conflicting_polls=False, series_type=kind, source_id=imp["origin"].map({"ibja": "in_ibja_blend", "nav": "in_nav_implied"}), raw_path="",
        ingested_at=pd.Timestamp.now(tz="UTC").floor("s"),
    )[polls.columns]  # fmt: skip
    for c in ("date", "polled_at_ist"):
        rows[c] = rows[c].astype(polls[c].dtype)
    pd.concat([polls, rows], ignore_index=True).to_parquet(path, index=False)
    return imp


VALUE_COL = {"us_px": "close", "us_nav": "nav", "series": "value", "in_rates": "value"}


def _merge_staged(s: Settings, base: Settings, now: dt.datetime) -> list[str]:
    """Every staged table of the frozen store, cut to HISTORY_START, extended with the new rows."""
    src, dst, notes = base.path("staged"), s.path("staged"), []
    ny_done = pd.Timestamp(now.astimezone(NY).replace(tzinfo=None))
    for p in sorted(src.rglob("*.parquet")):
        rel = p.relative_to(src)
        old = pd.read_parquet(p)
        if rel.name == "in_spot_mcx.parquet" or "date" not in old:
            continue
        new = pd.read_parquet(dst / rel) if (dst / rel).exists() else None
        area = rel.parts[0]
        if new is not None and area == "series":  # drop a price of a session that is still open
            new = new[pd.to_datetime(new["date"]) + pd.Timedelta(hours=18) <= ny_done]
        if new is not None and rel.name == "bhav_day_summary.parquet":
            out = pd.concat([old, new]).drop_duplicates("date", keep="first")
        else:
            out, rescaled = _extend(old[old["date"] >= HISTORY_START], new, VALUE_COL.get(area))
            notes += [f"{rel.stem}: history rescaled for {k}" for k in rescaled]
            if out.empty:  # a series that ended long ago
                (dst / rel).unlink(missing_ok=True)
                continue
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        out.to_parquet(dst / rel, index=False)
    return notes


def ex_dividend_mismatch(panel: pd.DataFrame, div: pd.DataFrame, share: float = 0.5) -> pd.Series:
    """True where the price is already without a distribution and the NAV still includes it, so the "discount" is the
    distribution. Test: adding the distribution back removes at least `share` of the discount to normal.
    `div`: instrument_id, date, vendor_div_cash."""
    d = panel[["instrument_id", "date"]].merge(div, on=["instrument_id", "date"], how="left")
    bps = 1e4 * d["vendor_div_cash"].fillna(0).to_numpy() / panel["nav"].to_numpy()
    dev = (panel["prem_bps"] - panel["b_bps"].fillna(0)).to_numpy()
    return pd.Series((bps > 0) & (dev < 0) & (abs(dev + bps) < (1 - share) * abs(dev)), index=panel.index)


# ----------------------------------------------------------------------------- update
def update_live(settings: Settings | None = None, run_id: str = "", refresh: bool = False) -> dict:
    """Download the days after DATA_CUTOFF and rebuild `data/live/`. A second call on the same day reuses the files
    of the day, unless `refresh`. A failed source is reported, not fatal: its days are then missing and the
    monitors of those days are not logged."""
    from esw.basis.build import build_basis
    from esw.curate.build import build_all
    from esw.pricing.panel import build_panel

    base = settings or get_settings()
    now = dt.datetime.now(dt.UTC)
    stamp = f"{now.astimezone(IST):%Y%m%d_%H%M}" if refresh else f"{now.astimezone(IST):%Y%m%d}"
    s = live_settings(base, stamp, now.astimezone(IST).date())
    if s.path("staged").exists():
        shutil.rmtree(s.path("staged"))  # rebuilt from raw below
    (s.path("reports") / "data").mkdir(parents=True, exist_ok=True)
    jobs = {
        "in_bhav_days": lambda: _bhav(base, run_id, now),
        "in_nav_days": lambda: _amfi(s, base, run_id, now),
        "us_files": lambda: _us(s, base, run_id),
        "series_files": lambda: _series(s, run_id),
        "mcx_months": lambda: _mcx(s, base, run_id, now),
        "ibja_days": lambda: _ibja(s, run_id),
        "tbill_auctions": lambda: _tbill(s, base, run_id),
    }
    info: dict = {"stamp": stamp, "failed": {}}
    with ThreadPoolExecutor(len(jobs)) as ex:
        fut = {k: ex.submit(j) for k, j in jobs.items()}
        for k, v in fut.items():
            try:
                info[k] = v.result()
            except Exception as exc:  # noqa: BLE001 - one source must not stop the log
                info["failed"][k] = f"{type(exc).__name__}: {exc}"[:200]
    from esw.ingest.market import nav_implied_gold, nav_implied_silver

    for f in (nav_implied_gold, nav_implied_silver):
        d = f(s)
        if d is not None and len(d):
            d.to_parquet(s.path("staged") / "series" / f"{d['series_id'].iloc[0]}.parquet", index=False)
    info["notes"] = _merge_staged(s, base, now)
    imp = _fill_spot(s, base)
    info["filled_spot_days"] = {
        f"{m} {o}": int(n) for (m, o), n in imp.groupby(["metal", "origin"]).size().items()
    }
    res = build_all(s)
    px = res["px"]
    (s.path("curated") / "DATA_CUTOFF.txt").write_text(f"{px['date'].max().date()}\n", encoding="utf-8")
    inst = pd.read_parquet(s.path("curated") / "instrument.parquet")
    ids = inst[inst["include"] & inst["group"].isin(ELEVATED_GROUPS)]["instrument_id"].tolist()
    panel = build_panel(s, ids)
    div = pd.read_parquet(s.path("staged") / "us_px" / "us_px_tiingo.parquet")
    div = div.loc[div["vendor_div_cash"].gt(0), ["instrument_id", "date", "vendor_div_cash"]]
    ex = ex_dividend_mismatch(panel, div) & panel["date"].gt(pd.Timestamp(base.params.DATA_CUTOFF))
    panel.loc[ex, "valid"] = (
        False  # not a tradable gap; the row is judged again when the issuer corrects the NAV
    )
    panel.to_parquet(s.path("derived") / "pricing" / "pricing_panel.parquet", index=False)
    info["ex_dividend_rows_left_out"] = [
        f"{r.instrument_id} {r.date:%Y-%m-%d}" for r in panel[ex].itertuples()
    ]
    basis = build_basis(s)
    info["panel_last"] = {
        m: str(d.date()) for m, d in panel[panel["valid"]].groupby("market")["date"].max().items()
    }
    info["basis_last"] = {
        u: str(d.date())
        for u, d in basis.dropna(subset=["mispr_bps"]).groupby("underlying")["date"].max().items()
    }
    flags = res["flags"]
    late = flags[
        flags["check_id"].eq("split_candidate") & flags["date"].gt(pd.Timestamp(base.params.DATA_CUTOFF))
    ]
    info["split_candidates"] = sorted(late["key"])  # an unexplained split makes the premium meaningless
    return info
