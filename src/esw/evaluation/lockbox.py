"""P19 T19.1: `esw evaluate lockbox --frozen --market US|IN`: the frozen system on the held-out years, once per opening.

Order of work, all with the settings of a capped copy (`esw.evaluation.held_out`):

1. **Forecasts.** Per test year the simple methods of P16 and the cards of Part B are refitted on all earlier rows of the
   market, exactly as on the development years (`esw.models.train.family_oof`, frozen), and predict that year.
2. **Money rules** of B2 to B4 (`esw.evaluation.lockbox_money`).
3. **Explanations** (`esw.evaluation.lockbox_explain`).
4. **Verdicts and robustness** (`esw.evaluation.verdicts`), computed only from what steps 1 to 3 have stored.

Nothing is chosen here. The penalty of B3, the best simple method per question and the alert levels come from the frozen
development runs. Steps can be repeated from the stored forecasts; a refit after the opening needs a logged reason.

`rehearse` runs the same code on development years: `dev` on the normal store must repeat the known figures, and the
`rehearsal_*` openings of `held_out` test the capped copy.
"""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

from esw.config import Settings, get_settings, use_settings
from esw.evaluation import splits, tasks
from esw.evaluation.baselines_run_v2 import QCOLS, run_task, run_trades
from esw.models import inputs
from esw.models.train import (
    ID,
    KEEP,
    CardShares,
    add_simple,
    family_oof,
    order_horizons,
    read_configs,
)

BASELINE_RUN = (
    "20261222-165043_baselines_dev_v2"  # A5: simple methods, their settings, the best one per question
)
MODELS_RUN = "20261222-193050_models_dev"  # B1: cards and alert levels
WORKERS = 4  # two threads each; 16 GB of memory
TRADES = {
    "IN": ("ETF against future", "pair of ETFs", "futures mispricing", "buyer waits"),
    "US": ("ETF against future", "buyer waits"),
}


def start_worker(settings: Settings) -> None:
    """Worker processes read the same capped copy as the parent, also through `get_settings`."""
    global _LIMIT
    use_settings(settings)
    _LIMIT = threadpool_limits(2)


def frozen_penalties(settings: Settings) -> dict[str, float]:
    p = settings.path("runs") / BASELINE_RUN / "tasks.json"
    return {i["task"]: i["b3_C"] for i in json.loads(p.read_text(encoding="utf-8")) if "b3_C" in i}


def questions(market: str, settings: Settings) -> list[tasks.Task]:
    return [t for t in tasks.all_tasks(settings) if t.market == market and t.usable]


def file_name(key: str) -> str:
    return key.replace("|", "_") + ".parquet"


# ---------------------------------------------------------------- one family of cards
def _extras(t: tasks.Task, settings: Settings) -> pd.DataFrame:
    """What the slices of the report need and the stored forecasts of P17 did not hold."""
    d = tasks.load(t, settings)
    return d[[*ID, *[c for c in ("dev_bps", "z") if c in d]]]


def family(name: str, c: dict, settings: Settings, run_dir: Path) -> dict:
    """Forecasts of one card for all horizons beside those of the simple methods; also the forecast change in bps."""
    oof, info = family_oof(c, settings)
    oof = {h: o.assign(p_final=o["p_card"]) for h, o in oof.items()}  # no trees were adopted (B1)
    oof, changed = order_horizons(oof, "p_final")
    base = run_dir / "baselines"
    for h, o in oof.items():
        t = tasks.Task(c["target"], h, c["market"], c["pool"])
        o = add_simple(o, t.key, base).merge(_extras(t, settings), on=ID, how="left", validate="1:1")
        o.to_parquet(run_dir / "oof" / file_name(t.key), index=False)
    if c.get("change"):
        for h in settings.params_v2.HORIZONS:
            change_forecast(c, h, settings, run_dir)
    cards = pd.concat({y: k.table() for y, k in info["cards"].items()}, names=["year"]).reset_index(level=0)
    return {
        "cards": cards.assign(family=name),
        "info": {"family": name, "order_fixed": changed, "rows": {h: len(o) for h, o in oof.items()}},
    }


