"""P11 T11.8: write Part A of `config/pre_registration.md` from the recorded artefacts (settings, universe,
event counts, development baseline run) and compute its SHA-256.

The text follows docs/process/templates/PRE_REGISTRATION_TEMPLATE.md; every ⟨…⟩ of Part A is filled.
Part B and the explainability appendix stay placeholders until P12/P13."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from esw.config import Settings
from esw.evaluation import splits

H5_LIMIT = "1 per 10 control instrument-years"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _universe(settings: Settings, market: str) -> str:
    inst = pd.read_parquet(settings.path("curated") / "instrument.parquet")
    inst = inst[inst["include"] & (inst["market"] == market)]
    lines = []
    for g, x in inst.groupby("group"):
        ids = ", ".join(sorted(x["ticker"].astype(str) if market == "US" else x["instrument_id"].str[3:]))
        lines.append(f"  - {g} ({len(x)}): {ids}")
    return "\n".join(lines)


def write_part_a(settings: Settings, baseline_run: Path, out: Path, mi10: str) -> str:
    s = settings.params
    g = settings.sensitivity_grid
    best = json.loads((baseline_run / "best_baselines.json").read_text(encoding="utf-8"))
    counts = pd.read_csv(settings.path("reports") / "labels" / "event_counts.csv").set_index("period")
    budget = pd.read_csv(baseline_run / "metrics_event_budget.csv")
    prob = pd.read_csv(baseline_run / "metrics_prob.csv")
    pr = prob[prob["metric"] == "pr_auc"].set_index("baseline")["value"]
    folds = splits.dev_folds(settings)
    lock_last = pd.Timestamp(s.DATA_CUTOFF).year
    b = best["best"]
    hb = budget[budget["level"] == "HIGH"].set_index("baseline")
    text = f"""# Pre-Registration — ETF Arbitrage-Stress Early Warning System

> Written in P11 from `docs/process/templates/PRE_REGISTRATION_TEMPLATE.md` by `esw prereg`. Part A is
> completed and hashed in P11, Part B in P12, the Explainability appendix in P13. After MI-11 sign-off the file is
> frozen: any later change invalidates the lockbox gate. Model estimate. Not investment advice.

## Part A — Data, labels, procedures, metrics, hypotheses (P11)

### A1. Data
- `DATA_CUTOFF`: {s.DATA_CUTOFF}
- US universe (included instruments by group):
{_universe(settings, "US")}
- India universe (included instruments by group; AMFI-code ISINs):
{_universe(settings, "IN")}
- Excluded instruments and reasons: `reference/instruments_us.csv` and `reference/instruments_in.csv`
  (`include = false` with `exclude_reason`) at the commit that adds this file; D-015 for the US exclusions.

### A2. Labels
- Parameters: `ABS_FLOOR_BPS` {s.ABS_FLOOR_BPS}, `K_MULT` {s.K_MULT}, `PERSIST_MIN` {s.PERSIST_MIN}, `GAP_BRIDGE` {s.GAP_BRIDGE}, `HORIZON` {s.HORIZON}, `BASE_WIN/MIN` {s.BASE_WIN}/{s.BASE_MIN}, `SCALE_WIN/MIN` {s.SCALE_WIN}/{s.SCALE_MIN}, `SCALE_FLOOR_BPS` {s.SCALE_FLOOR_BPS}, `FREEZE_MAX` {s.FREEZE_MAX}, `COOLDOWN` {s.COOLDOWN}
- Secondary labels: SEC {s.SEC_ABS_BPS} bps, {s.SEC_RUN} days; SEBI {s.SEBI_ABS_BPS} bps, {s.SEBI_RUN} days; no-quote 3 days (India); operational events of types creation_suspended, creation_limited, subscription_halt_fof, subscription_halt_etf_direct, industry_cap_stop, trading_halt, market_closure_unscheduled (effective date)
- Sensitivity grid: `ABS_FLOOR_BPS` ∈ {g.ABS_FLOOR_BPS}, `K_MULT` ∈ {g.K_MULT}, `PERSIST_MIN` ∈ {g.PERSIST_MIN} (27 label variants, built in P09) × `HORIZON` ∈ {g.HORIZON} (`y_h1`, `y_h3`, `y`)
- Event counts at freeze (dev / lockbox / India): {int(counts.loc["US dev", "onsets"])} / {int(counts.loc["US lockbox", "onsets"])} / {int(counts.loc["India", "onsets"])} onsets. Of the development onsets, {sum(f["test_onsets"] for f in best["info"]["folds"])} have a scored pre-onset row in the 2010–2019 test folds (most others are in the training-only years 2004–2009), so development-period event metrics have low power (I-007).
- Labels are computed by `esw build labels` (P09); the label card is `reports/labels/label_card.md`.

