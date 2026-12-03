# P10 Acceptance Report — Feature engineering: stress signals

| Field | Value |
|---|---|
| Phase | P10 |
| Prepared by / date | Claude Code session, 2026-12-03 |
| Verified by / date | Same session (review of the previous session's uncommitted P10 code), 2026-12-03 |
| Git commit evaluated | the P09–P11 commit of 2026-12-03 |
| Overall result | PASS WITH WAIVERS (D-022 omissions; AC-10.4 exceptions by construction, listed below) |

## 1. Test suite

| Command | Result | Evidence |
|---|---|---|
| `pytest -q` | all pass (count in P11 acceptance) | |
| `pytest tests/unit/test_features.py tests/unit/test_import_guards.py` | 14 + 2 passed | per-family hand cases, registry meta-test |
| `pytest tests/integration/test_future_injection.py tests/integration/test_features_rebuild.py` | 4 passed | 7 decision dates, all instruments on each (> 200 pairs) |
| `ruff check .` / `ruff format --check .` | clean | |

## 2. Acceptance criteria

| ID | Criterion | Result | Evidence | Decision |
|---|---|---|---|---|
| AC-10.1 | Registry holds every T10.2 feature or a logged omission; dictionary generated | PASS WITH WAIVER | 93 registered, `f6_roll_window` omitted; `reports/features/feature_dictionary.{md,csv}`; `tests/acceptance/test_p10_acceptance.py` checks IDs and core flags against the T10.2 table | D-022 |
| AC-10.2 | Future-injection, import-guard, rebuild-equality tests pass | PASS | `tests/integration/test_future_injection.py` (perturbs pricing rows after t, late-NAV rows, series, capacity values and event `known_at`/`effective_at`/`ended_known_at`); `test_import_guards.py`; `test_features_rebuild.py` | D-023 |
| AC-10.3 | Every registered feature has a unit test | PASS | `test_meta_every_registered_feature_exercised` | |
| AC-10.4 | Core set defined; core non-null ≥ 80% in both markets over the evaluation window, or exceptions listed | PASS WITH EXCEPTIONS | `reports/features/core_coverage.csv` (scorable rows 2010 → DATA_CUTOFF). Exceptions: `f3_constraint_age` (null unless a constraint is active); `f6_lp_med5`, `f6_lp_chg20`, `f6_lp_z` (gold/silver only, missing-aware by spec); `f6_und_rv20_z`, `f6_und_ret5` (US 78%: bond funds have no mapped underlying series) | D-022 |
| AC-10.5 | Availability matrix and EDA; transfer risks noted | PASS | `reports/features/availability_matrix.md`, `feature_eda.md`, `scale_free_check.csv` (32 flagged cells; walkthrough §4) | |

## 3. Deliverables present

| Deliverable | Path | Present |
|---|---|---|
| Code | `src/esw/features/{registry,pit,util,f1_gap … f10_context,build,report}.py` (peers in `f7_demand.py`) | yes |
| Panels | `data/derived/features/features_{us,in}.parquet` | yes (gitignored data) |
| Reports | `reports/features/*` | yes |
| Tests | `tests/unit/test_features.py`, `tests/unit/test_import_guards.py`, `tests/integration/test_future_injection.py`, `tests/integration/test_features_rebuild.py`, `tests/acceptance/test_p10_acceptance.py` | yes |

## 4. Global Definition of Done

- [x] 1 · [x] 2 · [x] 3 · [x] 4 · [x] 5 · [x] 6 (no MI) · [x] 7

## 5. Orchestrator verification checklist

| Check | Result | Notes |
|---|---|---|
| Injection test perturbs events (`known_at`) as well as numeric series | PASS | see AC-10.2 |
| Spot-check `f2_so_chg5` USO 2020-04-17 | N/A | USO shares outstanding are not in the USCF file (I-001): the feature is null for USO, as documented |
| Spot-check `f7_turnover_surge5` SILVERAG 2025-10-08 | PASS | IN:INF769K01KG6: 5-day mean traded value ÷ prior 60-day median recomputed by hand = 7.3546, equal to the stored feature |
| No feature reads `data/derived/labels` | PASS | source scan in the acceptance test |

## 6. Defects found during verification (all fixed; D-023)

Constraint events never ending; NAV-spike one-day look-ahead; unannounced closures visible to calendar features; peer features undefined for small subgroups (D-022); two crash/robustness bugs in F9; hard-coded label floor in F1.

## 7. Sign-off

- Executing agent: Claude Code, 2026-12-03 · User: not required
