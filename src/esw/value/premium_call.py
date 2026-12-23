"""G1, the premium call: a gold or silver ETF is dearer than usual; how much of that is gone in 1, 3 and 5 trading days?

Source: the frozen points card of P17 (share of the gap that closes). It learns from all years since 2010, but gaps have
closed faster since 2021, so its answer was too low (said 1.5 points, was 2.5; F63). **Repair (D-072):** add the middle error of
the last 200 cases whose outcome was already known that evening. The number 200 was chosen on 2014 to 2023; 2024 to 2026 were
not used for it. A call: the premium is unusual for the fund and at least 1% above its usual level."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.value.metals import KEY

CALL_BPS = 100.0
LAST, LEAST = 200, 50  # known cases used for the repair; below LEAST the card is used as it is
SHARE_CAP = (0.0, 1.0)  # at most all of it
HORIZONS = (1, 3, 5)


def weighted_median(v: np.ndarray, w: np.ndarray) -> float:
    o = np.argsort(v, kind="stable")
    c = np.cumsum(w[o])
    return float(v[o][np.searchsorted(c, 0.5 * c[-1])])


def read_forecasts(runs: list[Path], horizons=HORIZONS) -> pd.DataFrame:
    """The stored forecasts of the change of an unusual premium (bps): the card, the simple method, and what happened."""
    parts = []
    for h in horizons:
        for r in runs:
            d = pd.read_parquet(
                r / "oof" / f"dprem_e_h{h}_IN_core.parquet", columns=[*KEY, "d", "q50_final", "q50_B-AR"]
            )
            parts.append(d.assign(horizon=h))
    return pd.concat(parts, ignore_index=True).rename(columns={"q50_final": "card", "q50_B-AR": "simple"})


def shares(f: pd.DataFrame, dev: pd.Series) -> pd.DataFrame:
    """Changes in bps -> share of the gap that goes (1 = all of it, below 0 = the gap grows)."""
    size, side = dev.abs(), np.sign(dev)
    return f.assign(
        size=size, **{f"{c}_share": -f[c] * side / size for c in ("d", "card", "simple") if c in f}
    )


def repaired(x: pd.DataFrame, days: pd.DatetimeIndex, h: int, last: int = LAST) -> np.ndarray:
    """Share that goes, for one horizon. `x`: date, size, card_share, d_share (missing while the outcome is not known).
    An outcome of day t counts from the evening of t+h on."""
    pos = days.searchsorted(x["date"].to_numpy())
    known = pos + h
    card, real, size = (x[c].to_numpy(float) for c in ("card_share", "d_share", "size"))
    miss, out = np.clip(real, -3, 3) - card, card.copy()
    order = np.argsort(known, kind="stable")
    order = order[np.isfinite(miss[order])]
    for t in np.unique(pos):
        j = order[: np.searchsorted(known[order], t, side="right")][-last:]
        if len(j) >= LEAST:
            i = pos == t
            out[i] = card[i] + weighted_median(miss[j], size[j])
    return np.clip(out, *SHARE_CAP)


def forecast(f: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    """Adds `said` (bps by which the premium falls towards usual). A longer horizon never says less than a shorter one."""
    parts = []
    for h, x in f.groupby("horizon"):
        x = x.sort_values(["date", "instrument_id"], ignore_index=True)
        parts.append(x.assign(said_share=repaired(x, days, h)))
    out = pd.concat(parts, ignore_index=True).sort_values([*KEY, "horizon"], ignore_index=True)
    out["said_share"] = out.groupby(KEY)["said_share"].cummax()
    out["fell"], out["said"] = out["d_share"] * out["size"], out["said_share"] * out["size"]
    out["card_said"], out["simple_said"] = out["card_share"] * out["size"], out["simple_share"] * out["size"]
    return out


def summary(x: pd.DataFrame, said: str | None = "said") -> pd.Series:
    """One line of the record. `x`: size, fell, event, date (and `said`)."""
    ev = x.groupby("event")["fell"].mean()
    r = {
        "cases": len(x), "events": len(ev), "dearer by": x["size"].mean(), "fell by": x["fell"].mean(),
        "came down": (x["fell"] > 0).mean(), "half gone": (x["fell"] >= 0.5 * x["size"]).mean(),
        "events that came down": int((ev > 0).sum()), "worst": x["fell"].min(),
    }  # fmt: skip
    if said:
        r |= {"said": x[said].mean(), "error": (x[said] - x["fell"]).abs().mean()}
    return pd.Series(r)
