"""P19: every signal of the held-out years explained by the frozen code of P18, and the cause tags of the incidents that began in
these years (H-EXPL).

Records and past cases need the earlier years too: the points and forecasts of the development years are read from the
frozen runs and the new years are added behind them. The incident library holds the incidents of this market up to the
last opened day, those of the other market from the development years, and, for India, those the US run has stored.

Tables (`explain/` in the run folder, test years only): one per card, `gold`, `dear`, `waterfall`, `evidence`, `library`;
`incident_tags.csv` beside them.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from esw.config import Settings
from esw.evaluation import splits
from esw.explain import analogues, validate
from esw.explain.build import (
    _dear_job,
    _explain_job,
    _gold_job,
    _narrative_job,
    dev_incidents,
    evidence,
    fund_names,
)
from esw.explain.points import family_points
from esw.models.train import ID, read_configs

US_LIBRARY = "library_US.parquet"


def dev_store(settings: Settings) -> Path:
    """Explanations of the development years (`esw explain dev`), always in the normal store."""
    return settings.root / "data" / "derived" / "explain"


def joined_forecasts(conf: dict, settings: Settings, run_dir: Path, start: pd.Timestamp) -> Path:
    """Development forecasts of the frozen run before `start`, then those of this run -> a folder like a run folder."""
    from esw.evaluation.lockbox import MODELS_RUN

    out = run_dir / "joined"
    (out / "oof").mkdir(parents=True, exist_ok=True)
    for c in conf.values():
        f = f"{c['target']}_h5_{c['market']}_{c['pool']}.parquet"
        old = pd.read_parquet(settings.path("runs") / MODELS_RUN / "oof" / f)
        parts = [old[old["date"].lt(start)], pd.read_parquet(run_dir / "oof" / f)]
        parts = [p[[*ID, "y", "p_B3", "p_card"]] for p in parts if len(p)]
        pd.concat(parts, ignore_index=True).to_parquet(out / "oof" / f, index=False)
    return out


def all_points(name: str, settings: Settings, run_dir: Path, start: pd.Timestamp) -> pd.DataFrame:
    new = family_points(name, run_dir, settings)
    old = pd.read_parquet(dev_store(settings) / f"points_{name}.parquet")
    old = old[old["date"].lt(start)]
    return pd.concat([old, new], ignore_index=True) if len(old) else new


def incident_library(
    ev: pd.DataFrame, market: str, settings: Settings, days: pd.DatetimeIndex, us_run: Path | None
) -> pd.DataFrame:
    inc = dev_incidents(settings)
    own = analogues.library({market: ev}, inc[inc["market"].eq(market)], {market: days})
    dev = pd.read_parquet(dev_store(settings) / "incident_library_dev.parquet")
    parts = [own, dev[dev["market"].ne(market)]]
    if market == "IN" and us_run is not None:
        us = pd.read_parquet(us_run / "explain" / US_LIBRARY)
        parts.append(us[~us["incident_id"].isin(dev["incident_id"])])
    return pd.concat(parts, ignore_index=True)


def tag_check(
    ev: pd.DataFrame, y: pd.DataFrame, market: str, settings: Settings, days, start: pd.Timestamp
) -> pd.DataFrame:
    """One line per incident that began in the test years: listed cause and the cause each rule names."""
    inc = dev_incidents(settings)
    inc = inc[inc["market"].eq(market) & pd.to_datetime(inc["approx_onset"]).ge(start)]
    d = {market: ev.merge(y[[*ID, "points_tag"]], on=ID, how="left")}
    parts = []
    for window in ("start", "before"):
        w = [analogues.incident_window(ev, i, days, window) for i in inc.itertuples(index=False)]
        if any(len(x) for x in w):
            parts.append(validate.incident_tags(d, inc, {market: days}, window).assign(window=window))
    cols = [
        "incident_id",
        "name",
        "market",
        "cause",
        "tag",
        "second",
        "points_rule",
        "largest_swing_rule",
        "funds",
        "rows",
        "window",
    ]
    out = pd.concat(parts, ignore_index=True)[cols] if parts else pd.DataFrame(columns=cols)
    missing = inc[~inc["incident_id"].isin(out["incident_id"])]
    return pd.concat(
        [out, missing[["incident_id", "name", "market"]].assign(window="no fund data")], ignore_index=True
    )


def run(
    market: str, settings: Settings, run_dir: Path, us_run: Path | None = None
) -> dict[str, pd.DataFrame]:
    from esw.evaluation.lockbox import start_worker

    start, days = splits.first_test_day(market, settings), splits.market_days(market, settings)
    conf = {n: c for n, c in read_configs(settings).items() if c["market"] == market}
    out = run_dir / "explain"
    out.mkdir(exist_ok=True)
    stored = joined_forecasts(conf, settings, run_dir, start)
    with ProcessPoolExecutor(4, initializer=start_worker, initargs=(settings,)) as pool:
        points = {n: pool.submit(all_points, n, settings, run_dir, start) for n in conf}
        ev_job = pool.submit(evidence, market, settings)
        money = {}
        if market == "IN":
            money = {"gold": pool.submit(_gold_job), "dear": pool.submit(_dear_job),
                     "waterfall": pool.submit(_narrative_job, fund_names(settings))}  # fmt: skip
        ev = ev_job.result()
        lib = incident_library(ev, market, settings, days, us_run)
        done = {
            n: pool.submit(_explain_job, n, conf[n], f.result(), ev, lib, stored) for n, f in points.items()
        }
        tab = {n: f.result() for n, f in done.items()} | {n: f.result() for n, f in money.items()}
    tags = tag_check(ev, tab[f"y_{market}_all"], market, settings, days, start)
    tab = {n: t[t["date"].ge(start)].reset_index(drop=True) for n, t in (tab | {"evidence": ev}).items()}
    for n, t in tab.items():
        t.to_parquet(out / f"{n}.parquet", index=False)
    lib.to_parquet(out / f"library_{market}.parquet", index=False)
    tags.to_csv(run_dir / "incident_tags.csv", index=False)
    return tab | {"incident_tags": tags, "library": lib}
