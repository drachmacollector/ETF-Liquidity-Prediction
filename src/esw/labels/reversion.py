"""P14 T14.1-T14.2: elevated state, reversion and change targets (Spec §4.17.1-§4.17.3, §4.18).

Generic over the gap series: ETF premium (`prem_bps`), Layer 1 (`lp_bps_med5`) or the basis mispricing
(`mispr_bps`), each with its own baseline, scale and band. The caller supplies `b`, `s` and the band
(backward-looking, `esw.pricing.band`); this module never computes them and never imports pricing or
feature code.

Inputs are arrays of ONE instrument with one row per trading day: a missing observation is a row with
`valid = False` (or a NaN value), never an absent row, because t+k is counted in rows. `panel_targets`
applies the functions per instrument and can check the rows against a trading calendar.

Null rules (every target is a float array; NaN = null):
* `rev_h`, `rev_full_h`: null unless E = 1 at t. 1 as soon as one valid row in [t+1, t+h] qualifies, even if
  another row of the window is missing or lies beyond the end of the data. 0 only if all h rows are valid and
  none qualifies. Null otherwise.
* `dprem_h`: null unless t is scorable and row t+h is valid; rows in between do not matter.
* excluded rows (`exclude`, e.g. expiry days of a futures contract) are null at t and count as not valid
  inside other rows' windows.
* `segment` (optional, e.g. contract id): a window row in another segment than t counts as not valid, so a
  change is never measured across a contract roll.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd


def _lead(x: np.ndarray, k: int, fill) -> np.ndarray:
    """x at t+k (`fill` beyond the end)."""
    out = np.full(len(x), fill, dtype=x.dtype)
    if k < len(x):
        out[: len(x) - k] = x[k:]
    return out


def _bool(x, n: int, default: bool) -> np.ndarray:
    if x is None:
        return np.full(n, default)
    return np.asarray(pd.array(x, dtype="boolean").fillna(False), dtype=bool)


def scorable_rows(value, b, s, band_lo, band_hi, valid=None, exclude=None) -> np.ndarray:
    """True where the row is valid, not excluded, and baseline, scale and band are all defined."""
    value = np.asarray(value, float)
    n = len(value)
    ok = _bool(valid, n, True) & ~_bool(exclude, n, False) & np.isfinite(value)
    for x in (b, s, band_lo, band_hi):
        ok &= np.isfinite(np.asarray(x, float))
    return ok


def elevated_state(
    value, b, s, band_lo, band_hi, elev_z: float, elev_min_bps: float, valid=None, exclude=None
) -> pd.DataFrame:
    """§4.17.1. Columns: `scorable`, `dev_bps`, `z`, `excess_bps`, `E` (False on unscorable rows), `direction`
    (sign of dev where E, else 0) and `dir_conflict` (E rows whose band excess has the opposite sign to dev:
    possible after a level shift, because the band looks back further than the baseline)."""
    value, b, s, lo, hi = (np.asarray(x, float) for x in (value, b, s, band_lo, band_hi))
    ok = scorable_rows(value, b, s, lo, hi, valid, exclude)
    dev = np.where(ok, value - b, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(ok & (s > 0), dev / s, np.nan)
        excess = np.where(value > hi, value - hi, np.where(value < lo, value - lo, 0.0))
        excess = np.where(ok, excess, np.nan)
        e = ok & (np.abs(z) >= elev_z) & (excess != 0) & (np.abs(dev) >= elev_min_bps)
    direction = np.where(e, np.sign(np.nan_to_num(dev)), 0).astype(int)
    conflict = e & (np.sign(np.nan_to_num(excess)) != direction)
    return pd.DataFrame(
        {
            "scorable": ok,
            "dev_bps": dev,
            "z": z,
            "excess_bps": excess,
            "E": e,
            "direction": direction,
            "dir_conflict": conflict,
        }
    )


def _any_hit(qualifies, usable: list[np.ndarray], elevated: np.ndarray, horizons) -> dict[int, np.ndarray]:
    """qualifies(k) -> bool array for row t+k; usable[k-1] -> row t+k observed. Applies the null rule."""
    n = len(elevated)
    hit, complete = np.zeros(n, bool), np.ones(n, bool)
    out = {}
    for k in range(1, max(horizons) + 1):
        hit |= usable[k - 1] & qualifies(k)
        complete &= usable[k - 1]
        if k in horizons:
            y = np.full(n, np.nan)
            y[elevated & complete] = 0.0
            y[elevated & hit] = 1.0
            out[k] = y
    return out


def reversion_targets(
    value,
    b,
    band_lo,
    band_hi,
    elevated,
    scorable,
    horizons: Sequence[int],
    rev_frac: float,
    valid=None,
    exclude=None,
    segment=None,
    names: tuple[str, str, str] = ("rev", "rev_full", "dprem"),
) -> pd.DataFrame:
    """§4.17.2-§4.17.3 for one instrument: `rev_h*`, `rev_full_h*`, `dprem_h*`.

    `rev_h`: baseline frozen at t; a row t+k qualifies if sign(dev_t)·(value(t+k) − b_t) ≤ (1 − rev_frac)·|dev_t|
    (a sign flip through the baseline qualifies). `rev_full_h`: value(t+k) lies inside the band frozen at t.
    `names` renames the three families, e.g. ("bas_rev", "bas_rev_full", "dmispr") for §4.18."""
    value, b, lo, hi = (np.asarray(x, float) for x in (value, b, band_lo, band_hi))
    n = len(value)
    horizons = sorted(set(horizons))
    if not horizons or horizons[0] < 1:
        raise ValueError("horizons must be positive trading days")
    obs = _bool(valid, n, True) & ~_bool(exclude, n, False) & np.isfinite(value)
    e = _bool(elevated, n, False) & obs & np.isfinite(b)
    sc = _bool(scorable, n, False) & obs
    seg = np.zeros(n, int) if segment is None else pd.factorize(np.asarray(segment))[0]
    ks = range(1, horizons[-1] + 1)
    fut = [_lead(value, k, np.nan) for k in ks]
    usable = [_lead(obs, k, False) & (_lead(seg, k, -1) == seg) & (seg >= 0) for k in ks]
    dev = value - b
    sign, level = np.sign(dev), (1 - rev_frac) * np.abs(dev) + 1e-9  # exact halving counts despite rounding

    with np.errstate(invalid="ignore"):
        rev = _any_hit(lambda k: sign * (fut[k - 1] - b) <= level, usable, e, horizons)
        full = _any_hit(lambda k: (fut[k - 1] >= lo) & (fut[k - 1] <= hi), usable, e, horizons)
    out = {f"{names[0]}_h{h}": rev[h] for h in horizons}
    out |= {f"{names[1]}_h{h}": full[h] for h in horizons}
    for h in horizons:
        out[f"{names[2]}_h{h}"] = np.where(sc & usable[h - 1], fut[h - 1] - value, np.nan)
    return pd.DataFrame(out)


def panel_targets(
    df: pd.DataFrame,
    params_v2,
    value_col: str = "prem_bps",
    b_col: str = "b_bps",
    s_col: str = "s_bps",
    lo_col: str = "band_lo_bps",
    hi_col: str = "band_hi_bps",
    valid_col: str | None = "valid",
    exclude_col: str | None = None,
    segment_col: str | None = None,
    id_col: str = "instrument_id",
    names: tuple[str, str, str] = ("rev", "rev_full", "dprem"),
    calendar: pd.DatetimeIndex | None = None,
) -> pd.DataFrame:
    """Elevated state and targets for every instrument of a long panel; the result has the index of `df`.

    With `calendar` (trading days of the listing market) a missing or extra day inside an instrument's range
    raises, since it would silently shift t+k."""
    frames = []
    for iid, g in df.groupby(id_col, sort=False):
        g = g.sort_values("date")
        d = pd.DatetimeIndex(g["date"])
        if not d.is_unique:
            raise ValueError(f"{iid}: duplicate dates")
        if calendar is not None and not d.equals(calendar[(calendar >= d[0]) & (calendar <= d[-1])]):
            raise ValueError(f"{iid}: rows do not match the trading calendar")
        v, b, lo, hi = (g[c].to_numpy(float) for c in (value_col, b_col, lo_col, hi_col))
        valid = g[valid_col] if valid_col else None
        exclude = g[exclude_col] if exclude_col else None
        st = elevated_state(
            v, b, g[s_col].to_numpy(float), lo, hi, params_v2.ELEV_Z, params_v2.ELEV_MIN_BPS, valid, exclude
        )
        tg = reversion_targets(
            v,
            b,
            lo,
            hi,
            st["E"],
            st["scorable"],
            params_v2.HORIZONS,
            params_v2.REV_FRAC,
            valid,
            exclude,
            g[segment_col] if segment_col else None,
            names,
        )
        frames.append(pd.concat([st, tg], axis=1).set_axis(g.index))
    if not frames:
        return pd.DataFrame(index=df.index)
    return pd.concat(frames).reindex(df.index)
