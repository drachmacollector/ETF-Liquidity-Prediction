# P18 Acceptance Report — Every Signal Explains Itself

| Field | Value |
|---|---|
| Phase | P18 |
| Prepared | Claude Code, 2026-12-23 |
| Overall result | **OPEN**: AC-18.5 waits for the user's answers (D-060, D-061) |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-18.1 | Reasons for every development forecast | PASS | Nine tables compared row by row with the frozen run; trees: stored contributions (D-059) |
| AC-18.2 | Tags and past cases; none from the future | PASS | `tests/unit/test_explain.py`, `tests/acceptance/test_p18_acceptance.py` |
| AC-18.3 | Price-chain text for every complete Indian gold or silver fund-day | PASS | 45,004 of 45,004 |
| AC-18.4 | Development report with agreement, comparison and five cases | PASS | `reports/explain/explain_dev_report_v2.md` |
| AC-18.5 | Appendix frozen, MI-11 requested, P19 blocked on the user | OPEN | Draft and request written |

## 2. Test counts

484 unit and 205 acceptance tests passed on 23 Dec 2026, none failed; lint is clean. Integration tests: see below.