def change_forecast(c: dict, h: int, settings: Settings, run_dir: Path) -> None:
    """10, 50 and 90% points of the change (H-DPREM), year by year as in `esw.models.train.run_changes`."""
    t = tasks.Task("dprem_e", h, c["market"], c["pool"])
    d, days, parts = inputs.load(t, settings), splits.market_days(c["market"], settings), []
    for f in splits.folds_for(c["market"], "dev", settings):
        tr, te = splits.split(d, f, settings, days, t.lookahead(settings))
        if len(tr) and len(te):
            q = CardShares(c, h).fit(tr).predict(te)
            o = te[[*KEEP, "d"]].assign(fold=f.year, role=f.role)
            parts.append(o.assign(**{f"{k}_final": q[:, j] for j, k in enumerate(QCOLS)}))
    o = add_simple(pd.concat(parts, ignore_index=True), t.key, run_dir / "baselines")
    o.to_parquet(run_dir / "oof" / file_name(t.key), index=False)


def robust_configs(configs: dict, market: str) -> dict:
    """A7: the same card on the premium without the clock effect. Its rows and gaps are those of `rev_adj`."""
    name = f"rev_{market}_core"
    return {f"rev_adj_{market}_core": {k: v for k, v in configs[name].items() if k not in ("trees", "change")} | {"target": "rev_adj"}}  # fmt: skip


# ---------------------------------------------------------------- the run
def forecasts(market: str, settings: Settings, run_dir: Path, trades: bool = True) -> dict:
    """Step 1. Writes `baselines/`, `oof/`, `cards.csv` and `trades_p16.csv`."""
    base = run_dir / "baselines" / "oof"
    base.mkdir(parents=True, exist_ok=True)
    (run_dir / "oof").mkdir(exist_ok=True)
    penalty = frozen_penalties(settings)
    configs = {n: c for n, c in read_configs(settings).items() if c["market"] == market}
    configs |= robust_configs(configs, market)
    todo = questions(market, settings)
    with ProcessPoolExecutor(WORKERS, initializer=start_worker, initargs=(settings,)) as pool:
        done = [pool.submit(run_task, t, settings, base, penalty.get(t.key)) for t in todo]
        book = [pool.submit(run_trades, market, f, settings) for f in TRADES[market]] if trades else []
        res = [f.result() for f in done]
        cards = [pool.submit(family, n, c, settings, run_dir) for n, c in configs.items()]
        cards = [f.result() for f in cards]
        book = [f.result() for f in book]
    out = {
        "baseline_scores": pd.concat([r["scores"] for r in res], ignore_index=True),
        "cards": pd.concat([c["cards"] for c in cards], ignore_index=True),
    }
    if book:
        out["trades_p16"] = pd.concat([b[0] for b in book], ignore_index=True)
        pd.concat([b[1] for b in book], ignore_index=True).to_parquet(
            run_dir / "trade_book.parquet", index=False
        )
    for k, x in out.items():
        x.round(5).to_csv(run_dir / f"{k}.csv", index=False)
    info = {"tasks": [r["info"] for r in res], "families": [c["info"] for c in cards]}
    (run_dir / "forecasts.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    return out


def run(name: str, market: str, settings: Settings, run_dir: Path, us_run: Path | None = None) -> dict:
    """All steps. `name`: an opening of `held_out`, or `dev`. `us_run`: folder of the US run, for the incident list."""
    from esw.evaluation import added_rules, lockbox_explain, lockbox_money, verdicts

    forecasts(market, settings, run_dir)
    if market == "IN":
        lockbox_money.run(settings, run_dir, splits.first_test_day(market, settings))
        end = pd.Timestamp(
            settings.params.DATA_CUTOFF
        )  # the added rules count from part 2 on; in a rehearsal its last year
        since = added_rules.PART_2 if end > added_rules.PART_2 else pd.Timestamp(f"{end.year}-01-01")
        if name != "dev":
            added_rules.run(settings, run_dir, since)
    lockbox_explain.run(market, settings, run_dir, us_run)
    return verdicts.run(market, settings, run_dir, name)


__all__ = ["BASELINE_RUN", "MODELS_RUN", "forecasts", "get_settings", "questions", "run", "start_worker"]
