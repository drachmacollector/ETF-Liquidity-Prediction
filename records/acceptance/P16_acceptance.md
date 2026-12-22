# P16 Acceptance Report — Evaluation and Trading Harness, Pre-Registration

| Field | Value |
|---|---|
| Phase | P16 |
| Prepared | Claude Code, 2026-12-22 |
| Overall result | **All criteria pass on the tests; verification waits for the user's confirmation of D-052** |

## 1. Tests

All tests were run on 22 Dec 2026 in parallel groups, counts in section 3. Lint is clean.

## 2. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-16.1 | Four-way split with guards | PASS | Every question refuses held-out rows; last dates in `tasks.json` |
| AC-16.2 | Trading backtest with costs and ranges | PASS | Toy cases; costs add up; one open trade per fund; nothing ends in a held-out year |
| AC-16.3 | Simple methods on every target and horizon | PASS | 114 questions, 4 trade rules, 5 holding times |
| AC-16.4 | Report with ranges and counts | PASS | `reports/evaluation/baselines_dev_v2.md`, `baselines_dev_v2_all.md` |
| AC-16.5 | Part A v2 complete, hash recorded, v1 archived | PASS, provisional | User approved, then said the questions were hard to follow (D-052) |

## 3. Final test counts

417 unit, 154 acceptance and 15 integration tests passed; none failed.
