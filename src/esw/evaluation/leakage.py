"""P11 T11.5 (Spec §7 leakage control 4): before any fit, every feature's single-feature average precision
against y on the training rows is checked; AP > 0.9 or perfect separation raises LeakageError."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.evaluation.metrics import pr_auc

AP_MAX = 0.9
MIN_POS = 20


class LeakageError(RuntimeError):
    pass


def check(train: pd.DataFrame, features: list[str], y: str = "y") -> pd.DataFrame:
    rows = []
    yy = train[y].to_numpy(float)
    for f in features:
        x = pd.to_numeric(train[f], errors="coerce").to_numpy(float)
        ok = np.isfinite(x)
        yo = yy[ok]
        if yo.sum() < MIN_POS or yo.sum() == len(yo):
            rows.append({"feature": f, "ap": np.nan, "separates": False})
            continue
        xo = x[ok]
        ap = max(pr_auc(yo, xo), pr_auc(yo, -xo))
        pos, neg = xo[yo == 1], xo[yo == 0]
        sep = bool(pos.min() > neg.max() or pos.max() < neg.min())
        rows.append({"feature": f, "ap": ap, "separates": sep})
    rep = pd.DataFrame(rows, columns=["feature", "ap", "separates"])
    bad = rep[(rep["ap"] > AP_MAX) | rep["separates"]]
    if len(bad):
        raise LeakageError(
            f"implausibly predictive single features (possible leakage): {bad['feature'].tolist()}"
        )
    return rep
