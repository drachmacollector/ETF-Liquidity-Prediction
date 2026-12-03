"""Per-instrument rolling helpers (all windows end at t inclusive; data already PIT-restricted)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def by(df: pd.DataFrame, col: str):
    return df.groupby("instrument_id", sort=False)[col]


def roll(df: pd.DataFrame, col: str | pd.Series, w: int, how: str, minp: int | None = None) -> pd.Series:
    s = df[col] if isinstance(col, str) else col
    g = s.groupby(df["instrument_id"], sort=False)
    r = g.rolling(w, min_periods=minp or max(2, w // 2))
    out = getattr(r, how)()
    return out.reset_index(level=0, drop=True).reindex(df.index)


def own_z(df: pd.DataFrame, s: pd.Series, w: int = 250, minp: int = 60) -> pd.Series:
    mu = roll(df, s, w, "mean", minp)
    sd = roll(df, s, w, "std", minp)
    return (s - mu) / sd.where(sd > 0)


def shift(df: pd.DataFrame, s: pd.Series, k: int = 1) -> pd.Series:
    return s.groupby(df["instrument_id"], sort=False).shift(k)


def prior_median(df: pd.DataFrame, s: pd.Series, w: int = 60, minp: int = 20) -> pd.Series:
    """Median over the w days before t (excluding t)."""
    return roll(df, shift(df, s, 1), w, "median", minp)


def days_since(df: pd.DataFrame, cond: pd.Series, cap: int = 250) -> pd.Series:
    out = np.full(len(df), np.nan)
    pos = 0
    for _, idx in df.groupby("instrument_id", sort=False).indices.items():
        c = cond.to_numpy()[idx]
        last = None
        for j, v in enumerate(c):
            if v:
                last = j
            out[idx[j]] = cap if last is None else min(j - last, cap)
        pos += len(idx)
    return pd.Series(out, index=df.index)


def run_length(df: pd.DataFrame, cond: pd.Series, cap: int = 20) -> pd.Series:
    out = np.zeros(len(df))
    for _, idx in df.groupby("instrument_id", sort=False).indices.items():
        c = cond.to_numpy()[idx]
        r = 0
        for j, v in enumerate(c):
            r = r + 1 if v else 0
            out[idx[j]] = min(r, cap)
    return pd.Series(out, index=df.index)


def roll_corr(df: pd.DataFrame, a: pd.Series, b: pd.Series, w: int, minp: int) -> pd.Series:
    x = pd.DataFrame({"a": a, "b": b, "id": df["instrument_id"]})
    out = pd.Series(np.nan, index=df.index)
    for _, g in x.groupby("id", sort=False):
        out.loc[g.index] = g["a"].rolling(w, min_periods=minp).corr(g["b"])
    return out
