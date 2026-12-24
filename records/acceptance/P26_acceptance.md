# P26 Acceptance Report — US Oil and Gas ETFs: Spot against Future

| Field | Value |
|---|---|
| Phase | P26 (plan D-084, rules D-093, review D-094) |
| Prepared | Claude Code, 2026-12-24 |
| Overall result | **PASS** (all criteria of the phase). Forecast: UNG met, USO 2020 to March 2024 not met. Pair trade: **not met** |

The plan named three questions and no criteria. These were taken from the plan and the user's task before the exam.

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-26.1 | Data check first; clock and contract dates of every source against a second one | PASS | Yahoo against the agency (same to the cent after 2010); both against the funds' NAVs; archive copies against agency and Yahoo; Brent dates against BNO's NAV. `tests/acceptance/test_p26_acceptance.py` |
| AC-26.2 | Rule and marks committed before 2020 to 2026 was opened | PASS | `config/oilgas_rule.md`, commit `9fae146`, first exam run after it; hash in D-093, tested |
| AC-26.3 | Exact split for USO, BNO and UNG that adds up | PASS | Less than one cent on $100 for 200 pairs of days per fund. The mark "rest below 0.5% in every full year" is met for USO (11 of 11), not for UNG (12 of 15, at most 0.8%) |
| AC-26.4 | How far behind in 20 trading days, and how often right | PASS (reported) | Page, section 3 |
| AC-26.5 | Pair after spreads and borrowing fees, same closing time, trade a day after the decision | PASS (reported) | Page, section 4 |
| AC-26.6 | Without spring 2020, oil and gas apart, episodes counted | PASS | Same page |
| AC-26.7 | Old logs, rules and frozen files unchanged | PASS | Tests of P23 and P24 |
| AC-26.8 | Independent review with own code from the raw files | PASS | Four must-fix points, all closed (D-094) |

## 2. Results against the written marks

| Test | Result | Mark |
|---|---|---|
| UNG, January 2020 to March 2024 | error 0.54 against 3.90; 31 of 31 warnings came true | a met, b met |
| USO, January 2020 to March 2024 | 2.21 against 2.99; 3 of 3 | a **not met**, b met on 3 cases only |
| USO, from April 2024 | 0.35 against 1.43; no warning of 1% | a met, with the limit in D-094; b no case |
| BNO, from August 2023 | 0.30 against 0.86; no warning of 1% | a met; b no case |
| UNG, from April 2024 | 1.18 against 3.98 | 8 cases, not judged |
| Pair, three rules, oil and gas | range includes a loss everywhere | **not met** |

## 3. Tests

On the final code: 675 unit tests passed, 1 skipped (as before); 290 acceptance; 1 integration test (the rebuild of the data store, alone). The other 21 integration tests ran before the repairs of the review; they do not use the code of P26. None failed at the end. Two old tests that list the files allowed in `config` had to learn the new rule file. Lint clean.

## 4. Known limits

- Spreads and borrowing fees of earlier years are not public; today's are used. Not checked by the reviewer.
- After April 2024 contract prices exist only where the archive has a copy. For gas these are 8 months.
- For Brent the change of contracts cannot be checked against contract prices.
- The yearly returns of the funds and the crash of 2020 were known before the rule was written.
- The reviewer is an AI assistant.