### A3. Splits and procedures
- Development folds: test years {folds[0].year}–{folds[-1].year}; tuning folds {splits.TUNING_YEARS[0]}–{splits.TUNING_YEARS[-1]}; confirmation folds {splits.CONFIRMATION_YEARS[0]}–{splits.CONFIRMATION_YEARS[-1]}. Training rows: all US rows dated ≤ (first trading day of the test year) − `EMBARGO` trading days, purged of rows whose label window [t+1, t+{s.HORIZON + s.PERSIST_MIN + s.GAP_BRIDGE}] reaches the test year; development rows whose label window reaches past `DEV_END` are dropped.
- Lockbox: {s.LOCKBOX_START} → {s.DATA_CUTOFF}; annual walk-forward refits (test years 2020–{lock_last}, each trained on all earlier US rows with the embargo) with the frozen configuration; opened once with `--frozen`.
- India: predictions from the US `core_transfer` model of the US fold whose training ends before the Indian test year (zero-shot); evaluation 2010-01-01 → {s.DATA_CUTOFF}. India-recalibrated variant: rolling-origin calibration on earlier Indian years only; fallback to the US-fitted calibration when the earlier Indian years contain fewer than 3 onsets. Indian baselines B0–B2 fitted rolling-origin on earlier Indian years only, with the same fallback.
- Embargo {s.EMBARGO} trading days; calibration block = last 20% of training dates (time-ordered); the model is fitted on the first 80%.
- Rows excluded from headline metrics: `lock_class = confirmed_locked`; `y` null.

### A4. Metrics and statistics
- Primary: PR-AUC; Brier skill score vs the best baseline; event recall at `THR_HIGH` and `THR_WATCH`; median lead time; false alert chains per eligible instrument-month (WATCH) and instrument-quarter (HIGH).
- Secondary: log loss, ECE (10 equal-count bins), calibration slope/intercept (logistic recalibration on logit p), ROC-AUC, secondary-trigger lead times (SEC, SEBI, operational events; `LEAD_WINDOW` {s.LEAD_WINDOW}), alert chains per week, premium cost avoided at HIGH (definition in `esw.evaluation.business`, OQ-26).
- Definitions: `esw.evaluation.metrics`, `esw.evaluation.events` (an alert chain is a run of consecutive scored trading days of one instrument with p ≥ threshold; an onset counts for recall only if it has at least one scored row in [onset − H, onset − 1]).
- Bootstrap: block = calendar month; {s.BOOT_N} replicates; seed {s.SEED}; paired differences (all models scored on the same resampled months); 95% percentile intervals; onset and positive-row counts beside every metric; headline comparison repeated excluding March 2020.
- Alert budgets (D-026): HIGH ≤ {s.ALERT_BUDGET_HIGH:g} alert day (a scored day with p ≥ `THR_HIGH`) per eligible instrument-quarter outside episodes; WATCH ≤ {s.ALERT_BUDGET_WATCH:g} WATCH-or-higher alert day per eligible instrument-month; thresholds are set on development OOF predictions. Ties in the best-baseline choice for event recall go to fewer false alert chains, then higher PR-AUC. MI-10 input: {mi10}.

### A5. Best baselines (from development OOF, run `{baseline_run.name}`)
- PR-AUC: {b["pr_auc"]} (development OOF PR-AUC: {", ".join(f"{k} {v:.4f}" for k, v in pr.items())})
- Brier: {b["brier"]}; log loss: {b["log_loss"]}
- Event recall at the HIGH budget: {b["event_recall_high_budget"]} (development OOF recall: {", ".join(f"{k} {v:.2f}" for k, v in hb["event_recall"].items())})
- These choices are fixed here and are not re-chosen on the lockbox or on India.

