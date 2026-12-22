"""Pure basis maths (System Specification §4.16). No file access; `esw.basis.build` feeds it real data.

F* = S x (1 + r x d/365);  mispricing = (F - F*) / S;  implied rate = (F/S - 1) x 365/d;
carry spread = implied rate - r (> 0: futures rich; < 0: futures cheap, i.e. the metal is scarce).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def near_next(fut: pd.DataFrame, trading_days: pd.DatetimeIndex, roll_days: int) -> pd.DataFrame:
    """One row per date with the near and next contract.

    `fut`: contract_id, date, expiry, settle (one underlying, one contract size). The near contract is the
    nearest one with more than `roll_days` trading days left; the next is the one after it.
    """
    days = pd.DatetimeIndex(trading_days).sort_values()
    f = fut.dropna(subset=["settle"]).copy()
    # trading days strictly after `date`, up to and including the expiry
    f["tdays_left"] = days.searchsorted(f["expiry"], side="right") - days.searchsorted(
        f["date"], side="right"
    )
    f = f[f["tdays_left"] > roll_days].sort_values(["date", "expiry"])
    f["rank"] = f.groupby("date").cumcount()
    cols = ["contract_id", "expiry", "settle", "tdays_left"]
    a = f[f["rank"] == 0].set_index("date")[cols].add_suffix("_1")
    b = f[f["rank"] == 1].set_index("date")[cols].add_suffix("_2")
    out = a.join(b, how="left").reset_index()
    out["rolled"] = out["contract_id_1"].ne(out["contract_id_1"].shift()) & out.index.to_series().gt(0)
    return out.rename(columns={"settle_1": "F1", "settle_2": "F2", "expiry_1": "T1", "expiry_2": "T2"})


def _run_length(flag: pd.Series) -> pd.Series:
    f = flag.fillna(False).astype(bool)
    return f.astype(int).groupby((~f).cumsum()).cumsum()


def basis_table(curve: pd.DataFrame, expiry_excl_days: int = 2) -> pd.DataFrame:
    """`curve`: date, S, F1, T1, optional F2, T2, r (percent p.a.), tdays_left_1 -> all §4.16 quantities."""
    d = curve.sort_values("date").reset_index(drop=True).copy()
    for c in ("F2", "tdays_left_1"):
        if c not in d:
            d[c] = np.nan
    if "T2" not in d:
        d["T2"] = pd.NaT
    d1 = (d["T1"] - d["date"]).dt.days.astype(float)
    d1 = d1.where(d1 > 0)
    gap = (pd.to_datetime(d["T2"]) - d["T1"]).dt.days.astype(float)
    gap = gap.where(gap > 0)
    r = d["r"] / 100.0
    s = d["S"].where(d["S"] > 0)
    d["d1"] = d1
    d["basis_pct"] = 100 * (d["F1"] - s) / s
    d["fair"] = s * (1 + r * d1 / 365)
    d["mispr_bps"] = 1e4 * (d["F1"] - d["fair"]) / s
    d["impl_rate"] = 100 * (d["F1"] / s - 1) * 365 / d1
    d["carry_spr"] = d["impl_rate"] - d["r"]
    d["slope"] = 100 * (d["F2"] / d["F1"].where(d["F1"] > 0) - 1) * 365 / gap
    known = s.notna() & d["F1"].notna()
    d["backw"] = ((d["F1"] < s) | (d["F2"] < d["F1"])).where(known)
    d["backw_run"] = _run_length(d["backw"].eq(True)).where(known)
    d["expiry_excluded"] = d["tdays_left_1"].le(expiry_excl_days)
    return d
