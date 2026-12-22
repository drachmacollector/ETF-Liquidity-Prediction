"""P13 T13.2: basis tables from the curated store -> `data/derived/basis/basis_daily.parquet`.

| underlying | spot | futures | funding |
|---|---|---|---|
| mcx_gold, mcx_silver | MCX polled spot at 15:30 IST | MCX contracts (GOLD 1 kg, SILVER 30 kg), evening settlement | 91-day T-bill |
| comex_gold, comex_silver | London price implied by the GLD / SLV NAV (gold 15:00, silver 12:00 London) | front month (yfinance continuous), settlement 13:30 New York | US 3-month T-bill |
| nymex_wti, nymex_natgas | EIA Cushing / Henry Hub spot | EIA contracts 1 and 2 (to Apr 2024) | US 3-month T-bill |

`clock_gap_h`: hours between the spot and the futures price. MCX gold settles about 8 hours after the spot poll, so a
single day's mispricing contains that evening's gold move; `mispr_med5` (5-day median) damps it.

COMEX: only the front month exists for free, often days from expiry, so there is no term slope, a yearly rate from one
day is meaningless, and `backw` uses the 5-day median of F1 - S. `gap_in_us_bps` on MCX rows is `mispr_med5` of MCX
minus that of COMEX: the part of the Indian mispricing that is Indian (bps of price, not a yearly rate, D-047).
"""

from __future__ import annotations

import pandas as pd

from esw.basis.core import _run_length, basis_table, near_next
from esw.config import Settings, get_settings
from esw.pricing.band import gap_state
from esw.pricing.layer1 import daily_spot, fill_from_street

MCX = {"mcx_gold": ("gold", "GOLD"), "mcx_silver": ("silver", "SILVER")}
COMEX = {
    "comex_gold": ("gold_usd_navimpl", "gold_usd_fut", "GC", 3.5),
    "comex_silver": ("silver_usd_navimpl", "silver_usd_fut", "SI", 6.5),
}
EIA = {"nymex_wti": ("wti_spot", "wti_c", "CL"), "nymex_natgas": ("hh_spot", "hh_c", "NG")}


def _cur(settings: Settings, name: str) -> pd.DataFrame | None:
    p = settings.path("curated") / f"{name}.parquet"
    return pd.read_parquet(p) if p.exists() else None


def _asof(s: pd.Series, idx: pd.DatetimeIndex) -> pd.Series:
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def _eia_curve(series, expiry: pd.DataFrame, prefix: str, root: str) -> pd.DataFrame:
    """EIA contract n on date t = the n-th contract that has not expired at t."""
    e = expiry[expiry["exchange"].eq("NYMEX") & expiry["symbol"].eq(root)]
    exp = pd.DatetimeIndex(sorted(e["expiry_date"]))
    d = pd.DataFrame({"F1": series(f"{prefix}1"), "F2": series(f"{prefix}2")}).dropna(subset=["F1"])
    d = d[(d.index >= exp[0]) & (d.index < exp[-2])]
    pos = exp.searchsorted(d.index, side="left")
    d["T1"], d["T2"] = exp[pos], exp[pos + 1]
    bd = pd.bdate_range(d.index[0], exp[-1])
    d["tdays_left_1"] = bd.searchsorted(d["T1"], side="right") - bd.searchsorted(d.index, side="right")
    d["contract_id_1"] = f"NYMEX:{root}:" + d["T1"].dt.strftime("%Y-%m-%d")
    return d.rename_axis("date").reset_index()


def _comex_front(series, expiry: pd.DataFrame, spot: str, front: str, root: str) -> pd.DataFrame:
    """Front month on date t = the nearest listed month that has not expired at t (serial months included)."""
    e = expiry[expiry["exchange"].eq("COMEX") & expiry["symbol"].eq(root)]
    exp = pd.DatetimeIndex(sorted(e["expiry_date"]))
    d = pd.DataFrame({"S": series(spot), "F1": series(front)}).dropna()
    d = d[(d.index >= exp[0]) & (d.index < exp[-1])]
    d["T1"] = exp[exp.searchsorted(d.index, side="left")]
    bd = pd.bdate_range(d.index[0], exp[-1])
    d["tdays_left_1"] = bd.searchsorted(d["T1"], side="right") - bd.searchsorted(d.index, side="right")
    d["contract_id_1"] = f"COMEX:{root}:" + d["T1"].dt.strftime("%Y-%m-%d")
    return d.rename_axis("date").reset_index()


def _drop_untraded(c: pd.DataFrame, fut: pd.DataFrame) -> pd.DataFrame:
    """A price of a day without trades can be days old (D-046): such prices are not used."""
    v = fut.set_index(["contract_id", "date"])["volume"]
    for k in ("1", "2"):
        ix = pd.MultiIndex.from_arrays([c[f"contract_id_{k}"], c["date"]])
        c[f"F{k}"] = c[f"F{k}"].where(~v.reindex(ix).eq(0).to_numpy())
    return c


