"""P11 T11.7: development-period baseline run (B0-B3 on all development folds) and its report.

Everything here uses US rows ≤ DEV_END only (`dataset.build("US", "dev")`, checked by `assert_dev_only`)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

import esw.features.build  # noqa: F401  (registers every feature)
from esw.config import Settings
from esw.evaluation import baselines, business, dataset, events, leakage, metrics, splits
from esw.evaluation.bootstrap import ci, month_counts, month_weights
from esw.features.registry import REGISTRY

NAMES = ["B0", "B1", "B2", "B3"]
# alert days per eligible instrument-quarter, for the threshold grid
CHAIN_GRID = [0.25, 0.5, 1.0, 2.0, 4.0]


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [f for f, s in REGISTRY.items() if f in df and not s.categorical]


def run_oof(df: pd.DataFrame, settings: Settings) -> tuple[pd.DataFrame, dict]:
    s = settings.params
    days = splits.trading_days(settings)
    folds = splits.dev_folds(settings, days)
    feats = feature_columns(df)
    info = {"folds": [], "leakage": []}
    tuning_train = []
    parts = []
    for f in folds:
        tr, te = splits.split(df, f, settings, days)
        dataset.assert_dev_only(tr, settings)
        dataset.assert_dev_only(te, settings)
        rep = leakage.check(tr, feats)  # raises LeakageError before any fit
        info["leakage"].append(
            {
                "year": f.year,
                "max_ap": float(rep["ap"].max()),
                "feature": rep.loc[rep["ap"].idxmax(), "feature"],
            }
        )
        if f.role == "tuning":
            tuning_train.append(tr)
        parts.append((f, tr, te))
    C, ctab = baselines.choose_b3_c(tuning_train, s.SEED)
    info["b3_C"] = C
    info["b3_grid"] = ctab.groupby("C")["log_loss"].mean().to_dict()
    oof = []
    for f, tr, te in parts:
        out = te[
            [
                "instrument_id",
                "date",
                "pos",
                "y",
                "month",
                "onset_episode_id",
                "days_to_onset",
                "asset_class",
                "group",
                "prem_bps",
            ]
        ].copy()
        out["fold"], out["role"] = f.year, f.role
        for n in NAMES:
            out[f"p_{n}"] = baselines.make(n, C, s.SEED).fit(tr).predict(te)
        oof.append(out)
        info["folds"].append(
            {
                "year": f.year,
                "role": f.role,
                "train_end": str(f.train_end.date()),
                "train_rows": len(tr),
                "train_pos": int(tr["y"].sum()),
                "test_rows": len(te),
                "test_pos": int(te["y"].sum()),
                "test_onsets": int(te["onset_episode_id"].nunique()),
            }
        )
    return pd.concat(oof, ignore_index=True), info


def _boot_prob(oof: pd.DataFrame, n_rep: int, seed: int) -> pd.DataFrame:
    """Point estimates and 95% month-block CIs of PR-AUC, Brier, BSS (vs B0) and log loss; paired ΔPR-AUC vs B0."""
    y = oof["y"].to_numpy(float)
    counts, codes = month_counts(oof["month"], n_rep, seed)
    ref = oof["p_B0"].to_numpy(float)
    rows = []
    ap_reps = {}
    for n in NAMES:
        p = oof[f"p_{n}"].to_numpy(float)
        order = np.argsort(-p, kind="mergesort")
        ys, ps = y[order], p[order]
        ap = np.array([metrics._ap_sorted(ys, ps, counts[r][codes][order]) for r in range(n_rep)])
        br = np.array([metrics.brier(y, p, counts[r][codes]) for r in range(n_rep)])
        brr = np.array([metrics.brier(y, ref, counts[r][codes]) for r in range(n_rep)])
        ll = np.array([metrics.log_loss(y, p, counts[r][codes]) for r in range(n_rep)])
        ap_reps[n] = ap
        sm = metrics.summary(y, p, ref)
        for name, point, reps in (
            ("pr_auc", sm["pr_auc"], ap),
            ("brier", sm["brier"], br),
            ("bss_vs_B0", sm["bss"], 1 - br / brr),
            ("log_loss", sm["log_loss"], ll),
        ):
            lo, hi = ci(reps)
            rows.append({"baseline": n, "metric": name, "value": point, "ci_lo": lo, "ci_hi": hi})
        for name in ("ece", "cal_slope", "cal_intercept", "roc_auc", "mean_p", "base_rate"):
            rows.append({"baseline": n, "metric": name, "value": sm[name], "ci_lo": np.nan, "ci_hi": np.nan})
    for n in NAMES[1:]:
        d = ap_reps[n] - ap_reps["B0"]
        lo, hi = ci(d)
        rows.append(
            {
                "baseline": n,
                "metric": "delta_pr_auc_vs_B0",
                "value": float(np.nanmean(d)),
                "ci_lo": lo,
                "ci_hi": hi,
            }
        )
    return pd.DataFrame(rows)


def _event_tables(
    oof: pd.DataFrame, settings: Settings, ctx: dict, n_rep: int
) -> tuple[pd.DataFrame, pd.DataFrame]:
    s = settings.params
    grid_rows, budget_rows = [], []
    months = pd.Index(sorted(oof["month"].unique()))
    W = month_weights(pd.Series(months), n_rep, s.SEED + 1)  # (n_rep, n_months)
    for n in NAMES:
        p = oof[f"p_{n}"].to_numpy(float)
        for target in CHAIN_GRID:
            thr = events.threshold_for_budget(oof, p, target, "quarter")
            grid_rows.append(_event_row(oof, p, thr, n, f"{target:g} alert days/inst-quarter", ctx, s))
        for level, budget, per in (
            ("HIGH", s.ALERT_BUDGET_HIGH, "quarter"),
            ("WATCH", s.ALERT_BUDGET_WATCH, "month"),
        ):
            thr = events.threshold_for_budget(oof, p, budget, per)
            r = _event_row(oof, p, thr, n, f"{level} budget ({budget:g}/inst-{per})", ctx, s)
            t = events.onset_table(oof, p, thr)
            code = months.get_indexer(t["month"])
            reps = [
                np.average(t["warned"], weights=W[k][code]) if W[k][code].sum() else np.nan
                for k in range(n_rep)
            ]
            r["recall_ci_lo"], r["recall_ci_hi"] = ci(np.array(reps))
            r["level"] = level
            if level == "HIGH":
                pc = business.premium_cost_avoided(oof, p, thr, ctx["episodes"], ctx["prem_by_pos"])
                r["cost_avoided_mean_bps"] = float(pc["value_bps"].mean()) if len(pc) else np.nan
                r["cost_avoided_n"] = len(pc)
            budget_rows.append(r)
    return pd.DataFrame(grid_rows), pd.DataFrame(budget_rows)


def _event_row(oof, p, thr, n, label, ctx, s) -> dict:
    t = events.onset_table(oof, p, thr)
    r = {
        "baseline": n,
        "setting": label,
        "threshold": thr,
        "onsets": len(t),
        "warned": int(t["warned"].sum()) if len(t) else 0,
        "event_recall": float(t["warned"].mean()) if len(t) else np.nan,
        "median_lead": float(t.loc[t["warned"], "lead"].median()) if len(t) and t["warned"].any() else np.nan,
        "false_chains_per_inst_month": events.false_alert_rate(oof, p, thr, "month"),
        "false_chains_per_inst_quarter": events.false_alert_rate(oof, p, thr, "quarter"),
        "chains_per_week": events.alerts_per_week(oof, p, thr),
    }
    for typ in ("sec", "sebi", "op_event"):
        tl = events.trigger_lead(
            oof,
            p,
            thr,
            ctx["triggers"][ctx["triggers"]["trigger_type"] == typ],
            ctx["positions"],
            s.LEAD_WINDOW,
        )
        r[f"{typ}_n"], r[f"{typ}_warned_share"] = tl["n"], tl["warned_share"]
    return r


def best_baselines(prob: pd.DataFrame, budget: pd.DataFrame) -> dict:
    """Best point estimate on development OOF. Event recall ties are broken by the fewest false alert chains
    per eligible instrument-quarter at the same budget, then by PR-AUC."""
    v = prob.set_index(["metric", "baseline"])["value"]
    hi = budget[budget["level"] == "HIGH"].set_index("baseline")
    hi = hi.assign(pr_auc=v["pr_auc"].reindex(hi.index))
    hi = hi.sort_values(
        ["event_recall", "false_chains_per_inst_quarter", "pr_auc"], ascending=[False, True, False]
    )
    return {
        "pr_auc": v["pr_auc"].idxmax(),
        "brier": v["brier"].idxmin(),
        "log_loss": v["log_loss"].idxmin(),
        "event_recall_high_budget": hi.index[0],
    }


def reliability_plot(oof: pd.DataFrame, path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(5, 5))
    m = max(oof[[f"p_{n}" for n in NAMES]].quantile(0.999).max(), 0.02)
    ax.plot([0, m], [0, m], color="#999999", lw=0.8)
    for n, c in zip(NAMES, ["#7a7a7a", "#1f3b73", "#b04a3a", "#2e7d5b"], strict=True):
        pts = metrics.reliability(oof["y"], oof[f"p_{n}"], 10)
        ax.plot([a for a, _, _ in pts], [b for _, b, _ in pts], marker="o", ms=3, lw=1, color=c, label=n)
    ax.set_xlabel("mean predicted probability (decile)")
    ax.set_ylabel("observed rate of y")
    ax.set_title("Development OOF reliability (equal-count deciles)", fontsize=9)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def context_tables(settings: Settings) -> dict:
    lab = pd.read_parquet(
        settings.path("derived") / "labels" / "daily_labels.parquet", columns=["instrument_id", "date"]
    )
    lab = lab[
        lab["instrument_id"].str.startswith("US:") & (lab["date"] <= pd.Timestamp(settings.params.DEV_END))
    ]
    lab = lab.sort_values(["instrument_id", "date"])
    lab["pos"] = lab.groupby("instrument_id").cumcount()
    px = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["instrument_id", "date", "prem_bps"],
    )
    trig = pd.read_parquet(settings.path("derived") / "labels" / "secondary_triggers.parquet")
    trig = trig[trig["instrument_id"].str.startswith("US:")]
    eps = dataset.onsets("US", settings)
    return {
        "positions": lab,
        "prem_by_pos": lab.merge(px, on=["instrument_id", "date"], how="left"),
        "triggers": trig,
        "episodes": eps,
    }


def _md(df: pd.DataFrame, fmt: str = ".4f") -> str:
    return df.to_markdown(index=False, floatfmt=fmt) if len(df) else "None."


def run(settings: Settings, run_dir, reports_dir, run_id: str) -> dict:
    s = settings.params
    df = dataset.build("US", "dev", settings=settings)
    dataset.assert_dev_only(df, settings)
    oof, info = run_oof(df, settings)
    oof.to_parquet(run_dir / "oof_baselines_dev.parquet", index=False)
    ctx = context_tables(settings)
    prob = _boot_prob(oof, s.BOOT_N, s.SEED)
    grid, budget = _event_tables(oof, settings, ctx, s.BOOT_N)
    best = best_baselines(prob, budget)
    per_fold = []
    for (yr, role), g in oof.groupby(["fold", "role"]):
        for n in NAMES:
            per_fold.append(
                {
                    "year": yr,
                    "role": role,
                    "baseline": n,
                    "rows": len(g),
                    "pos": int(g["y"].sum()),
                    "onsets": g["onset_episode_id"].nunique(),
                    "pr_auc": metrics.pr_auc(g["y"], g[f"p_{n}"]) if g["y"].sum() else np.nan,
                    "brier": metrics.brier(g["y"], g[f"p_{n}"]),
                }
            )
    per_fold = pd.DataFrame(per_fold)
    prob.to_csv(run_dir / "metrics_prob.csv", index=False)
    grid.to_csv(run_dir / "metrics_event_grid.csv", index=False)
    budget.to_csv(run_dir / "metrics_event_budget.csv", index=False)
    per_fold.to_csv(run_dir / "metrics_per_fold.csv", index=False)
    (run_dir / "best_baselines.json").write_text(
        json.dumps({"best": best, "info": info}, indent=2, default=str), encoding="utf-8"
    )
    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "figures").mkdir(exist_ok=True)
    reliability_plot(oof, reports_dir / "figures" / "reliability_baselines_dev.png")
    folds = pd.DataFrame(info["folds"])
    wide = prob.pivot_table(index="baseline", columns="metric", values="value").reset_index()
    cis = prob[prob["metric"].isin(["pr_auc", "brier", "bss_vs_B0", "log_loss", "delta_pr_auc_vs_B0"])].copy()
    cis["95% CI"] = cis.apply(lambda r: f"[{r.ci_lo:.4f}, {r.ci_hi:.4f}]", axis=1)
    text = [
        "# Development-period baseline results (P11 T11.7)",
        "",
        f"Run `{run_id}`. US rows ≤ DEV_END ({s.DEV_END}) only; rows whose label window reaches past DEV_END are "
        "purged. Walk-forward annual folds 2010–2019 (tuning 2010–2016, confirmation 2017–2019); training ends "
        f"EMBARGO = {s.EMBARGO} trading days before each test year. Month-block bootstrap, {s.BOOT_N} replicates, "
        f"seed {s.SEED}. Model estimate. Not investment advice.",
        "",
        f"Out-of-fold rows: {len(oof):,}; positives (y = 1): {int(oof['y'].sum())}; onsets with a scored pre-onset "
        f"row: {oof['onset_episode_id'].nunique()}; base rate {oof['y'].mean():.4%}.",
        "",
        "## Folds",
        "",
        _md(folds, ".0f"),
        "",
        f"Leakage detector (single-feature AP on each fold's training rows, limit {leakage.AP_MAX}): highest AP per "
        "fold — "
        + "; ".join(f"{x['year']}: {x['max_ap']:.3f} ({x['feature']})" for x in info["leakage"])
        + ".",
        "",
        f"B3 regularisation chosen on the tuning folds by inner time-ordered validation: C = {info['b3_C']:g} "
        f"(mean validation log loss by C: {', '.join(f'{k:g}: {v:.5f}' for k, v in info['b3_grid'].items())}).",
        "",
        "## Probabilistic and ranking metrics (all development OOF rows)",
        "",
        _md(wide),
        "",
        "### 95% month-block bootstrap intervals",
        "",
        _md(cis[["baseline", "metric", "value", "95% CI"]]),
        "",
        "![reliability](figures/reliability_baselines_dev.png)",
        "",
        "## Event-level metrics at the alert budgets",
        "",
        "Thresholds are set on the development OOF predictions so that alert days per eligible instrument-quarter "
        "(HIGH) or instrument-month (WATCH) stay within the budget (D-026). A baseline that is constant within an "
        "asset class can only alert a whole class at once, so at these budgets it may issue no alert at all.",
        "",
        _md(budget, ".3f"),
        "",
        "## Event-level metrics on a grid of thresholds",
        "",
        _md(grid, ".3f"),
        "",
        "## Per fold",
        "",
        _md(per_fold, ".4f"),
        "",
        "## Best baseline per metric (fixed in the pre-registration, never re-chosen on the lockbox)",
        "",
        "\n".join(f"- {k}: **{v}**" for k, v in best.items()),
        "",
        "Notes: March 2020 lies in the lockbox, so the 'excluding March 2020' repetition applies from P14. "
        "Premium cost avoided is computed as written in P11 T11.3 (OQ-26).",
        "",
    ]
    (reports_dir / "baselines_dev.md").write_text("\n".join(text), encoding="utf-8")
    return {"best": best, "info": info, "oof": oof, "prob": prob, "budget": budget}
