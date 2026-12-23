"""P18: what each signal contributed to every forecast of the development years, and the closest past days.

The cards are frozen (Part B). They are refitted year by year exactly as in `esw models dev`; the forecasts must equal the
stored ones, otherwise the build stops. No trees were adopted, so no output shows
them; their contributions are kept so that both can be compared: exact tree SHAP values from LightGBM, in points like the card.

Closest past days: distance = sum of the differences in points, signal by signal, under the card of that year. A past day
counts only if its outcome window had ended and it lies at least `GAP_DAYS` trading days back, so that it is another gap
and not yesterday's.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import assert_no_lockbox
from esw.evaluation.splits import market_days
from esw.models.scorecard import FACTOR
from esw.models.train import ID, KEEP, _stack, family_folds, make_card, make_trees, read_configs

GAP_DAYS = 20
NEAREST = 20
MIN_PAST = 30


def tree_points(trees, d: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """Contribution of every signal to the trees' forecast, in points (20 points double the odds)."""
    x = trees._x(d.assign(horizon=horizon))
    c = np.mean([m.predict(x, pred_contrib=True) for m in trees.models], axis=0)
    names = list(trees.features)
    return pd.DataFrame(c[:, : len(names)] * FACTOR, columns=names, index=d.index)


def nearest_days(now: np.ndarray, past: np.ndarray, ok: np.ndarray, n: int = NEAREST) -> np.ndarray:
    """Positions of the `n` closest rows of `past` for each row of `now` (-1 = none). `ok`: rows allowed, now x past."""
    out = np.full((len(now), n), -1)
    for i in range(len(now)):
        j = np.nonzero(ok[i])[0]
        if len(j) < MIN_PAST:
            continue
        dist = np.abs(past[j] - now[i]).sum(axis=1)
        out[i] = j[np.argsort(dist, kind="stable")[:n]]
    return out


def past_cases(
    card, tr: pd.DataFrame, te: pd.DataFrame, horizon: int, now: pd.DataFrame | None = None
) -> pd.DataFrame:
    """Closest earlier days for the rows of a test year: the closest one with its outcome, and how many of the closest
    `NEAREST` closed. Earlier days: training rows and rows of the same year whose window is over; same side of the gap. `now`: the rows to explain, if they
    are not `te` (days without an outcome yet)."""
    past = pd.concat([tr, te], ignore_index=True).drop_duplicates(ID).sort_values("date", ignore_index=True)
    te = te if now is None else now
    a, b = card.points(te).to_numpy(float), card.points(past).to_numpy(float)
    side_t, side_p = np.sign(te["dev_bps"].to_numpy(float)), np.sign(past["dev_bps"].to_numpy(float))
    back = te["day"].to_numpy()[:, None] - past["day"].to_numpy()[None, :]
    ok = (back >= max(GAP_DAYS, horizon + 1)) & (side_t[:, None] == side_p[None, :])
    j = nearest_days(a, b, ok)
    has, first = j[:, 0] >= 0, np.maximum(j[:, 0], 0)
    y = past["y"].to_numpy(float)
    out = {
        "case_fund": past["instrument_id"].to_numpy()[first], "case_date": past["date"].to_numpy()[first],
        "case_gap_bps": past["dev_bps"].to_numpy(float)[first], "case_closed": y[first],
        "similar_closed": y[np.maximum(j, 0)].sum(axis=1),
        "case_distance": np.abs(b[first] - a).sum(axis=1),
    }  # fmt: skip
    out = pd.DataFrame(out, index=te.index)
    out.loc[~has] = np.nan
    return out


def family_points(
    name: str, stored: Path, settings: Settings | None = None, years: tuple[int, ...] | None = None
) -> pd.DataFrame:
    """One row per fund and day with a forecast: values `v_`, points `pts_`, tree points `tree_`, closest past days.
    `years`: only these test years (every year has its own card, so parts can be built side by side)."""
    settings = settings or get_settings()
    c = read_configs(settings)[name]
    sig, parts = list(c["card"]["signals"]), []
    days = market_days(c["market"], settings)
    for year, hs in family_folds(c, settings).items():
        if years and year not in years:
            continue
        rows = [tr for _, tr, _ in hs.values()]
        card = make_card(c).fit(_stack(rows, sig))
        trees = make_trees(c, settings).fit(_stack(rows, c["trees"]["signals"])) if "trees" in c else None
        done: set = set()
        main = max(hs)
        for h in sorted(hs, reverse=True):  # the longest horizon first; the points are the same for all
            f, tr, te = hs[h]
            key = pd.MultiIndex.from_frame(te[ID])
            te = te[~key.isin(done)] if done else te
            done |= set(key)
            if te.empty:
                continue
            p = card.points(te)
            o = te[KEEP].assign(fold=year, role=f.role, points=p.sum(axis=1), from_horizon=h)
            if "dev_bps" in te:
                o["gap_bps"] = te["dev_bps"]
            o = pd.concat([o, te[p.columns].add_prefix("v_"), p.add_prefix("pts_")], axis=1)
            if trees is not None:
                o = pd.concat([o, tree_points(trees, te, h).add_prefix("tree_")], axis=1)
            for k in card.horizons:
                o[f"p_h{k}"] = card.probability(o["points"], k)
            if "rev" in c["target"]:
                at = [x.assign(day=days.searchsorted(x["date"])) for x in (*hs[main][1:], te)]
                o = o.join(past_cases(card, *at[:2], main, at[2]))
            parts.append(o)
    out = pd.concat(parts, ignore_index=True)
    assert_no_lockbox(out, settings)
    check_stored(out, c, stored)
    return out


def check_stored(o: pd.DataFrame, c: dict, stored: Path) -> None:
    """The refitted card must give the stored forecasts of the frozen run."""
    for h in (1, 3, 5):
        s = pd.read_parquet(
            stored / "oof" / f"{c['target']}_h{h}_{c['market']}_{c['pool']}.parquet", columns=[*ID, "p_card"]
        )
        s = s[s["date"].dt.year.isin(o["date"].dt.year.unique())]
        m = s.merge(o[[*ID, f"p_h{h}"]], on=ID, how="left", validate="1:1")
        worst = (m["p_card"] - m[f"p_h{h}"]).abs().max()
        if m[f"p_h{h}"].isna().any() or not worst < 1e-6:
            raise ValueError(
                f"{c['target']} {c['market']} h{h}: forecasts differ from the frozen run ({worst})"
            )


__all__ = [
    "GAP_DAYS",
    "NEAREST",
    "check_stored",
    "family_points",
    "nearest_days",
    "past_cases",
    "tree_points",
]
