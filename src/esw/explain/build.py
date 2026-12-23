"""P18: `esw explain dev`: every explanation of the development years -> `data/derived/explain/` and the report.

Reads the frozen forecasts of `esw models dev` and never changes a rule, a model or a level.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

from esw.config import Settings, get_settings
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.evaluation.splits import market_days
from esw.explain import analogues, forecasts, narratives, tags
from esw.explain.points import check_stored, family_points
from esw.explain.reasons import reasons, top_signals
from esw.models.inputs import signal_table
from esw.models.train import ID, read_configs

WORKERS = 5
INDICATORS = sorted({k for v in tags.EVIDENCE.values() for k in v} | {"f2_so_chg20_z", "f4_volume_z"})
BRK_YEARS = {"US": [(2010, 2011, 2012, 2013), (2014, 2015, 2016), (2017, 2018, 2019)],
             "IN": [(2014, 2015, 2016, 2017), (2018, 2019, 2020), (2021, 2022, 2023)]}  # fmt: skip


def _limit() -> None:
    global _LIMIT
    _LIMIT = threadpool_limits(2)


def folder(settings: Settings) -> Path:
    d = settings.path("derived") / "explain"
    d.mkdir(parents=True, exist_ok=True)
    return d


def fund_names(settings: Settings) -> pd.Series:
    ref = settings.path("reference")
    i = pd.read_csv(ref / "instruments_in.csv").set_index("instrument_id")["nse_symbol_current"]
    u = pd.read_csv(ref / "instruments_us.csv").set_index("instrument_id")
    return pd.concat([i, u["ticker"] if "ticker" in u else u.index.to_series().str.split(":").str[1]])


def dev_incidents(settings: Settings) -> pd.DataFrame:
    """Reviewed incidents used for checking, that began in the development years of their market."""
    c = pd.read_csv(settings.path("reference") / "incidents.csv")
    end = {m: dev_end(m, settings) for m in ("US", "IN")}
    dev = pd.to_datetime(c["approx_onset"]) <= c["market"].map(end)
    return c[dev & c["include_in_validation"].eq("y")].reset_index(drop=True)


def evidence(market: str, settings: Settings) -> pd.DataFrame:
    """Indicators, rarity per cause and tag for every fund and day of the development years."""
    s = signal_table(market, settings)
    d = s[["instrument_id", "date", "x_side", "x_abs_dev", *[k for k in INDICATORS if k in s]]].copy()
    for k in INDICATORS:
        d[k] = d.get(k)
    group = pd.concat(
        [pd.read_csv(settings.path("reference") / f"instruments_{m}.csv").set_index("instrument_id")["group"] for m in ("us", "in")]
    )  # fmt: skip
    d["group"] = d["instrument_id"].map(group)
    r = tags.rarity(d)
    out = pd.concat([d, r, tags.pick(r)], axis=1).assign(z_tag=tags.largest_z(d))
    assert_no_lockbox(out, settings)
    return out


def _points_job(name: str, stored: Path, years) -> pd.DataFrame:
    return family_points(name, stored, get_settings(), years)


def _narrative_job(names: pd.Series) -> pd.DataFrame:
    s = get_settings()
    w = pd.read_parquet(
        s.path("derived") / "waterfall" / "waterfall_daily.parquet",
        filters=[("date", "<=", dev_end("IN", s))],
    )
    return narratives.narratives(w, names)


def _gold_job() -> pd.DataFrame:
    from esw.explain.money import gold_days
    from esw.trading.gold_switch import load_market

    return gold_days(load_market("gold"))


def _dear_job() -> pd.DataFrame:
    from esw.explain.money import dear_days
    from esw.trading.dear_etf import CONTRACTS, fund_days

    return dear_days({k: fund_days(k, ("IN_GOLD", "IN_SILVER")) for k in CONTRACTS})


def _explain_job(
    name: str, c: dict, pts: pd.DataFrame, ev: pd.DataFrame, lib: pd.DataFrame, stored: Path
) -> pd.DataFrame:
    s = get_settings()
    m, kind = c["market"], c["target"]
    d = pts.reset_index(drop=True)
    if kind in ("rev", "y"):
        cols = ["x_side", "x_abs_dev", *tags.FAMILIES, "tag", "tag_rarity", "second"]
        d = d.merge(ev[[*ID, *cols]], on=ID, how="left", validate="1:1")
        d["gap_bps"] = d["x_side"] * d["x_abs_dev"]
    d = d.join(reasons(d, c))
    if any(k.startswith("tree_") for k in d):
        d = d.join(top_signals(d, "tree_").add_prefix("top_tree_"))
    if kind not in ("rev", "y"):
        return d
    o = pd.read_parquet(stored / "oof" / f"{kind}_h5_{m}_{c['pool']}.parquet")
    d = d.merge(o[[*ID, "y", "p_B3"]].rename(columns={"p_B3": "p_simple"}), on=ID, how="left", validate="1:1")
    d["day"] = market_days(m, s).searchsorted(d["date"])
    names = fund_names(s)
    if kind == "rev":
        return forecasts.explain_rev(d, names, m)
    if m != "IN":
        d["p_simple"] = float("nan")
    d["points_tag"] = tags.points_tag(d.filter(like="pts_"))
    sig = analogues.smooth(ev[[*ID, "group", *tags.FAMILIES]])
    q = d[ID].merge(sig, on=ID, how="left").assign(side=d["x_side"].fillna(0))
    q[tags.FAMILIES] = q[tags.FAMILIES].fillna(0)
    d = d.join(analogues.closest(q, lib))
    v, by = s.params_v2, lib.set_index("incident_id")
    return forecasts.explain_brk(d, names, (v.THR_WATCH[m][5], v.THR_HIGH[m][5]), by["name"], by["onset"])


def _stored_points(name: str, stored: Path, settings: Settings) -> pd.DataFrame:
    """Points of an earlier build, accepted only if they still give the frozen forecasts."""
    p = pd.read_parquet(folder(settings) / f"points_{name}.parquet")
    check_stored(p, read_configs(settings)[name], stored)
    return p


def run(settings: Settings | None, stored: Path, reuse_points: bool = False) -> dict:
    """All tables; daily ones are also written to `data/derived/explain/`. `reuse_points`: skip the refit of the cards
    (several minutes) and take the points of the last build."""
    settings = settings or get_settings()
    out, conf = folder(settings), read_configs(settings)
    jobs = [
        (n, y) for n, c in conf.items() for y in (BRK_YEARS[c["market"]] if c["target"] == "y" else [None])
    ]
    jobs.sort(key=lambda j: (j[1] is None, conf[j[0]]["market"] != "US"))  # the big ones first
    with ProcessPoolExecutor(WORKERS, initializer=_limit) as pool:
        if reuse_points:
            points = [(n, pool.submit(_stored_points, n, stored, settings)) for n in conf]
        else:
            points = [(n, pool.submit(_points_job, n, stored, y)) for n, y in jobs]
        ev = {m: pool.submit(evidence, m, settings) for m in ("US", "IN")}
        gold, dear = pool.submit(_gold_job), pool.submit(_dear_job)
        story = pool.submit(_narrative_job, fund_names(settings))
        ev = {m: f.result() for m, f in ev.items()}
        inc, days = dev_incidents(settings), {m: market_days(m, settings) for m in ("US", "IN")}
        lib = analogues.library(ev, inc, days)
        parts: dict[str, list] = {}
        for n, f in points:
            parts.setdefault(n, []).append(f.result())
        whole = {n: pd.concat(v, ignore_index=True) for n, v in parts.items()}
        for n, t in whole.items():
            t.to_parquet(out / f"points_{n}.parquet", index=False)
        done = {
            n: pool.submit(_explain_job, n, c, whole[n], ev[c["market"]], lib, stored)
            for n, c in conf.items()
        }
        tab = {n: f.result() for n, f in done.items()}
        tab |= {"gold": gold.result(), "dear": dear.result(), "waterfall": story.result()}
    for n, t in tab.items():
        t.to_parquet(out / f"{n}.parquet", index=False)
    for m, t in ev.items():
        t.to_parquet(out / f"evidence_{m}.parquet", index=False)
    lib.to_parquet(out / "incident_library_dev.parquet", index=False)
    return tab | {"evidence": ev, "library": lib, "incidents": inc, "days": days}
