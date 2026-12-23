"""P16 T16.5: every baseline on every v2 target and trade, development years only
-> `runs/<id>_baselines_dev_v2/` and `reports/evaluation/baselines_dev_v2.md`.

Walk-forward by calendar year (`splits.folds_for`): each test year is predicted by baselines fitted on earlier rows of
the same market whose outcome was complete before the year began. Intervals: calendar-month blocks, 95%.
"""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from esw.config import Settings, get_settings
from esw.evaluation import events, metrics, splits, tasks
from esw.evaluation.baselines import B3_FEATURES
from esw.evaluation.baselines_v2 import (
    CHANGE_MODELS,
    CLASSIFIERS,
    TRADE_RULES,
    BAr,
    BEdge,
    BPers,
    Constant,
    choose_c,
    make_classifier,
    rule_points,
)
from esw.evaluation.bootstrap import ci, mean_boot, ranking_boot
from esw.evaluation.dataset import LockboxError, assert_no_lockbox, dev_end
from esw.trading import backtest

WORKERS = 6  # the machine is shared
KEEP = ["instrument_id", "date", "pos", "month", "group", "tier", "asset_class", "fold", "role"]
QCOLS = ("q10", "q50", "q90")
LOWER_IS_BETTER = {"brier", "log_loss", "pinball"}
HEADLINE_HOLD, HEADLINE_LAG = 20, 1


# ---------------------------------------------------------------- forecasts
def out_of_fold(task: tasks.Task, settings: Settings, b3_c: float | None = None) -> tuple[pd.DataFrame, dict]:
    """Out-of-sample forecasts of all baselines for one task. `b3_c`: penalty of B3, fixed on the tuning years; needed on
    the held-out years, where nothing may be chosen."""
    d = tasks.load(task, settings)
    assert_no_lockbox(d, settings)
    days = splits.market_days(task.market, settings)
    window = task.lookahead(settings)
    parts = []
    for f in splits.folds_for(task.market, "dev", settings):
        tr, te = splits.split(d, f, settings, days, window)
        if len(tr) and len(te):
            parts.append((f, tr, te))
    feats = B3_FEATURES if task.source == "etf" else tasks.STATE_FEATURES
    info = {"folds": len(parts), "rows": int(len(d)), "last_date": str(d["date"].max().date())}
    if task.binary:
        tuning = [tr for f, tr, _ in parts if f.role == "tuning" and tr["y"].nunique() > 1]
        if b3_c is None and any(f.role == splits.HELD_OUT for f, _, _ in parts):
            raise ValueError(f"{task.key}: B3 needs its frozen penalty on held-out years")
        info["b3_C"] = C = choose_c(tuning, feats) if b3_c is None else b3_c
    out = []
    for f, tr, te in parts:
        o = te.assign(fold=f.year, role=f.role)
        if task.binary:
            o = o[KEEP + ["y"] + [c for c in ("onset_episode_id", "days_to_onset") if c in te]].copy()
            o["score"] = rule_points(te)["score"]
            for n in CLASSIFIERS:
                m = make_classifier(n, feats, C, task.closing) if tr["y"].nunique() > 1 else Constant()
                o[f"p_{n}"] = m.fit(tr).predict(te)
        else:
            o = o[[*KEEP, "d"]].copy()
            for m in (BPers(), BAr()):
                q = m.fit(tr).predict(te)
                for j, c in enumerate(QCOLS):
                    o[f"{c}_{m.name}"] = q[:, j]
        out.append(o)
    return pd.concat(out, ignore_index=True), info


