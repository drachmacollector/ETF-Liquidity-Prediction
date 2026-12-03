# P09 Acceptance Report — Labels: dislocation episodes and targets

| Field | Value |
|---|---|
| Phase | P09 |
| Prepared by / date | Claude Code session, 2026-12-03 |
| Verified by / date | Same session (fresh review of the previous session's uncommitted P09 work), 2026-12-03 |
| Git commit evaluated | the P09–P11 commit of 2026-12-03 |
| Overall result | PASS WITH WAIVERS (AC-09.3 for UNG 2009: D-021) |

## 1. Test suite

| Command | Result | Evidence |
|---|---|---|
| `pytest -q` | all pass (see P11 acceptance for the final count) | session log 2026-12-03 |
| `pytest tests/acceptance/test_p09_acceptance.py tests/unit/test_episodes_synthetic.py tests/unit/test_import_guards.py -q` | pass | 11 synthetic tests incl. the freeze-equivalence test (T09.2) |
| `ruff check .` / `ruff format --check .` | clean | |

## 2. Acceptance criteria

| ID | Criterion | Result | Evidence | Decision |
|---|---|---|---|---|
| AC-09.1 | Synthetic tests and import guard pass | PASS | `tests/unit/test_episodes_synthetic.py` (9 spec cases + freeze equivalence + structural release); `tests/unit/test_import_guards.py` | |
| AC-09.2 | Labels, episodes, triggers and all variants for both markets | PASS | `data/derived/labels/{daily_labels,episodes,secondary_triggers}.parquet`; 27 variants under `variants/`; run `20261203-095721_labels` and its rerun | |
| AC-09.3 | USO 2020, UNG 2009, LQD 2020 detected within ±10 trading days | PASS WITH WAIVER | USO onset 2020-04-07 (−9 td), LQD 2020-03-09 (in window); UNG onset 2009-08-07, 22 td after 7 Jul (July crossings isolated) | D-021 |
| AC-09.4 | Event-count gate evaluated | PASS | US dev 72 onsets, 4 groups, 12 years (≥ 40/3/6); US lockbox 30 (≥ 20); India 277; `reports/labels/event_counts.csv` | |
| AC-09.5 | Linking report; unmatched incidents explained | PASS | `reports/labels/incident_linking.csv` (`reason_if_unmatched`); 12 of 24 incidents linked; unmatched: no NAV/excluded (EGPT, TVIX, ASHR, RSX/ERUS, WEAT), scale undefined (UNG 2007/May 2009, GREK 2015), near misses (gold EFP 2020, SLV 2021, SLV Oct 2025, metals Jan 2026) | D-024 |
| AC-09.6 | Label card | PASS | `reports/labels/label_card.md` with figures | |

## 3. Deliverables present

| Deliverable | Path | Present |
|---|---|---|
| Code | `src/esw/labels/{episodes,targets,build,report}.py` (secondary triggers and linking live in `build.py`) | yes |
| Labels and variants | `data/derived/labels/**` | yes (gitignored data) |
| Reports | `reports/labels/label_card.md`, `event_counts.csv`, `incident_linking.csv`, `variant_event_counts.csv`, `anchor_refinements.csv`, `figures/` | yes |
| Tests | `tests/unit/test_episodes_synthetic.py`, `tests/unit/test_import_guards.py`, `tests/acceptance/test_p09_acceptance.py` (targets tested inside the synthetic file) | yes |

## 4. Global Definition of Done

- [x] 1 Deliverables exist · [x] 2 Tests and lint pass · [x] 3 All criteria evaluated · [x] 4 Report and walkthrough · [x] 5 Records updated · [x] 6 No MI required by P09 · [x] 7 Committed (D-003)

## 5. Orchestrator verification checklist

| Check | Result | Notes |
|---|---|---|
| Event-count table read, gate decision confirmed | PASS | 72 / 30 / 277; positive rate of `y` 0.28% (US dev), 0.20% (lockbox), 1.28% (India) |
| Three random episodes inspected on a premium plot | PASS | `reports/labels/figures/` (seeded picks from three groups); onset is the first threshold crossing of a persistent run |
| No file in `esw/features` imports `esw.labels` | PASS | import-guard test |

## 6. Defects found during verification

| Defect | Issue / decision | Fixed? |
|---|---|---|
| Operational-event linking matched instrument IDs by substring | — | yes (split on `;`) |
| `esw build labels` command, label card, anchor refinement missing | — | yes |
| Positive rate column repeated the US dev value for every period | — | yes (per period) |
| Calendar end date depended on the run day; `esw rebuild` deleted the store before failing | D-025 | yes |
| Acceptance test cited an unrecorded decision (D-021) | D-021 | yes |

## 7. Sign-off

- Executing agent: Claude Code, 2026-12-03
- User: not required for P09 (MI-08 is a P12 entry condition, D-016)
