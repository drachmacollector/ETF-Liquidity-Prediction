# P22 Acceptance Report: Checks, Two-Page Summary, Final Report

| Field | Value |
|---|---|
| Phase | P22 (scope changed by the user: no deck now, D-078) |
| Prepared | Claude Code, 2026-12-23 |
| Commit evaluated | d76b2ef |
| Overall result | **PASS**, signed off by the user on 25 December 2026 (MI-12 part C, D-100) |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-22.1 | Clean rebuild gives the same tables and results | PASS | Section 2 |
| AC-22.2 | Report complete, every table and figure traced, audit of at least 20 figures | PASS | `reports/final/Technical_Report.md`; `traceability.csv` (figure, exact value, file, place); a typed number stops the build; about 60 figures and tables recomputed by a reviewer (section 3) |
| AC-22.3 | Summary complete, every claim backed by the report | PASS without the deck (D-078) | `reports/final/Summary_2page.pdf`, two pages; 16 claims with source and limits in section 2 of the report |
| AC-22.4 | Every requirement has a final state with evidence | PASS | `docs/stakeholder/Requirements_Traceability.md` section 4: 31 rows; 1 not delivered (B02), 1 postponed (B04) |
| AC-22.5 | Readiness list complete, sign-off recorded | PASS | [`P22_readiness_checklist.md`](P22_readiness_checklist.md); MI-12 part C done on 25 December 2026 |

## 2. From scratch (AC-22.1)

Clean copy of the project in another folder, new environment from `uv.lock`, only the downloaded and staged files copied, 23 December 2026, 9:25 to 9:52 PM.

| Step | Result |
|---|---|
| Raw files against the checksum written at download | 8,383 of 8,383 the same |
| `rebuild`, `build pricing`, `chain`, `labels`, `targets`, `features`, `explain dev` | 60 of 60 tables the same, content hash |
| Store of the Indian test years | 31 of 32 the same. The other differs in two signs that no card and no rule uses (I-034) |
| Exam US, repeated | 90 of 90 tables the same to the ninth decimal |
| Exam India, repeated | 116 tables the same, among them all forecasts, trades, warnings and verdicts. 4 tables of explanations differ in tags and names of similar incidents, for the reason of I-034 |
| Value study, repeated | 39 of 39 tables the same |
| Unit tests in the copy | 618 passed, 4 skipped |

Not repeated: the 27 variants of the breakdown label (half an hour, only for one table of the annex), the choice of the cards on the older years (P17; its stored forecasts were copied), the download itself. The repeated exams were started with the logged reason "to compare the results; nothing is chosen from it".

## 3. Independent reviews

Two reviewers, both AI assistants separate from the one that wrote the texts. **No person has recomputed the figures yet.**

**Figures**, own code, most of it straight from the raw NSE and AMFI files. All calculations agree, among them: all 24,207 rows of prices and NAVs since 2024, 368 calls with 347 right, all 12 alarms and 6 breaks, Rs 2,855 and 6,767 crore, 11 of 11 episodes, the price chain, the 17 contract changes, 1,952 of 1,974 US gaps, the contra trades. What was wrong or too strong, and is corrected (D-081):

1. Rs 3,950 crore behind metal: wrong yardstick, now Rs 3,190 crore (I-037).
2. "The only lasting breakdown of Mirae's funds": true for gold and silver only; the overseas funds had 19.
3. Two different measures under the name "half gone".
4. "None of 33" was 1 of 34 (I-038).
5. "Better than the best simple method": than the one that was best before 2024.
6. "Evenings" at HIGH are cases: one fund on one evening.
7. Eight smaller points on wording, months, rounding and what is left out.

**Claims**, every sentence against code and records: 15 must-fix points, all accepted (D-080, I-036). Requirement table and comparison of the specification with the code by the same reviewer.

## 4. Tests

621 unit, 261 acceptance, 15 integration; none failed, 1 skipped on purpose (part 2 is open). Lint clean. The test that rebuilds the data store twice ran in the clean copy.

## 5. Documents against code

Specification section 15 lists the signals added since P20 and eight places where the build differs from the text. The feature dictionary equals the code (129 features). All commands named in the runbook exist. README, index, user guide, model card and data card are up to date.

## 6. Known limits

- The live test had no evening yet when this was written: the first one is the data of 23 December 2026, logged at 11:30 PM.
- The deck does not exist (D-078).
- Costs of large orders, tax, and Mirae's own data are not covered.