def score_classifiers(o: pd.DataFrame, settings: Settings, models=CLASSIFIERS) -> pd.DataFrame:
    s = settings.params
    y, month = o["y"].to_numpy(float), o["month"]
    rows, reps = [], {}
    for n in models:
        p = o[f"p_{n}"].to_numpy(float)
        ap, auc = ranking_boot(y, p, month, s.BOOT_N, s.SEED)
        q = np.clip(p, metrics.EPS, 1 - metrics.EPS)
        loss = mean_boot(
            np.c_[(p - y) ** 2, -(y * np.log(q) + (1 - y) * np.log(1 - q))], month, s.BOOT_N, s.SEED
        )
        reps[n] = {"pr_auc": ap, "roc_auc": auc, "brier": loss[:, 0], "log_loss": loss[:, 1]}
        two = 0 < y.sum() < len(y)
        value = {
            "pr_auc": metrics.pr_auc(y, p) if y.sum() else np.nan, "roc_auc": metrics.roc_auc(y, p),
            "brier": metrics.brier(y, p), "log_loss": metrics.log_loss(y, p),
        }  # fmt: skip
        rows += [(n, k, v, *ci(reps[n][k])) for k, v in value.items()]
        rows += [
            (n, "ece", metrics.ece(y, p), np.nan, np.nan),
            (n, "cal_slope", _slope(y, p) if two else np.nan, np.nan, np.nan),
        ]
    for n in models:
        if n != "B1":  # paired comparison with "the gap is already big"
            diff = reps[n]["roc_auc"] - reps["B1"]["roc_auc"]
            rows.append((n, "roc_auc_minus_B1", float(np.nanmean(diff)), *ci(diff)))
    return pd.DataFrame(rows, columns=["model", "metric", "value", "low", "high"])


def _slope(y, p) -> float:
    if np.std(p) < 1e-9:
        return float("nan")
    try:
        v = metrics.calibration_slope_intercept(y, p)[0]
    except np.linalg.LinAlgError:
        return float("nan")
    return v if abs(v) < 100 else float("nan")


def score_changes(o: pd.DataFrame, settings: Settings, models=CHANGE_MODELS) -> pd.DataFrame:
    s = settings.params
    y = o["d"].to_numpy(float)
    q = {n: o[[f"{c}_{n}" for c in QCOLS]].to_numpy(float) for n in models}
    loss = np.column_stack([metrics.pinball_rows(y, q[n]) for n in models])
    reps = mean_boot(loss, o["month"], s.BOOT_N, s.SEED)
    rows = []
    for j, n in enumerate(models):
        v = metrics.quantile_summary(y, q[n], q["B-PERS"])
        rows.append((n, "pinball", v["pinball"], *ci(reps[:, j])))
        rows.append((n, "skill_vs_B-PERS", v["skill"], *ci(1 - reps[:, j] / reps[:, 0])))
        rows += [(n, k, v[k], np.nan, np.nan) for k in ("coverage", "mae", "direction")]
    return pd.DataFrame(rows, columns=["model", "metric", "value", "low", "high"])


def score_alerts(o: pd.DataFrame, settings: Settings, models=CLASSIFIERS) -> pd.DataFrame:
    """Breakdown warnings at the alert budgets (D-026): share of breakdowns warned, false alerts, warning time."""
    s, rows = settings.params, []
    for n in models:
        p = o[f"p_{n}"].to_numpy(float)
        for level, budget, per in (
            ("HIGH", s.ALERT_BUDGET_HIGH, "quarter"),
            ("WATCH", s.ALERT_BUDGET_WATCH, "month"),
        ):
            thr = events.threshold_for_budget(o, p, budget, per)
            t = events.onset_table(o, p, thr)
            lo, hi = (np.nan, np.nan)
            if len(t):
                lo, hi = ci(mean_boot(t["warned"].to_numpy(float), t["month"], s.BOOT_N, s.SEED)[:, 0])
            rows.append(
                {
                    "model": n, "level": level, "threshold": thr, "onsets": len(t),
                    "warned": int(t["warned"].sum()), "recall": t["warned"].mean() if len(t) else np.nan,
                    "low": lo, "high": hi, "median_lead": t.loc[t["warned"], "lead"].median() if len(t) else np.nan,
                    f"false_chains_per_{per}": events.false_alert_rate(o, p, thr, per),
                }
            )  # fmt: skip
    return pd.DataFrame(rows)


def run_task(task: tasks.Task, settings: Settings, oof_dir: Path, b3_c: float | None = None) -> dict:
    """Forecasts, scores by slice (all rows; for breakdowns also per tier) and by year for one task."""
    o, info = out_of_fold(task, settings, b3_c)
    o.to_parquet(oof_dir / (task.key.replace("|", "_") + ".parquet"), index=False)
    score = score_classifiers if task.binary else score_changes
    slices = {"all": o}
    if task.pool == "all":
        slices |= {k: g for k, g in o.groupby("tier")}
    tab, alerts = [], []
    for name, x in slices.items():
        n = {"slice": name, "rows": len(x), "months": x["month"].nunique()}
        if task.binary:
            n |= {"events": int(x["y"].sum()), "rate": x["y"].mean()}
        tab.append(score(x, settings).assign(**n))
        if task.target in ("y", "y_comp"):
            alerts.append(score_alerts(x, settings).assign(slice=name))
    meta = asdict(task)
    out = {"scores": pd.concat(tab).assign(**meta), "info": info | {"task": task.key}}
    if alerts:
        out["alerts"] = pd.concat(alerts).assign(**meta)
    if task.binary:
        yr = o.groupby("fold").agg(rows=("y", "size"), events=("y", "sum")).reset_index()
        out["years"] = yr.assign(**meta)
    return out


