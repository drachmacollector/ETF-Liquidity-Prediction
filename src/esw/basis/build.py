"""P13 T13.2: basis tables from the curated store -> `data/derived/basis/basis_daily.parquet`.

| underlying | spot | futures | funding |
|---|---|---|---|
| mcx_gold, mcx_silver | MCX polled spot at 15:30 IST | MCX contracts (GOLD 1 kg, SILVER 30 kg), evening settlement | 91-day T-bill |
| nymex_wti, nymex_natgas | EIA Cushing / Henry Hub spot | EIA contracts 1 and 2 (to Apr 2024) | US 3-month T-bill |

`clock_gap_h`: hours between the spot and the futures price. MCX gold settles about 8 hours after the spot poll, so a
single day's mispricing contains that evening's gold move; `mispr_med5` (5-day median) damps it.
"""

from __future__ import annotations

import pandas as pd

from esw.basis.core import basis_table, near_next
from esw.config import Settings, get_settings
from esw.pricing.band import baseline_scale
from esw.pricing.layer1 import daily_spot

MCX = {"mcx_gold": ("gold", "GOLD"), "mcx_silver": ("silver", "SILVER")}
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


def build_basis(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    p, v2 = settings.params, settings.params_v2
    allser = _cur(settings, "series_daily")
    ser = lambda sid: allser[allser["series_id"].eq(sid)].set_index("date")["value"].sort_index()  # noqa: E731
    out = []
    fut = _cur(settings, "futures_daily")
    cal = _cur(settings, "calendar")
    days = pd.DatetimeIndex(cal[cal["market"].eq("XNSE") & cal["is_trading"]]["date"])
    spot = daily_spot(_cur(settings, "in_spot_polls"))
    spot = spot[~spot["stale"]]  # frozen polls are not prices of the day (D-045)
    for name, (metal, symbol) in MCX.items():
        f = fut[fut["symbol"].eq(symbol)] if fut is not None else pd.DataFrame()
        if f.empty:
            continue
        c = near_next(f, days, v2.ROLL_DAYS)
        c["S"] = (
            spot[spot["metal"].eq(metal)].set_index("date")["domestic_spot_inr"].reindex(c["date"]).values
        )
        c["r"] = _asof(ser("in_tbill91"), pd.DatetimeIndex(c["date"])).values
        out.append(basis_table(c, v2.EXPIRY_EXCL_DAYS).assign(underlying=name, clock_gap_h=8.0))
    exp = pd.read_csv(settings.path("reference") / "expiry_calendar.csv", parse_dates=["expiry_date"])
    for name, (s, prefix, root) in EIA.items():
        c = _eia_curve(ser, exp, prefix, root)
        c["S"] = ser(s).reindex(c["date"]).values
        c["r"] = _asof(ser("ust3m"), pd.DatetimeIndex(c["date"])).values
        out.append(basis_table(c, v2.EXPIRY_EXCL_DAYS).assign(underlying=name, clock_gap_h=0.0))
    tabs = []
    for b in out:
        b["mispr_med5"] = b["mispr_bps"].rolling(5, min_periods=3).median()
        for col, tag in (("mispr_bps", "mispr"), ("carry_spr", "carry")):
            z = baseline_scale(
                b[col],
                b[col].notna() & ~b["expiry_excluded"],
                p.BASE_WIN,
                p.BASE_MIN,
                p.SCALE_WIN,
                p.SCALE_MIN,
                p.SCALE_FLOOR_BPS if tag == "mispr" else 0.05,
            )
            b[f"{tag}_b"], b[f"{tag}_s"], b[f"{tag}_z"] = z["b_bps"], z["s_bps"], z["z"]
        tabs.append(b)
    df = pd.concat(tabs, ignore_index=True).drop(columns=["rank"], errors="ignore")
    path = settings.path("derived") / "basis" / "basis_daily.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    return df
