# P17 Acceptance Report — Money Rules, Forecast Cards, Alert Levels, Part B

| Field | Value |
|---|---|
| Phase | P17 |
| Prepared | Claude Code, 2026-12-23 |
| Overall result | **OPEN**: everything passes except the freeze of Part B, which waits for the user's approval |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-17.1 | Cards for every question, horizon and fund group, with points and reasons | PASS | `config/model_configs/`, run `20261222-193050_models_dev` |
| AC-17.2 | Trees tested, adoption decided per question | PASS | None adopted; `adoption.csv` in the run |
| AC-17.3 | Alert levels and trade signal set, Part B hash recorded | OPEN | Levels in settings; trade signal is a fixed rule (D-056); Part B drafted |
| AC-17.4 | Development report with ranges, simple methods, trading results, signal evidence | PASS | `reports/models/model_dev_report_v2.md`, `reports/trading/gold_switch_dev.md`, `money_rules_dev.md`, `reports/features/feature_evidence.md` (P15, unchanged) |
| AC-17.5 | No held-out row used; same result when repeated | PASS | Last dates checked in every forecast file and trade; repeat test passes |

## 2. Test counts

459 unit, 182 acceptance and 15 integration tests passed on 23 Dec 2026; none failed. Lint is clean; the exploration scripts in `notebooks/p17_exploration/` have lighter rules.