def best_baselines(scores: pd.DataFrame) -> pd.DataFrame:
    """Best baseline per task and metric on all out-of-sample rows; fixed in Part A, never chosen again."""
    x = scores[
        scores["slice"].eq("all")
        & scores["metric"].isin(["pr_auc", "roc_auc", "brier", "log_loss", "pinball"])
    ]
    rows = []
    for key, g in x.groupby(["target", "horizon", "market", "pool", "metric"], sort=False):
        g = g.dropna(subset=["value"])
        if len(g):
            i = g["value"].idxmin() if key[-1] in LOWER_IS_BETTER else g["value"].idxmax()
            rows.append((*key, g.loc[i, "model"], g.loc[i, "value"], g.loc[i, "rows"]))
    return pd.DataFrame(
        rows, columns=["target", "horizon", "market", "pool", "metric", "best", "value", "rows"]
    )


# ---------------------------------------------------------------- trades
def load_trades(
    settings: Settings, market: str, trades=None, period: str = "dev", frozen: bool = False
) -> pd.DataFrame:
    """Trade outcomes (all, or only the named `trades`) joined with the rule-based score of their signal day."""
    if period != "dev" and not frozen:
        raise LockboxError("trade outcomes after the development end need frozen=True")
    keep = [("market", "==", market)] + ([("trade", "in", list(trades))] if trades else [])
    o = pd.read_parquet(settings.path("derived") / "labels" / "trade_outcomes.parquet", filters=keep)
    assert_no_lockbox(o, settings, frozen)
    o["key"] = o["trade"] + "|" + o["instrument_id"] + "|" + o["peer_id"].fillna(o["route"]).fillna("")
    o["entry_pos"] = o["signal_pos"] + settings.params_v2.ENTRY_LAG
    f = tasks._etf_frame(market, settings)
    s = f[["instrument_id", "date"]].assign(score=rule_points(f)["score"])
    return o.merge(s, on=["instrument_id", "date"], how="left", validate="m:1")


def tradable(o: pd.DataFrame) -> pd.Series:
    """Fund liquid enough, and both measures of the gap agree on its side (D-040, point 3)."""
    ok = o["liquid"].eq(True)
    return ok & (
        ~o["trade"].isin(["T-RICH", "T-CHEAP"]) | (o["sign_agrees"].eq(True) & o["dir_conflict"].ne(True))
    )


def edge_forecast(o: pd.DataFrame, market: str, settings: Settings) -> pd.Series:
    """Out-of-sample expected gain (B-EDGE) for one market, trade family, size, holding time and exit rule. Missing
    before the first test year."""
    days = splits.market_days(market, settings)
    window = settings.params_v2.ENTRY_LAG + int(o["hold_max"].iloc[0])
    out = pd.Series(np.nan, index=o.index)
    ok = o["status"].eq("ok")
    for f in splits.folds_for(market, "dev", settings):
        tr = o[ok & (o["date"] <= f.train_end)]
        # by real dates: an exit delayed by missing prices can fall after the planned window
        tr = splits.purge(tr, f, days, window)
        tr = tr[tr["exit_date"] < f.test_start]
        te = o["date"].between(f.test_start, f.test_end)
        if te.any():
            out[te] = BEdge().fit(tr).predict(o[te])
    return out


FAMILIES = {
    "ETF against future": ["T-RICH", "T-CHEAP"], "pair of ETFs": ["T-PEER"], "futures mispricing": ["T-CARRY"],
    "buyer waits": ["T-BUYER"],
}  # fmt: skip


