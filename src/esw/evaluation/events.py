"""P11 T11.3 event-level metrics.

Input frame: scored rows of one evaluation period with `instrument_id, date, pos, y, onset_episode_id,
days_to_onset` (from `esw.evaluation.dataset`) and a probability column.

* Alert chain: consecutive scored trading days (consecutive `pos`) of one instrument with p ≥ thr.
* Event recall: share of onsets with at least one scored row in [onset − H, onset − 1] for which some
  such row has p ≥ thr. Onsets without any scored pre-onset row cannot be warned and are not counted.
* Lead time: onset − first alert day in that window (trading days).
* False alert chains: chains containing no row with y = 1, per eligible instrument-month (WATCH) or
  instrument-quarter (HIGH). The alert budget counts alert days per eligible instrument-period (D-026;
  the rows scored are by construction outside episodes and their cool-down).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def chains(df: pd.DataFrame, p: np.ndarray, thr: float) -> pd.DataFrame:
    d = df[["instrument_id", "date", "pos", "y", "onset_episode_id"]].assign(p=np.asarray(p, float))
    d = d.sort_values(["instrument_id", "pos"])
    a = d[d["p"] >= thr]
    if a.empty:
        return pd.DataFrame(
            columns=[
                "chain",
                "instrument_id",
                "start_date",
                "start_pos",
                "end_pos",
                "n",
                "has_pos",
                "episode_id",
            ]
        )
    new = (a["instrument_id"] != a["instrument_id"].shift()) | (a["pos"] != a["pos"].shift() + 1)
    a = a.assign(chain=new.cumsum())
    g = a.groupby("chain")
    out = g.agg(
        instrument_id=("instrument_id", "first"),
        start_date=("date", "first"),
        start_pos=("pos", "first"),
        end_pos=("pos", "last"),
        n=("pos", "size"),
        has_pos=("y", "max"),
    )
    out["episode_id"] = g["onset_episode_id"].agg(lambda s: s.dropna().iloc[0] if s.notna().any() else None)
    return out.reset_index()


def _units(df: pd.DataFrame, per: str) -> int:
    key = df["date"].dt.to_period("Q" if per == "quarter" else "M")
    return int(pd.MultiIndex.from_arrays([df["instrument_id"], key]).nunique())


def n_chains(df: pd.DataFrame, p, thr: float) -> int:
    """Number of alert chains (same definition as `chains`), vectorised."""
    order = np.lexsort((df["pos"].to_numpy(), df["instrument_id"].to_numpy()))
    inst = df["instrument_id"].to_numpy()[order]
    pos = df["pos"].to_numpy()[order]
    a = np.asarray(p, float)[order] >= thr
    cont = np.r_[False, (inst[1:] == inst[:-1]) & (pos[1:] == pos[:-1] + 1)]
    prev = np.r_[False, a[:-1]]
    return int(np.sum(a & ~(prev & cont)))


def chains_per_unit(df: pd.DataFrame, p, thr: float, per: str = "quarter") -> float:
    return n_chains(df, p, thr) / max(_units(df, per), 1)


def false_alert_rate(df: pd.DataFrame, p, thr: float, per: str = "month") -> float:
    c = chains(df, p, thr)
    return float((c["has_pos"] == 0).sum()) / max(_units(df, per), 1)


def alerts_per_week(df: pd.DataFrame, p, thr: float) -> float:
    weeks = max((df["date"].max() - df["date"].min()).days / 7.0, 1.0)
    return len(chains(df, p, thr)) / weeks


def onset_table(df: pd.DataFrame, p, thr: float) -> pd.DataFrame:
    """One row per warnable onset: warned flag and lead time (trading days)."""
    d = df[df["onset_episode_id"].notna()].assign(
        p=np.asarray(p, float)[df["onset_episode_id"].notna().to_numpy()]
    )
    if d.empty:
        return pd.DataFrame(columns=["episode_id", "warned", "lead", "month"])
    al = d[d["p"] >= thr]
    lead = al.groupby("onset_episode_id")["days_to_onset"].max()
    first = d.groupby("onset_episode_id").agg(month=("date", "max"))
    first["month"] = first["month"].dt.to_period("M").astype(str)
    first["warned"] = first.index.isin(lead.index)
    first["lead"] = lead.reindex(first.index)
    return first.reset_index().rename(columns={"onset_episode_id": "episode_id"})


def event_recall(df: pd.DataFrame, p, thr: float) -> float:
    t = onset_table(df, p, thr)
    return float(t["warned"].mean()) if len(t) else float("nan")


def lead_time(df: pd.DataFrame, p, thr: float) -> float:
    """Median lead time (trading days) over warned onsets."""
    t = onset_table(df, p, thr)
    return float(t.loc[t["warned"], "lead"].median()) if t["warned"].any() else float("nan")


def alert_days_per_unit(df: pd.DataFrame, p, thr: float, per: str = "quarter") -> float:
    return float(np.sum(np.asarray(p, float) >= thr)) / max(_units(df, per), 1)


def threshold_for_budget(df: pd.DataFrame, p, budget: float, per: str, grid: int = 400) -> float:
    """Smallest threshold whose alert days per eligible instrument-period stay within the budget
    (Spec §4.13: "≤ 1 HIGH alert per eligible ETF-quarter"; an alert is a scored day at or above the
    threshold, D-026). Counting days rather than chains stops a constant always-on alert from passing as
    a single chain."""
    p = np.asarray(p, float)
    units = max(_units(df, per), 1)
    cands = np.unique(np.r_[np.quantile(p, np.linspace(0.5, 1.0, grid)), np.unique(p)[-grid:]])
    for thr in cands:
        if np.sum(p >= thr) / units <= budget:
            return float(thr)
    return float(np.nextafter(p.max(), np.inf))


def trigger_lead(
    df: pd.DataFrame, p, thr: float, triggers: pd.DataFrame, positions: pd.DataFrame, lead_window: int
) -> dict:
    """Share of secondary triggers (in the scored period) preceded by an alert in
    [trigger − LEAD_WINDOW, trigger − 1], and the median lead of warned triggers."""
    d = df[["instrument_id", "pos"]].assign(p=np.asarray(p, float))
    al = d[d["p"] >= thr]
    lo, hi = df["date"].min(), df["date"].max()
    t = triggers[
        triggers["trigger_date"].between(lo, hi)
        & triggers["instrument_id"].isin(df["instrument_id"].unique())
    ]
    t = t.merge(
        positions, left_on=["instrument_id", "trigger_date"], right_on=["instrument_id", "date"], how="inner"
    )
    if t.empty:
        return {"n": 0, "warned_share": float("nan"), "median_lead": float("nan")}
    leads = []
    for r in t.itertuples(index=False):
        a = al[(al["instrument_id"] == r.instrument_id) & al["pos"].between(r.pos - lead_window, r.pos - 1)]
        leads.append(float(r.pos - a["pos"].min()) if len(a) else np.nan)
    leads = np.array(leads)
    w = np.isfinite(leads)
    return {
        "n": len(t),
        "warned_share": float(w.mean()),
        "median_lead": float(np.median(leads[w])) if w.any() else float("nan"),
    }
