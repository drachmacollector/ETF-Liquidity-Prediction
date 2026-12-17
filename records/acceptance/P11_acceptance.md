# P11 Acceptance Report — Evaluation harness, baselines and pre-registration (Part A)

| Field | Value |
|---|---|
| Phase | P11 |
| Prepared by / date | Claude Code session, 2026-12-03 |
| Verified by / date | Same session, 2026-12-03 |
| Git commit evaluated | the P09–P11 commit of 2026-12-03 |
| Overall result | PASS WITH PENDING (AC-11.5: MI-10 requested; defaults kept) → `VERIFIED_WITH_PENDING` |

## 1. Test suite

| Command | Result | Evidence |
|---|---|---|
| `pytest -q` (all, incl. slow and acceptance) | see the P09–P11 progress-log entry | |
| `tests/unit/test_{splits,metrics,event_metrics,bootstrap,leakage_detector,baselines}.py` | 20 passed | hand examples; sklearn cross-check; leaky canary |
| `tests/acceptance/test_p11_acceptance.py` | 3 passed | |
| `ruff check .` / `ruff format --check .` | clean | |

## 2. Acceptance criteria

| ID | Criterion | Result | Evidence | Decision |
|---|---|---|---|---|
| AC-11.1 | Harness implemented; tests pass | PASS | `src/esw/evaluation/{dataset,splits,metrics,bootstrap,events,business,leakage,baselines,report,prereg}.py` | D-026 |
| AC-11.2 | B0–B3 on all development folds with CIs and onset counts | PASS | run `20261203-103713_baselines_dev`; `reports/evaluation/baselines_dev.md`; 80,401 OOF rows, 91 positives, 19 onsets; max OOF date 2019-12-17 (no lockbox row) | |
| AC-11.3 | Best baseline per metric recorded | PASS | PR-AUC B2, Brier B3, log loss B3, event recall at HIGH budget B3 (`best_baselines.json`, pre-registration A5) | D-026 |
| AC-11.4 | Part A complete, hash recorded | PASS | `config/pre_registration.md`; SHA-256 in D-P11-PREREG-A; no ⟨…⟩ left in Part A | D-P11-PREREG-A |
| AC-11.5 | MI-10 done or explicitly skipped by the user | PENDING | MI-10 REQUESTED 2026-12-03; defaults kept and stated as assumptions in A4 | |

## 3. Deliverables present

| Deliverable | Path | Present |
|---|---|---|
| Harness | `src/esw/evaluation/*.py`; CLI `esw evaluate baselines`, `esw prereg` | yes |
| Baseline run | `runs/20261203-103713_baselines_dev/` (OOF predictions, metrics CSVs, best baselines) | yes |
| Report | `reports/evaluation/baselines_dev.md` + reliability figure | yes |
| Pre-registration | `config/pre_registration.md` (Part A), hash in DECISIONS | yes |
| Tests | as in §1 | yes |

## 4. Global Definition of Done

- [x] 1 · [x] 2 · [x] 3 · [x] 4 · [x] 5 · [ ] 6 MI-10 requested (optional MI) · [x] 7

## 5. Orchestrator verification checklist

| Check | Result | Notes |
|---|---|---|
| Every hypothesis has a numeric criterion and a named comparison | PASS | H1–H9 in A6 name B2/B3 and numeric bounds |
| No lockbox-period row used in any P11 run | PASS | `dataset.build` refuses lockbox/India without `frozen=True`; OOF max date 2019-12-17; acceptance test checks dates and market |
| Hash in DECISIONS matches the file | PASS | acceptance test recomputes it; `.gitattributes` keeps the file's bytes |

## 6. Defects found during verification

| Defect | Fixed? |
|---|---|
| Chain-counted alert budget let a constant baseline alert permanently (B0 "won" recall) | yes (D-026: alert days) |
| Best-baseline recall tie resolved by row order | yes (D-026 tie-break) |
| Budget search 97 s per call (pandas group-by per candidate) | yes (vectorised, identical result) |
| Bootstrap weight matrix would need ~1.2 GB | yes (month counts) |
| B1 failed when every test row lacked `|z|` | yes |

## 7. Sign-off

- Executing agent: Claude Code, 2026-12-03
- User: MI-10 (optional) pending; Part A sign-off is part of MI-11 after P13

## Update 2026-12-17

AC-11.5 is now **PASS**: MI-10 was done through the 16 Dec 2026 Mirae Asset review (D-032). P11 status → **VERIFIED**. Part A v1 itself is superseded (D-031); the P11 harness is reused by P16.