def run_trades(market: str, family: str, settings: Settings) -> tuple[pd.DataFrame, pd.DataFrame]:
    """All trade rules for one market and trade family: every order size, holding time and exit rule."""
    o = load_trades(settings, market, FAMILIES[family])
    o = o[tradable(o)]
    first = splits.first_test_day(market, settings)
    all_days = splits.market_days(market, settings)
    days = all_days[(all_days >= first) & (all_days <= dev_end(market, settings))]
    rows, books = [], []
    for (size, hold, lag), x in o.groupby(["size", "hold_max", "exit_exec_lag"]):
        x = x.assign(edge_gain=edge_forecast(x, market, settings))
        x = x[x["date"] >= first]
        if not len(x):
            continue
        p = x[["instrument_id", "date", "trade", "dev_bps", "score", "edge_gain", "known_cost_bps"]].assign(
            oos=True
        )
        outcomes = x.drop(columns=["dev_bps", "score", "edge_gain", "known_cost_bps"])
        for name, rule in TRADE_RULES.items():
            r = backtest.run(p, lambda q, rule=rule: rule(q, settings.params_v2.EDGE_MIN_BPS), outcomes,
                             days=days, settings=settings, n_rep=500)  # fmt: skip
            t = r.trades.merge(
                p[["instrument_id", "date", "trade", "known_cost_bps"]], on=["instrument_id", "date", "trade"]
            )
            books.append(t.assign(rule=name))
            for label, g in [("all", t), *t.groupby("group"), *t.groupby("trade")]:
                rows.append(
                    _trade_row(g, settings)
                    | {"market": market, "family": family, "part": label, "size": size, "hold_max": hold,
                       "exit_exec_lag": lag, "rule": name}
                )  # fmt: skip
    return pd.DataFrame(rows), pd.concat(books, ignore_index=True) if books else pd.DataFrame()


def _trade_row(g: pd.DataFrame, settings: Settings) -> dict:
    n = len(g)
    out = {"trades": n, "months": pd.DatetimeIndex(g["date"]).to_period("M").nunique()}
    for c in ("gross_bps", "cost_bps", "known_cost_bps", "net_bps", "net_2x_bps"):
        out[c] = g[c].mean() if n else np.nan
    out["low"], out["high"] = (
        backtest.mean_ci(g["net_bps"], g["date"], settings.params.BOOT_N, settings.params.SEED)
        if n
        else (np.nan,) * 2
    )
    out["won"] = (g["net_bps"] > 0).mean() if n else np.nan
    out["median"] = g["net_bps"].median() if n else np.nan
    out["days_held"] = (g["exit_pos"] - g["entry_pos"]).astype(float).mean() if n else np.nan
    return out


# ---------------------------------------------------------------- run
def _two_threads() -> None:
    """Each worker process gets two compute threads; without a limit they slow each other down tenfold."""
    global _LIMIT
    _LIMIT = threadpool_limits(2)


def run(settings: Settings | None, run_dir: Path) -> dict:
    """Runs everything in parallel and stores tables in `run_dir`."""
    settings = settings or get_settings()
    oof_dir = run_dir / "oof"
    oof_dir.mkdir(parents=True, exist_ok=True)
    jobs = tasks.all_tasks(settings)
    trade_jobs = [
        (m, f)
        for m in ("IN", "US")
        for f in FAMILIES
        if m == "IN" or f in ("ETF against future", "buyer waits")
    ]
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_two_threads) as pool:
        ft = [pool.submit(run_trades, m, f, settings) for m, f in trade_jobs]
        # big tables first; one market after the other keeps each worker's cached tables useful
        order = sorted(jobs, key=lambda t: (not t.target.startswith("y"), t.source, t.market))
        fs = [pool.submit(run_task, t, settings, oof_dir) for t in order]
        res = [f.result() for f in fs]
        trades = [f.result() for f in ft]
    tab = {
        "scores": pd.concat([r["scores"] for r in res], ignore_index=True),
        "alerts": pd.concat([r["alerts"] for r in res if "alerts" in r], ignore_index=True),
        "years": pd.concat([r["years"] for r in res if "years" in r], ignore_index=True),
        "trades": pd.concat([t[0] for t in trades], ignore_index=True),
    }
    tab["best"] = best_baselines(tab["scores"])
    for k, x in tab.items():
        x.round(5).to_csv(run_dir / f"{k}.csv", index=False)
    pd.concat([t[1] for t in trades], ignore_index=True).to_parquet(
        run_dir / "trade_book.parquet", index=False
    )
    info = [r["info"] for r in res]
    (run_dir / "tasks.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    tab["info"] = info
    return tab