### A6. Hypotheses and pass criteria

| ID | Hypothesis | Pass criterion |
|---|---|---|
| H1 | `full_us` discriminates onsets better than the best baseline on the US lockbox | Paired month-block bootstrap 95% CI of ΔPR-AUC (`full_us` − {b["pr_auc"]}) has lower bound > 0 |
| H2 | `full_us` has probabilistic skill over the best baseline | 95% CI of the Brier skill score of `full_us` vs {b["brier"]} has lower bound > 0 |
| H3 | `full_us` is calibrated on the lockbox | Calibration slope in [0.7, 1.3] **and** |mean p − mean y| ≤ 0.5 × lockbox base rate |
| H4 | `full_us` gives more early warnings than the best baseline at the same alert budget | Event recall of `full_us` at `THR_HIGH` minus the recall of {b["event_recall_high_budget"]} at its own development threshold meeting the same `ALERT_BUDGET_HIGH`: paired 95% CI lower bound > 0; median lead time reported |
| H5 | Controls stay quiet | `US_CTRL` HIGH alert chains ≤ {H5_LIMIT} in the lockbox |
| H6 | Warning patterns transfer to India | `core_transfer` zero-shot PR-AUC on India > the best Indian baseline (by development-style rolling-origin PR-AUC): **strong pass** if the 95% CI lower bound of the difference > 0; **weak pass** if the point estimate > 0; otherwise fail |
| H7 | Root-cause tags are informative | Top-1 agreement of tags with the catalogue primary family on lockbox + India incidents > majority-class rate, one-sided binomial p < 0.05 |
| H8 | Alerts carry business value | Mean premium cost avoided at HIGH alerts > 0 with 95% CI lower bound > 0 (US lockbox); reported for India |
| H9 | Case study: Oct 2025 Indian silver | At least one Indian silver ETF reaches WATCH or HIGH on at least one trading day before the onset of its data-detected Oct 2025 episode (reported with the FoF-suspension `known_at` dates; descriptive, not statistical) |

### A7. Robustness analyses (to be reported regardless of results)
- Excluding March 2020; excluding timing-suspect episodes (and their pre-onset rows); the 27-point label grid and the horizon variants (H = 1, 3); lock-excluded vs included (India, `near_band`/`unknown` reported separately); results by group, mechanism family and year; tuning vs confirmation folds.

### A8. Commitments
"Results will be reported whatever they are. No model, feature, threshold or label change will be made after the lockbox is opened. Any analysis not listed here is reported as exploratory."

**Part A hash (SHA-256 of this file with Part B and the appendix empty, recorded in DECISIONS as D-P11-PREREG-A):** recorded in `records/DECISIONS.md` (a hash cannot be written inside the file it hashes).

## Part B — Frozen model specification (P12)

- Feature list `full_us` (IDs): ⟨P12⟩
- Feature list `core_transfer` (IDs): ⟨P12⟩
- LightGBM parameters (each model): ⟨P12⟩
- Calibration method: ⟨isotonic | sigmoid⟩
- Thresholds: `full_us` WATCH ⟨…⟩ HIGH ⟨…⟩; `core_transfer` WATCH ⟨…⟩ HIGH ⟨…⟩; each baseline at the same budgets ⟨…⟩
- Model IDs and development run IDs: ⟨P12⟩
- Lockbox refit procedure: ⟨T12.1 unchanged⟩
- Production procedure (P16): ⟨retrain on all US data to DATA_CUTOFF with frozen configuration⟩
- Development budget used: ⟨n of 3 revisions; decision IDs⟩

**Part A+B hash (D-P12-PREREG-B):** ⟨P12⟩

## Appendix — Explainability rules (P13)

⟨P13⟩

**Final hash (D-P13-PREREG-EXPL):** ⟨P13⟩

## Sign-off (MI-11)

- User: ⟨name⟩, ⟨date⟩ — "I have read this pre-registration and authorise opening the lockbox."
"""
    out.write_text(text, encoding="utf-8", newline="\n")
    return sha256(out)
