# P18 Acceptance Report — Every Signal Explains Itself

| Field | Value |
|---|---|
| Phase | P18 |
| Prepared | Claude Code, 2026-12-23 |
| Overall result | **PASS**: appendix frozen on 23 Dec 2026 with the user's approval (D-P18-PREREG-EXPL) |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-18.1 | Reasons for every development forecast | PASS | Nine tables compared row by row with the frozen run; trees: stored contributions (D-059) |
| AC-18.2 | Tags and past cases; none from the future | PASS | `tests/unit/test_explain.py`, `tests/acceptance/test_p18_acceptance.py` |
| AC-18.3 | Price-chain text for every complete Indian gold or silver fund-day | PASS | 45,004 of 45,004 |
| AC-18.4 | Development report with agreement, comparison and five cases | PASS | `reports/explain/explain_dev_report_v2.md` |
| AC-18.5 | Appendix frozen, MI-11 requested, P19 blocked on the user | PASS | Hash `135bb4c8a7b3…`; MI-11 requested; P19 BLOCKED_ON_USER |

## 2. Test counts

489 unit, 205 acceptance and 14 integration tests passed on 23 Dec 2026, none failed; lint is clean. One integration test was not repeated: `test_rebuild_determinism.py` rebuilds the whole data store, and P18 changed no data or pipeline code. Final run of the explanations: `20261223-063714_explain_dev`.
