"""P11 T11.1: the only place labels meet features.

`build(market, period)` joins `features_<market>` with `daily_labels` on (instrument_id, date), keeps rows
with `y` defined and not `confirmed_locked`, and attaches the next onset in the label window, `group`,
`asset_class`, `month` and the instrument trading-day position `pos` (for alert chains and lead times).

Lockbox discipline (CLAUDE.md, Spec §9): `period="dev"` (the default) returns US rows dated ≤ DEV_END and
additionally drops rows whose label window [t+1, t+H+PERSIST_MIN+GAP_BRIDGE] reaches past DEV_END, so no
development row depends on lockbox data. Other periods need `frozen=True` (P14/P15 only).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings


class LockboxError(RuntimeError):
    """Raised when lockbox or Indian data are requested without the frozen flag."""


def _labels_dir(settings: Settings, variant: str):
    base = settings.path("derived") / "labels"
    return base if variant == "default" else base / "variants" / variant


def _onset_links(lab: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """Per row: position in the instrument's trading days, and the next onset within [t+1, t+H]."""
    lab = lab.sort_values(["instrument_id", "date"]).reset_index(drop=True)
    lab["pos"] = lab.groupby("instrument_id").cumcount()
    ep = lab["episode_id"]
    first = ep.notna() & (ep != lab.groupby("instrument_id")["episode_id"].shift(1))
    lab["is_onset"] = first
    nxt_pos = pd.Series(np.where(first, lab["pos"], np.nan), index=lab.index)
    nxt_ep = pd.Series(np.where(first, ep, None), index=lab.index, dtype="object")
    g = lab["instrument_id"]
    # next onset strictly after t: back-fill within instrument from the following row
    nxt_pos = nxt_pos.groupby(g).shift(-1).groupby(g).bfill()
    nxt_ep = nxt_ep.groupby(g).shift(-1).groupby(g).bfill()
    d = nxt_pos - lab["pos"]
    within = d.between(1, horizon)
    lab["onset_episode_id"] = nxt_ep.where(within)
    lab["days_to_onset"] = d.where(within)
    return lab


def build(
    market: str = "US",
    period: str = "dev",
    label_variant: str = "default",
    settings: Settings | None = None,
    frozen: bool = False,
    target: str = "y",
) -> pd.DataFrame:
    settings = settings or get_settings()
    s = settings.params
    if (market != "US" or period != "dev") and not frozen:
        raise LockboxError(f"{market}/{period} data need frozen=True (lockbox or India evaluation only)")
    feats = pd.read_parquet(settings.path("derived") / "features" / f"features_{market.lower()}.parquet")
    lab = pd.read_parquet(_labels_dir(settings, label_variant) / "daily_labels.parquet")
    lab = lab[lab["instrument_id"].str.startswith(f"{market}:")]
    look = s.PERSIST_MIN + s.GAP_BRIDGE
    lab = _onset_links(lab, s.HORIZON)
    keep = [
        "instrument_id",
        "date",
        "pos",
        "y",
        "y_h1",
        "y_h3",
        "eligible",
        "onset_episode_id",
        "days_to_onset",
    ]
    lab = lab[keep]
    px = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["instrument_id", "date", "group", "lock_class", "prem_bps"],
    )
    df = feats.merge(lab, on=["instrument_id", "date"], how="inner").merge(
        px, on=["instrument_id", "date"], how="left"
    )
    df = df[df[target].notna() & (df["lock_class"] != "confirmed_locked")]
    dev_end = pd.Timestamp(s.DEV_END)
    if period == "dev":
        df = df[df["date"] <= dev_end]
        # purge rows whose label window reaches past DEV_END (their y may depend on lockbox data)
        last_pos = lab[lab["date"] <= dev_end].groupby("instrument_id")["pos"].max()
        lim = df["instrument_id"].map(last_pos) - (s.HORIZON + look)
        df = df[df["pos"] <= lim]
    elif period == "lockbox":
        df = df[df["date"] >= pd.Timestamp(s.LOCKBOX_START)]
    df = df.copy()
    df["y"] = df[target].astype(int)
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df.sort_values(["date", "instrument_id"]).reset_index(drop=True)


def onsets(market: str, settings: Settings | None = None, label_variant: str = "default") -> pd.DataFrame:
    """Episode onsets with the instrument trading-day position of the onset (for event metrics)."""
    settings = settings or get_settings()
    d = _labels_dir(settings, label_variant)
    eps = pd.read_parquet(d / "episodes.parquet")
    eps = eps[eps["market"] == market]
    return eps[["episode_id", "instrument_id", "group", "onset", "end", "direction", "timing_suspect"]].copy()


def assert_dev_only(df: pd.DataFrame, settings: Settings | None = None) -> None:
    s = (settings or get_settings()).params
    if len(df) and (
        df["date"].max() > pd.Timestamp(s.DEV_END) or not df["instrument_id"].str.startswith("US:").all()
    ):
        raise LockboxError("lockbox or Indian rows present in a development run")
