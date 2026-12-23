"""P11 T11.1: the only place labels meet features.

`build(market, period)` joins `features_<market>` with `daily_labels` on (instrument_id, date), keeps rows
with `y` defined and not `confirmed_locked`, and attaches the next onset in the label window, `group`,
`asset_class`, `month` and the instrument trading-day position `pos` (for alert chains and lead times).

Lockbox discipline (CLAUDE.md, Spec §4.22): four splits.

| split | rows |
|---|---|
| `US_dev` | US, date ≤ DEV_END (2019-12-31) |
| `US_lockbox` | US, date ≥ LOCKBOX_START (2020-01-01) |
| `IN_dev` | India, date ≤ INDIA_DEV_END (2023-12-31) |
| `IN_lockbox` | India, date ≥ INDIA_LOCKBOX_START (2024-01-01) |

`period="dev"` (the default) returns the development rows of the market and additionally drops rows whose label
window [t+1, t+H+PERSIST_MIN+GAP_BRIDGE] reaches past the market's development end, so no development row depends
on lockbox data. `period="lockbox"` and `period="all"` need `frozen=True` (after MI-11 only).

**India is open to `IN_OPEN_END`: 30 June 2025 with MI-11 (D-063), 16 November 2026 with the user's go-ahead for part 2 (D-066).** No setting and no flag of this package gets past
that day: `frozen=True` on a table with a later Indian row raises, and so does a development end after it. The held-out years
are opened by `esw.evaluation.held_out`, which works on a copy of the data that ends there.

`market="ALL"` pools both markets. Cross-market rule: each market keeps its own development end, so an Indian
fold of 2020-2023 trains on US rows up to 2019 only.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings

MARKETS = ("US", "IN")
PERIODS = ("dev", "lockbox", "all")


IN_OPEN_END = pd.Timestamp(
    "2026-11-16"
)  # part 1 to 2025-06-30 (D-063), part 2 to the end of the data (D-066)


class LockboxError(RuntimeError):
    """Raised when lockbox data are requested, or present, without the frozen flag."""


def assert_opened(df: pd.DataFrame) -> None:
    """No Indian row after the last day the user has opened, whatever the flags say."""
    late = df["instrument_id"].astype("string").str.startswith("IN:").fillna(False) & (
        df["date"] > IN_OPEN_END
    )
    if late.any():
        raise LockboxError(
            f"{int(late.sum())} Indian rows after {IN_OPEN_END:%Y-%m-%d}: closed (D-063, D-066)"
        )


def dev_end(market: str, settings: Settings | None = None) -> pd.Timestamp:
    """Last date of a market that may be read freely: the development end, or the last opened day of a capped store."""
    s = settings or get_settings()
    end = pd.Timestamp({"US": s.params.DEV_END, "IN": s.params_v2.INDIA_DEV_END}[market])
    if market == "IN" and end > IN_OPEN_END:
        raise LockboxError(f"India is closed after {IN_OPEN_END:%Y-%m-%d} (D-063)")
    return end


def lockbox_start(market: str, settings: Settings | None = None) -> pd.Timestamp:
    s = settings or get_settings()
    return pd.Timestamp({"US": s.params.LOCKBOX_START, "IN": s.params_v2.INDIA_LOCKBOX_START}[market])


def split_of(df: pd.DataFrame, settings: Settings | None = None) -> pd.Series:
    """Split of each row, from `instrument_id` (prefix `US:` or `IN:`) and `date`. Rows that cannot be
    assigned (unknown market, missing date) raise, so that they never pass a guard."""
    settings = settings or get_settings()
    market = df["instrument_id"].astype("string").str.split(":").str[0]
    out = pd.Series(None, index=df.index, dtype="object")
    for m in MARKETS:
        out[(market == m).fillna(False) & (df["date"] <= dev_end(m, settings))] = f"{m}_dev"
        out[(market == m).fillna(False) & (df["date"] >= lockbox_start(m, settings))] = f"{m}_lockbox"
    if out.isna().any():
        bad = df.loc[out.isna(), ["instrument_id", "date"]].iloc[0].tolist()
        raise LockboxError(f"{int(out.isna().sum())} rows belong to no split, e.g. {bad}")
    return out


def assert_no_lockbox(df: pd.DataFrame, settings: Settings | None = None, frozen: bool = False) -> None:
    """Cross-market rule (§4.22): before MI-11 every row, pooled or not, must be a development row."""
    if not len(df):
        return
    if frozen:
        assert_opened(df)
        return
    n = split_of(df, settings).value_counts()
    n = n[n.index.str.endswith("lockbox")]
    if len(n):
        raise LockboxError(f"lockbox rows present without frozen=True: {n.to_dict()}")


def select_period(
    df: pd.DataFrame,
    positions: pd.DataFrame,
    period: str,
    lookahead: int,
    settings: Settings | None = None,
    frozen: bool = False,
) -> pd.DataFrame:
    """Rows of `df` (any mix of markets) in `period`, purged for development.

    `df` needs `instrument_id`, `date`, `pos`; `positions` holds the same columns for every trading day of each
    instrument. A development row at position p is kept only if p + `lookahead` is still a development day of
    its own market."""
    settings = settings or get_settings()
    if period not in PERIODS:
        raise ValueError(f"period must be one of {PERIODS}")
    if period != "dev" and not frozen:
        raise LockboxError(f"period {period} needs frozen=True (after MI-11 only)")
    if period != "dev":
        assert_opened(df)
        assert_opened(positions)
    if period == "all":
        return df
    split = split_of(df, settings)
    df = df[split.str.endswith(period)]
    if period == "dev":
        days = positions[split_of(positions, settings).str.endswith("dev")]
        last_pos = days.groupby("instrument_id")["pos"].max()
        df = df[df["pos"] <= df["instrument_id"].map(last_pos) - lookahead]
    return df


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
    lookahead: int | None = None,
) -> pd.DataFrame:
    """`market`: US, IN or ALL (pooled). `lookahead` overrides the purge window in trading days for targets
    that look further than the onset label (e.g. ENTRY_LAG + HOLD_MAX for trade outcomes)."""
    settings = settings or get_settings()
    s = settings.params
    if market not in (*MARKETS, "ALL"):
        raise ValueError(f"unknown market {market}")
    if period != "dev" and not frozen:
        raise LockboxError(f"{market}/{period} data need frozen=True (after MI-11 only)")
    if market == "ALL":
        parts = [
            build(m, period, label_variant, settings, frozen, target, lookahead).assign(market=m)
            for m in MARKETS
        ]
        out = pd.concat(parts, ignore_index=True)
        return out.sort_values(["date", "instrument_id"]).reset_index(drop=True)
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
    window = s.HORIZON + look if lookahead is None else lookahead
    df = select_period(df, lab[["instrument_id", "date", "pos"]], period, window, settings, frozen)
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
    """US development rows only (P11). For India or pooled data use `assert_no_lockbox`."""
    s = (settings or get_settings()).params
    if len(df) and (
        df["date"].max() > pd.Timestamp(s.DEV_END) or not df["instrument_id"].str.startswith("US:").all()
    ):
        raise LockboxError("lockbox or Indian rows present in a development run")