def _known_at(date: pd.Series, underlying: str) -> pd.Series:
    """When the last input of the row is public (Spec §7): MCX settlement 00:30 IST the next day, COMEX with the fund
    NAVs at 20:00 New York. EIA rows carry the publication time of their own inputs (`_eia_known_at`)."""
    tz, h = {"mcx": ("Asia/Kolkata", 24.5), "com": ("America/New_York", 20)}[underlying[:3]]
    local = date + pd.Timedelta(days=int(h // 24), hours=h % 24)
    return local.dt.tz_localize(tz).dt.tz_convert("UTC").astype("datetime64[ns, UTC]")


def _eia_known_at(allser: pd.DataFrame, ids: list[str], dates: pd.Series) -> pd.Series:
    """The EIA publishes spot prices once a week, so a row can be known up to ten days after its date."""
    x = allser[allser["series_id"].isin(ids)].groupby("date")["known_at"].max()
    return x.reindex(pd.DatetimeIndex(dates)).astype("datetime64[ns, UTC]").set_axis(dates.index)


def build_basis(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    p, v2 = settings.params, settings.params_v2
    allser = _cur(settings, "series_daily")
    ser = lambda sid: allser[allser["series_id"].eq(sid)].set_index("date")["value"].sort_index()  # noqa: E731
    out = []
    fut = _cur(settings, "futures_daily")
    cal = _cur(settings, "calendar")
    days = pd.DatetimeIndex(cal[cal["market"].eq("XNSE") & cal["is_trading"]]["date"])
    spot = fill_from_street(daily_spot(_cur(settings, "in_spot_polls")), _cur(settings, "spot_street"))
    spot = spot[~spot["stale"]]  # frozen polls are not prices of the day (D-045)
    for name, (metal, symbol) in MCX.items():
        f = fut[fut["symbol"].eq(symbol)] if fut is not None else pd.DataFrame()
        if f.empty:
            continue
        c = _drop_untraded(near_next(f, days, v2.ROLL_DAYS), f)
        c["S"] = (
            spot[spot["metal"].eq(metal)].set_index("date")["domestic_spot_inr"].reindex(c["date"]).values
        )
        c["r"] = _asof(ser("in_tbill91"), pd.DatetimeIndex(c["date"])).values
        out.append(basis_table(c, v2.EXPIRY_EXCL_DAYS).assign(underlying=name, clock_gap_h=8.0))
    exp = pd.read_csv(settings.path("reference") / "expiry_calendar.csv", parse_dates=["expiry_date"])
    for name, (s, prefix, root) in EIA.items():
        c = _eia_curve(ser, exp, prefix, root)
        c["S"] = ser(s).reindex(c["date"]).values
        c["r"] = _asof(ser("ust3m"), pd.DatetimeIndex(c["date"]) - pd.Timedelta(days=1)).values
        b = basis_table(c, v2.EXPIRY_EXCL_DAYS)
        b["known_at"] = _eia_known_at(allser, [s, f"{prefix}1", f"{prefix}2"], b["date"])
        out.append(b.assign(underlying=name, clock_gap_h=0.0))
    for name, (s, front, root, gap_h) in COMEX.items():
        c = _comex_front(ser, exp, s, front, root)
        c["r"] = _asof(ser("ust3m"), pd.DatetimeIndex(c["date"]) - pd.Timedelta(days=1)).values
        b = basis_table(c, v2.EXPIRY_EXCL_DAYS)
        b["backw"] = (b["F1"] - b["S"]).rolling(5, min_periods=3).median().lt(0).astype(object)
        b["backw_run"] = _run_length(b["backw"]).astype(float)
        out.append(b.assign(underlying=name, clock_gap_h=gap_h))
    tabs = []
    for b in out:
        b["mispr_med5"] = b["mispr_bps"].rolling(5, min_periods=3).median()
        for col, tag in (("mispr_bps", "mispr"), ("carry_spr", "carry")):
            ok = b[col].notna() & ~b["expiry_excluded"]
            z = gap_state(b[col], ok, p, p.SCALE_FLOOR_BPS if tag == "mispr" else 0.05)
            for c in ("b", "s", "z", "lo", "hi"):
                b[f"{tag}_{c}"] = z[c]
        tabs.append(b)
    med = {b["underlying"].iloc[0]: b.set_index("date")["mispr_med5"] for b in tabs}
    for b in tabs:
        m = b["underlying"].iloc[0].partition("mcx_")[2]
        us = med[f"comex_{m}"] if m else None  # same date: COMEX settles while MCX is still open
        b["gap_in_us_bps"] = (
            b["mispr_med5"] - _asof(us, pd.DatetimeIndex(b["date"])).values if m else float("nan")
        )
        if "known_at" not in b:
            b["known_at"] = _known_at(b["date"], b["underlying"].iloc[0])
    df = pd.concat(tabs, ignore_index=True).drop(columns=["rank"], errors="ignore")
    path = settings.path("derived") / "basis" / "basis_daily.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    return df
