# P11 Walkthrough — Evaluation harness, baselines and pre-registration (Part A)

| Field | Value |
|---|---|
| Phase | P11 |
| Status at time of writing | VERIFIED_WITH_PENDING (MI-10) |
| Period | 2026-12-03 |
| Sessions | 1 |
| Author | Claude Code |
| Git commit at end | the P09–P11 commit of 2026-12-03 |

## 1. Entry conditions

- [x] P09 and P10 VERIFIED; event-count gate passed.

## 2. What was completed

- T11.1 `dataset.build` (the only join of labels and features; lockbox/India need `frozen=True`; development rows whose label window passes DEV_END are dropped) — done.
- T11.2 folds 2010–2019 (tuning 2010–2016, confirmation 2017–2019), embargo 10, purge, calibration block; lockbox folds defined, not run — done.
- T11.3 metrics, event metrics (chains, recall, lead, false alerts, alerts/week, trigger lead), premium cost avoided — done. T11.4 month-block bootstrap with paired replicates — done. T11.5 leakage detector + canary test — done.
- T11.6 baselines B0–B3 — done. T11.7 development run — done. T11.8 Part A written by `esw prereg`, hashed — done.

## 3. Outputs

| Output | Path |
|---|---|
| OOF predictions and metric tables | `runs/20261203-103713_baselines_dev/` |
| Report | `reports/evaluation/baselines_dev.md` |
| Pre-registration Part A | `config/pre_registration.md` (SHA-256 in D-P11-PREREG-A) |

Earlier runs `20261203-103238`, `-103431`, `-103557` (same day) are superseded: they used the chain-counted budget, the row-order tie-break and the old threshold grid. Run `20261203-101425` failed (feature registry not loaded).

## 4. Key results (development OOF, US 2010–2019)

| Baseline | PR-AUC [95% CI] | Brier skill vs B0 [95% CI] | ROC-AUC | Cal. slope | Recall at HIGH budget |
|---|---|---|---|---|---|
| B0 climatology | 0.0015 [0.0009, 0.0025] | 0 | 0.58 | 0.30 | 0/19 |
| B1 isotonic \|z\| | 0.0046 [0.0018, 0.0097] | −0.005 [−0.022, 0.006] | 0.72 | 0.79 | 5/19 |
| B2 persistence lookup | 0.0059 [0.0016, 0.0199] | −0.059 [−0.125, −0.023] | 0.70 | 0.41 | 5/19 |
| B3 logistic (C = 0.001) | 0.0057 [0.0020, 0.0152] | 0.006 [−0.014, 0.022] | 0.80 | 1.18 | 5/19 |

- Base rate 0.11% (91 positive rows, 19 onsets); training-period rates are ~4× higher (2008 dominates), so all baselines over-predict on average (mean p 0.004–0.005).
- Every baseline beats climatology on PR-AUC (paired ΔPR-AUC CIs above 0) but the absolute values are low and the intervals wide (I-007). Median lead at the HIGH budget: 3–5 trading days.
- Leakage detector: highest single-feature AP 0.09–0.12 (`f1_rt_dd_count20`), far from the 0.9 limit.
- Best baselines fixed in A5: PR-AUC B2; Brier/log loss B3; event recall B3.

## 5. Decisions

| ID | Decision |
|---|---|
| D-026 | Alert budget counted in alert days; recall tie-break; development end purge |
| D-P11-PREREG-A | Part A frozen (hash) |

## 6. Deviations

| Planned | Actual | Reason |
|---|---|---|
| "Repeat excluding March 2020" | applies from P14 (March 2020 is in the lockbox) | noted in the report and A4 |
| MI-10 before freezing budgets | Part A frozen with defaults; MI-10 requested | optional MI; a later input re-hashes Part A |

## 7. Issues

| ID | Issue | Status |
|---|---|---|
| I-007 | 19 development test onsets: low power | OPEN; stated in A2 |
| OQ-26 | Premium-cost-avoided reference day ambiguous; implemented literally | OPEN for MI-11 |

## 8. Unresolved

- MI-10 answer (or "skipped"); OQ-26; whether to widen the universe for power (I-007). All before MI-11.

## 9. Manual interventions

| MI | Status | Notes |
|---|---|---|
| MI-10 | REQUESTED | optional |
| MI-08 | REQUESTED | entry condition of P12 (D-016) |

## 10. Current state

Harness complete and tested; P12 may not start until MI-08 is done (D-016).

## 11. Reproduce

`python -m esw evaluate baselines` (≈ 1–2 minutes) → `python -m esw prereg --baseline-run <run_id>`.

## 12. Handoff

P12 uses the harness unchanged (any change needs a logged decision and, if it touches lockbox procedures, a new Part A hash).
