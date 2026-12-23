"""P18: do the cause tags and the closest incidents agree with the incident list (H-EXPL)?"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import binom

from esw.explain import analogues, tags


def incident_tags(
    d: dict[str, pd.DataFrame], incidents: pd.DataFrame, days: dict, window: str
) -> pd.DataFrame:
    """One row per incident: the listed cause and the tag of each rule over the incident's window.
    `d`: market -> rows with indicators, rarities, `z_tag` (largest swing) and `points_tag`."""
    lib = analogues.library(d, incidents, days, window)
    extra = []
    for inc in incidents.itertuples(index=False):
        w = analogues.incident_window(d[inc.market], inc, days[inc.market], window)
        if w.empty:
            continue

        def most(c, w=w):
            x = w[c].dropna()
            x = x[x.ne(tags.NONE)]
            return x.mode().iloc[0] if len(x) else tags.NONE

        extra.append({"incident_id": inc.incident_id, "points_rule": most("points_tag"), "largest_swing_rule": most("z_tag")})  # fmt: skip
    return lib.merge(pd.DataFrame(extra), on="incident_id")


def agreement(cause: pd.Series, tag: pd.Series) -> dict:
    """Share of agreement against always naming the most common listed cause (one-sided binomial test)."""
    n, hits = len(cause), int((cause.to_numpy() == tag.to_numpy()).sum())
    common = cause.value_counts().iloc[0] / n
    return {"incidents": n, "agree": hits, "share": hits / n, "always the most common": common,
            "chance of this by luck": float(binom.sf(hits - 1, n, common))}  # fmt: skip


def need(n: int, p0: float) -> int:
    """Smallest number of agreements with a one-sided p below 0.05."""
    return next((k for k in range(n + 1) if binom.sf(k - 1, n, p0) < 0.05), n + 1)


def analogue_agreement(lib: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Each incident against the incidents known before it began: is the listed cause the same? Compared with picking one
    of them at random."""
    rows = []
    for i in lib.index:
        q = lib.loc[[i]]
        past = lib[lib["known"].lt(q["onset"].iloc[0])]
        if past.empty:
            continue
        dist = analogues.distances(
            q[tags.FAMILIES].to_numpy(float), q["direction"].to_numpy(float), q["group"].map(analogues.KIND).to_numpy(), past
        )[0]  # fmt: skip
        k = past.iloc[int(np.argmin(dist))]
        rows.append(
            {"incident": q["name"].iloc[0], "cause": q["cause"].iloc[0], "closest": k["name"], "its cause": k["cause"],
             "distance": float(dist.min()), "choices": len(past), "by luck": past["cause"].eq(q["cause"].iloc[0]).mean()}
        )  # fmt: skip
    t = pd.DataFrame(rows)
    return t, {
        "compared": len(t),
        "same cause": int((t["cause"] == t["its cause"]).sum()),
        "expected by luck": t["by luck"].sum(),
    }
