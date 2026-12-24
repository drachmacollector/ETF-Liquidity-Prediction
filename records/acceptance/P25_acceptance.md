# P25 Acceptance Report — Risk Screen and Alarm, Second Version

| Field | Value |
|---|---|
| Phase | P25 (plan D-084, rule D-095, review D-096) |
| Prepared | Claude Code, 2026-12-24 |
| Overall result | **PASS** (all criteria of the phase). The three written marks: **not met** |

The plan gave tasks and a way to judge, no numbered criteria. These were taken from the plan and the user's task before the test.

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-25.1 | Data check first | PASS | Cases equal the exam (43,978; F82 reproduced); live store gives the same outcomes; old NAV behind 8 of 51 breakdowns since 2024 (I-053) |
| AC-25.2 | Rule and marks committed before any result | PASS | `config/screen_rule.md`, commit `6367568`, tested against the time of the first run |
| AC-25.3 | How often a breakdown follows HIGH and WATCH, by metal, calm and tense, storm and outside | PASS | Page, section 1 |
| AC-25.4 | Correction with nothing but what was known on the day | PASS (reported) | Section 2; turning later outcomes round changes no earlier chance (test) |
| AC-25.5 | Card learned again, one stretch left out at a time, same cases | PASS (reported) | Sections 2 and 3 |
| AC-25.6 | Versions of the alarm counted | PASS (reported) | Section 5 |
| AC-25.7 | Events counted beside fund-evenings; checks that can make the result worse | PASS | Sections 3 and 4 |
| AC-25.8 | Frozen cards, rule files and live logs unchanged | PASS | `tests/acceptance/test_p25_acceptance.py`, tests of P23 and P24 |
| AC-25.9 | Independent review with own code from the raw files | PASS | Every recomputed figure the same; six must-fix points on wording and missing figures, all closed |

## 2. Results against the written marks

| Mark | Version chosen by the rule | Result |
|---|---|---|
| 1. Honest within 5 points in four cells | +14, +13, +19, -9 | **not met** |
| 2. Half the false HIGH evenings and warnings outside the storms | 213 → 193, 111 → 99 | **not met** |
| 3. No storm warning lost | 29 → 18 of 40 | **not met** |
| Relearned card beats the correction | not in gold, range includes 0 | no |
| Alarm version | none with half the false alarms and nothing lost | no |

Found after the result, not a mark: HIGH only in a tense market, 213 → 88 false evenings, 111 → 77 false warnings, 29 of 29 storm warnings kept.

## 3. Tests

On the final code: 688 unit tests passed, 1 skipped (as before); 300 acceptance; 22 integration, among them the rebuild of the data store (alone). None failed. Two old tests that list the files allowed in `config` had to learn the new rule file. Lint clean.

## 4. Known limits

- Two storms; a second look at used years.
- PRESSURE was itself found after both storms had been seen (D-072).
- Not refitted by the reviewer: gold and silver learned apart, table by size and age, three market states, the pulls of 2 and 10 months.
- After the review only what it asked for was changed. The new tables equal its figures; it did not read the final text again.
- The first live line of the trial log is due with the evening run of 24 December 2026.
- The reviewer is an AI assistant.
