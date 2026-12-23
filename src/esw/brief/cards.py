"""G6 for every fund and evening since 2024: points, chances, reasons, closest past case. Used by the brief and the dashboard.

The cards are the frozen ones of P17, each year fitted on the years before it, exactly as in the exam; a test compares the
chances with the stored exam forecasts. The exam leaves out evenings on which a breakdown turned out to be running. Nobody
knew that at the time, so here every evening gets a chance, and `running` says what could be seen: beyond the breakdown limit on
at least 3 of the last 4 days (Spec §4.12).

`table` is always `esw.models.inputs.signal_table` of a store, `store` the opened Indian store (`in_all`) for the fits."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.explain import analogues, forecasts, tags
from esw.explain.build import INDICATORS
from esw.explain.points import past_cases
from esw.explain.reasons import reasons
from esw.models.train import _stack, make_card, read_configs
from esw.value import market_alarm as ma
from esw.value.metals import KEY

HORIZONS = (1, 3, 5)
LEVELS = ("NORMAL", "WATCH", "HIGH")


def _points(card, x: pd.DataFrame) -> pd.DataFrame:
    """Total points, chance per horizon, value `v_` and points `pts_` of every signal of the card."""
    p = card.points(x)
    total = p.sum(axis=1)
    chance = {f"p_{h}": card.probability(total, h) for h in HORIZONS}
    return pd.concat([x[KEY], pd.DataFrame({"points": total} | chance, index=x.index), x[p.columns].add_prefix("v_"), p.add_prefix("pts_")], axis=1)  # fmt: skip


def running(x: pd.DataFrame, need: int = 3, of: int = 4) -> pd.Series:
    """Beyond the breakdown limit on `need` of the last `of` days, today included."""
    out = x["x_dist"].ge(1).astype(float).groupby(x["instrument_id"])
    return out.transform(lambda s: s.rolling(of, min_periods=need).sum()).ge(need)


def breakdown(table: pd.DataFrame, store: Settings, years) -> pd.DataFrame:
    """Chance that a lasting breakdown starts within 1, 3 and 5 days, level, points and reasons."""
    c, v2 = read_configs(store)["y_IN_all"], store.params_v2
    table = table.sort_values(KEY, ignore_index=True)
    ok = table["x_abs_dev"].notna() & table["x_dist"].notna()
    parts = []
    for y in years:
        x = table[ok & table["date"].dt.year.eq(y)]
        if len(x):
            parts.append(_points(ma.yearly_card(store, y), x))
    d = pd.concat(parts)
    d["gap_bps"] = table["x_side"] * table["x_abs_dev"]
    d["running"] = running(table[["instrument_id", "x_dist"]])
    d["dist"] = table["x_dist"]
    for h in HORIZONS:
        lev = forecasts.levels(d[f"p_{h}"].to_numpy(), v2.THR_WATCH["IN"][h], v2.THR_HIGH["IN"][h])
        d[f"level_{h}"] = np.array(LEVELS)[lev]
    d = d.reset_index(drop=True)
    return d.join(reasons(d, c))


def closing(table: pd.DataFrame, unusual: pd.DataFrame, store: Settings, years, days: pd.DatetimeIndex) -> pd.DataFrame:  # fmt: skip
    """Chance that half of an unusual gap closes, points, reasons and the closest past day. `unusual`: instrument_id, date,
    dev_bps of the evenings to explain. Past days count only if their outcome was known that evening."""
    from esw.evaluation import splits, tasks
    from esw.models import inputs

    c = read_configs(store)["rev_IN_core"]
    sig, own_days, parts = list(c["card"]["signals"]), splits.market_days("IN", store), []
    rows = {h: (tasks.Task("rev", h, "IN", "core"),) for h in store.params_v2.HORIZONS}
    rows = {h: (t, inputs.load(t, store).assign(horizon=h)) for h, (t,) in rows.items()}
    now = unusual[[*KEY, "dev_bps"]].merge(
        table.drop(columns="dev_bps", errors="ignore"), on=KEY, validate="1:1"
    )
    for y in years:
        x = now[now["date"].dt.year.eq(y)].reset_index(drop=True)
        if x.empty:
            continue
        f = ma.year_fold(y, own_days, store.params.EMBARGO)
        cut = {h: splits.split(d, f, store, own_days, t.lookahead(store)) for h, (t, d) in rows.items()}
        card = make_card(c).fit(_stack([tr for tr, _ in cut.values()], sig))
        tr, te = (z.assign(day=days.searchsorted(z["date"])) for z in cut[max(cut)])
        o = _points(card, x).assign(gap_bps=x["dev_bps"])
        parts.append(o.join(past_cases(card, tr, te, max(cut), x.assign(day=days.searchsorted(x["date"])))))
    d = pd.concat(parts, ignore_index=True)
    return d.join(reasons(d, c))


# ---------------------------------------------------------------- the closest known incident
def new_rarity(old: pd.DataFrame, table: pd.DataFrame, after: pd.Timestamp) -> pd.DataFrame:
    """How rare the evidence for each cause is on the evenings after `after`. `old`: the indicators of all earlier fund-days."""
    cols = [k for k in INDICATORS if k in table and k in old]
    new = table.loc[table["date"] > after, [*KEY, "x_side", *cols]]
    d = pd.concat([old[[*KEY, "x_side", *cols]].assign(new=False), new.assign(new=True)], ignore_index=True)
    for k in INDICATORS:
        d[k] = d.get(k)
    return pd.concat([d, tags.rarity(d)], axis=1)[d["new"].to_numpy()]


def incidents(evidence: pd.DataFrame, library: pd.DataFrame) -> pd.DataFrame:
    """Closest incident known on each evening. `evidence`: instrument_id, date, group, x_side and one rarity per cause."""
    e = evidence.sort_values(KEY, ignore_index=True)
    q = analogues.smooth(e[[*KEY, "group", *tags.FAMILIES]]).assign(side=e["x_side"].fillna(0))
    q[tags.FAMILIES] = q[tags.FAMILIES].fillna(0)
    out = q[KEY].join(analogues.closest(q, library)[["incident", "incident_distance"]])
    by = library.set_index("incident_id")
    return out.assign(incident_name=out["incident"].map(by["name"]), incident_start=out["incident"].map(by["onset"]))  # fmt: skip


def exam_outcomes(run: Path, name: str) -> pd.DataFrame:
    """Forecast and outcome of every fund-day of the development years and the exam: `date`, `p`, `y`."""
    d = pd.read_parquet(run / "joined" / "oof" / f"{name}.parquet", columns=[*KEY, "y", "p_card"])
    return d.rename(columns={"p_card": "p"}).dropna(subset=["y"]).sort_values("date", ignore_index=True)
