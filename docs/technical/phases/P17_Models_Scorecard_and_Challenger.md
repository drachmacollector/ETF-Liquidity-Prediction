# P17: Models — Interpretable Scorecard (Primary), Gradient-Boosted Challenger, Thresholds and Signals; Pre-Registration Part B

| Field | Value |
|---|---|
| Phase ID | P17 |
| Depends on | P16 |
| Unlocks | P18 |
| Estimated effort | 5–8 days |
| Manual interventions | None during the phase; Part B goes to MI-11 with P18 |
| Canonical references | System Specification v2.0 §4.20–§4.21, §8, §9; D-030, D-034; archived P12 (LightGBM tuning details) |
| Requirements served | R01, R04, R10, R12, R13, R14, R17, P01, P05 |

## 1. Purpose

Build, on development data only, the models behind every v2 output: an interpretable scorecard per target and horizon (primary), a gradient-boosted challenger adopted only when it clearly wins, calibrated probabilities and quantiles, alert-level and signal thresholds, and the expected-net-edge estimates that turn forecasts into trade signals. Finish the feature-evidence report. Freeze everything in Part B.

## 2. Scope

**In scope:** `esw.models` (scorecard, challenger, calibration, quantile models), `esw.signals` (thresholds, signal states, track records on development OOF), development OOF evaluation, ablations, stability, Part B.

**Out of scope:** lockbox predictions.

## 3. Prerequisites

- [ ] P16 VERIFIED; Part A v2 hash recorded.

## 4. Implementation specification

### T17.1 Scorecard (§8.1; R12, R14)

Per target × horizon × tier: monotone binning, WoE, L2-logistic (classification) or binned linear quantile regression (continuous); feature selection by IV, correlation pruning and stability on tuning folds only; points scale; reason codes = bins contributing most points. Deterministic and reproducible.

### T17.2 Challenger (§8.2)

LightGBM per target × horizon (binary/quantile), random search ≤ 40 configurations on tuning folds (ranges in the archived P12 plan), monotone constraints where economically justified, calibration on the calibration block. **Adoption rule** as §8.2. Under D-034, alternative families (hazard models for time-to-reversion; hierarchical scorecards pooling US and India) may be proposed with development evidence and user approval before Part B is frozen.

### T17.3 Confirmation folds

Refit the chosen configuration on confirmation folds (US 2017–2019; India 2021–2023); confirmation does not change the choice unless a model fails catastrophically (below B0), which is logged.

### T17.4 Development OOF results (R17)

All metrics of §9.2 with intervals, side by side with every baseline, per target, horizon, tier and market; feature-evidence report (P15 T15.6) finalised; family ablations; stability (importance correlation across folds); calibration plots; development trading backtests of model signals vs B-ALWAYS and B-RULE (net of costs). Report: `reports/models/model_dev_report_v2.md`. **These are development results, not the test** (the lockbox is).

### T17.5 Levels (§4.20; P01, P05)

Per-horizon breakdown thresholds `THR_WATCH_h`, `THR_HIGH_h` from the alert budgets on development OOF; monotone `p_brk_h1 ≤ h3 ≤ h5` at output.

### T17.6 Signals (§4.21; R10)

`THR_SIG_h` per signal state chosen on development OOF to maximise mean net bps per signal subject to a minimum signal count (e.g. ≥ 30 signals per market in development) — rule fixed in Part A v2; expected-net-edge model (scorecard or quantile model on trade outcomes); development track records stored for display (labelled "development").

### T17.7 Part B

Feature lists, scorecard bins and points, challenger configurations and adoption outcomes, calibration methods, all thresholds, model IDs, refit procedure for lockbox years, production procedure; hash → `D-P17-PREREG-B`; thresholds copied to `config/settings.yaml`.

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/models/{scorecard,challenger,quantile,calibrate,train}.py`, `src/esw/signals/` | Code |
| `config/model_configs/*.yaml` | Frozen configurations |
| `runs/<id>_{tuning,confirm,oof_dev,ablation}_*` | Runs |
| `reports/models/model_dev_report_v2.md`, `reports/features/feature_evidence.md` | Reports |
| `config/pre_registration.md` Part B + hash | Pre-registration |
| Tests: reproducibility, binning monotonicity, threshold selection, signal rule; `tests/acceptance/test_p17_acceptance.py` | Passing |

## 6. Tests and validation

Same seed → identical predictions; WoE bins monotone where required; points reproduce probabilities; thresholds on synthetic data; every P17 run's dates ≤ the development cut-offs (run metadata scan).

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-17.1 | Scorecards built for every target, horizon and tier; points and reason codes produced |
| AC-17.2 | Challenger evaluated; adoption decisions per target recorded with evidence |
| AC-17.3 | Level thresholds per horizon and signal thresholds set; Part B hash recorded; thresholds in settings |
| AC-17.4 | Development OOF report with intervals, baselines, trading backtests and the feature-evidence report |
| AC-17.5 | No development run used lockbox rows; reproducibility test passes |

Beating the baselines in development is **not** an acceptance criterion; negative findings are reported and may trigger a D-034 proposal before Part B is frozen.

## 8. Verification checklist

- [ ] Read three scorecards: are the points and reasons sensible to a product reader?
- [ ] Confirm confirmation folds did not drive choices.
- [ ] Scan run registry for P17 date ranges.

## 9. Risks and decision points

| Item | Handling |
|---|---|
| Scorecard much weaker than the challenger | Adopt the challenger per the rule; keep scorecard reason codes as a readable summary |
| Signals profitable gross but not net | Report; consider longer holding, peer switch or fewer, larger signals (D-034 proposal) |
| Overfitting through many targets | Development budget: at most three design revisions per target family, each logged |

## 10. Walkthrough requirements

Chosen models and why; adoption outcomes; thresholds; development headline numbers; revisions used; **better alternatives considered**.

## 11. Handoff

P18 explains the frozen models; P19 refits them per lockbox year with frozen settings.
