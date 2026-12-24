"""Relearning the card (T25.3), always tested on a stretch of time that was left out: one storm, or one calm stretch.

| name | what it is |
|---|---|
| `card again` | recipe of the frozen card unchanged (all Indian ETFs), but with 2024 to 2026 among its lessons |
| `metals apart` | the same recipe learned on gold funds only and on silver funds only |
| `size and age` | plain table per metal: how near the breakdown limit, for how many days already |
| `correction` | the plain correction of `esw.screen.correct`, on the frozen card's levels, with the same lessons |

Left out are the stretch itself and ten trading days on both sides."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.screen import correct
from esw.screen.cases import KNOWN_AFTER
from esw.value.metals import KEY

STRETCHES = {
    "2024": ("2024-01-01", "2024-12-31"), "January to September 2025": ("2025-01-01", "2025-09-30"), "October 2025": ("2025-10-01", "2025-10-31"),
    "November and December 2025": ("2025-11-01", "2025-12-31"), "January and February 2026": ("2026-01-01", "2026-02-28"), "March to November 2026": ("2026-03-01", "2026-11-16"),
}  # fmt: skip
SIZE = [0.25, 0.5, 0.75, 1.0]
AGE = [1, 5]
SMOOTH = 20


def outside(date: pd.Series, a: str, b: str, days: pd.DatetimeIndex, later: int = KNOWN_AFTER) -> np.ndarray:
    """`later`: trading days left out after the stretch."""
    i, k = days.searchsorted(date), KNOWN_AFTER
    return (i < days.searchsorted(pd.Timestamp(a)) - k) | (i >= days.searchsorted(pd.Timestamp(b), side="right") + later)  # fmt: skip


def lessons(s: Settings) -> dict[int, pd.DataFrame]:
    """All rows with outcome and signals per horizon, all Indian ETFs, as for the frozen card."""
    from esw.evaluation import tasks
    from esw.models import inputs

    return {h: inputs.load(tasks.Task("y", h, "IN", "all"), s).assign(horizon=h) for h in s.params_v2.HORIZONS}  # fmt: skip


def size_age(past: pd.DataFrame, x: pd.DataFrame) -> np.ndarray:
    cell = lambda d: np.searchsorted(SIZE, d["x_dist"], side="right") * 10 + np.searchsorted(AGE, d["x_age"], side="right")  # noqa: E731  # fmt: skip
    g = past.groupby(cell(past))["y"].agg(["sum", "size"])
    p = (g["sum"] + SMOOTH * past["y"].mean()) / (g["size"] + SMOOTH)
    return pd.Series(cell(x)).map(p).fillna(past["y"].mean()).to_numpy(float)


def left_out(s: Settings, cases: pd.DataFrame, days: pd.DatetimeIndex, rule: correct.Rule, y: str = "y") -> pd.DataFrame:  # fmt: skip
    """Every case since 2024 with the chance of each method, learned without the stretch the case lies in."""
    from esw.models.train import _stack, make_card, read_configs

    c, rows, out = read_configs(s)["y_IN_all"], lessons(s), []
    sig = list(c["card"]["signals"])
    for name, (a, b) in STRETCHES.items():
        x = cases[cases["date"].between(a, b)]
        x = x.merge(rows[5].drop(columns=[k for k in rows[5] if k in x and k not in KEY]), on=KEY, how="left", validate="1:1")  # fmt: skip
        tr = {h: d[outside(d["date"], a, b, days)] for h, d in rows.items()}
        new = x[[*KEY]].assign(stretch=name)
        new["card again"] = make_card(c).fit(_stack(list(tr.values()), sig)).predict(x.assign(horizon=5))
        for m in ("gold", "silver"):
            i, g = (x["metal"] == m).to_numpy(), f"IN_{m.upper()}"
            own = {h: d[d["group"].eq(g)] for h, d in tr.items()}
            new.loc[i, "metals apart"] = make_card(c).fit(_stack(list(own.values()), sig)).predict(x[i].assign(horizon=5))  # fmt: skip
            new.loc[i, "size and age"] = size_age(own[5], x[i])
        past = correct.window(cases[outside(cases["date"], a, b, days)], cases["date"].max(), rule)
        new["correction"] = correct.apply(x, correct.table(past, rule, y), rule)
        out.append(new)
    return cases.merge(pd.concat(out, ignore_index=True), on=KEY, validate="1:1")
