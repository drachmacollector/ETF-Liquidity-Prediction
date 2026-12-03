"""P11 T11.3 business-value metric: premium cost avoided at HIGH alerts.

For every HIGH alert chain followed by an episode onset (the chain contains a row with y = 1 linked to
episode e): value = sign × (prem on the chain's first day − prem on the reference day), where the
reference day is e's end day or the alert day + 10 trading days, whichever is sooner, and sign = +1 for
PREMIUM episodes (a buyer deferring the purchase) and −1 for DISCOUNT episodes (a seller deferring the
sale). Also expressed in rupees per ₹1 crore deferred (bps × 1,000). Implemented literally as written in
P11 T11.3 (see OQ-26 on its interpretation).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.evaluation.events import chains

RUPEES_PER_CRORE_PER_BP = 1e7 / 1e4


def premium_cost_avoided(
    df: pd.DataFrame, p, thr: float, episodes: pd.DataFrame, prem_by_pos: pd.DataFrame
) -> pd.DataFrame:
    """prem_by_pos: instrument_id, pos, date, prem_bps for every row of the instrument (not only scored)."""
    c = chains(df, p, thr)
    c = c[(c["has_pos"] == 1) & c["episode_id"].notna()]
    if c.empty:
        return pd.DataFrame(columns=["episode_id", "value_bps"])
    pp = prem_by_pos.set_index(["instrument_id", "date"])["pos"]
    prem = prem_by_pos.set_index(["instrument_id", "pos"])["prem_bps"]
    ep = episodes.set_index("episode_id")
    rows = []
    for r in c.itertuples(index=False):
        e = ep.loc[r.episode_id]
        end_pos = pp.get((r.instrument_id, e["end"]), np.nan)
        ref = np.nanmin([end_pos, r.start_pos + 10])
        a = prem.get((r.instrument_id, r.start_pos), np.nan)
        b = prem.get((r.instrument_id, int(ref)), np.nan)
        sign = 1.0 if e["direction"] == "PREMIUM" else -1.0
        rows.append({"episode_id": r.episode_id, "start_date": r.start_date, "value_bps": sign * (a - b)})
    out = pd.DataFrame(rows)
    out["rupees_per_crore"] = out["value_bps"] * RUPEES_PER_CRORE_PER_BP
    return out
