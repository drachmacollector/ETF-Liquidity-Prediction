"""P14 T14.3: breakdown target that also counts creation and trading stops (Spec §4.17.4, pitch P02).

`y_comp_h` = 1 if a price onset falls in [t+1, t+h] or a constraint event of the fund takes effect in that window.
Reported beside `y_h`, never instead of it. Rows that are not eligible for `y_h` are null. When `y_h` is null only
because later prices are missing, an event still gives 1 (a trading halt causes exactly such gaps).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def event_days(events: pd.DataFrame, days: pd.DatetimeIndex) -> np.ndarray:
    """True on the first trading day at or after each event's effective date."""
    out = np.zeros(len(days), bool)
    pos = days.searchsorted(pd.DatetimeIndex(events["trigger_date"]), side="left")
    inside = (pos < len(days)) & (pd.DatetimeIndex(events["trigger_date"]) >= days[0])
    out[pos[inside]] = True
    return out


def composite_targets(labels: pd.DataFrame, events: pd.DataFrame, horizons=(1, 3, 5)) -> pd.DataFrame:
    """`labels`: instrument_id, date, eligible, y_h*. `events`: instrument_id, trigger_date. Index of `labels`."""
    by = dict(tuple(events.groupby("instrument_id")))
    frames = []
    for iid, g in labels.groupby("instrument_id", sort=False):
        g = g.sort_values("date")
        n = len(g)
        ev = event_days(by[iid], pd.DatetimeIndex(g["date"])) if iid in by else np.zeros(n, bool)
        cum = np.concatenate([[0], np.cumsum(ev.astype(int))])
        eligible = g["eligible"].to_numpy(bool)
        out = {}
        for h in horizons:
            end = np.minimum(np.arange(n) + h + 1, n)
            hit = cum[end] - cum[np.minimum(np.arange(n) + 1, n)] > 0
            out[f"y_comp_h{h}"] = np.where(eligible & hit, 1.0, g[f"y_h{h}"].to_numpy(float))
        frames.append(pd.DataFrame(out, index=g.index))
    return pd.concat(frames).reindex(labels.index)
