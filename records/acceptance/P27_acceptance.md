# P27 Acceptance Report — Put Together, Checked, Closed

| Field | Value |
|---|---|
| Phase | P27 (plan D-084; D-097, D-098) |
| Prepared | Claude Code, 2026-12-24 |
| Overall result | **PASS**, the user called the project finished on 25 December 2026 (T27.6) |

## 1. Tasks

| ID | Task | Result | Evidence |
|---|---|---|---|
| T27.1 | Dashboard: "Now" with the age of the prices in minutes, contra answer with its table, units needed, US oil and gas ETFs (split between any two dates, daily lines), risk page with the reading of P25; old pages stay | PASS | `app/views/`; `tests/acceptance/test_p27_acceptance.py`. The daily lines of the US funds have no line yet, the first is due on 25 December 2026, 7:15 AM |
| T27.2 | Evening brief unchanged, one new block | PASS | Block from 24 December 2026 on; briefs of older evenings the same letter for letter (own check and reviewer, eleven evenings); one page also on the fullest evenings with a full block (printed, eight evenings) |
| T27.3 | One scorecard over all five logs | PASS | `reports/forward/all_logs.md`, last step of both daily runs; the logs are only read (tested by checksum) |
| T27.4 | Clean copy, all tests, two independent reviewers | PASS | Sections 2 to 4 |
| T27.5 | Report and summary as internal memory, requirement table | PASS | `reports/final/` (sections 6.7 to 6.11, claims C17 to C22; no typed figure; nothing cut off on the two pages, tested); `docs/stakeholder/Requirements_Traceability.md` 1.2 |
| T27.6 | Ask the user whether the project is finished | PASS | Yes on 25 December 2026 (D-100): MI-12, P22, P27 VERIFIED, tag `v3.0-research-complete` |
| | Rule files, cards, live logs unchanged | PASS | `config/` and the logs without a change since the start of the phase |

## 2. Clean copy

New folder, new environment from `uv.lock`; copied were the downloaded files, the stored exam and model runs of P17 and P19, and the live store. 24 December 2026, 4:33 to 4:44 PM.

| Tables | Result |
|---|---|
| Curated, hourly prices, dashboard tables | all the same |
| `data/derived` (prices, chain, labels, targets, signs, value study, P23 to P26) | 129 of 131 the same to nine decimals. The two others (`afternoon/value_now`) hold three NAVs of 23 December that came in after the project's table was made |
| Store of the Indian test years | the same but for two signs that no card uses (I-034). The 27 variants of the breakdown label were left out on purpose |
| Final report | the same text but for the name of the value run |

Not repeated: the exams of P19 (done in P22), the choice of the cards (P17), the downloads. Three old tables in `data/derived/value/` are left over from P20 and used by nothing.

## 3. Independent reviews

Both reviewers are AI assistants separate from the one that built P27. No person has recomputed the figures yet.

| Reviewer | Found | Done |
|---|---|---|
| Figures, own code | Every figure of P23 to P26 in report, summary and pages recomputed, two statements wrong (UNG 31 of 31; two rules told as one); eleven faults of the scorecard, the brief block and the page "Now" on days that have not come yet | All repaired, with tests (D-098, I-055, I-056) |
| Sentences, as quant and product head | 15 must-fix, 25 smaller points, contradictions, states of the requirement table | All 15 and nearly all others repaired |

After the repairs the reviewers did not read the final text again.

## 4. Tests on the final code

711 unit tests passed, 1 skipped (as before); 329 acceptance; 22 integration, among them the rebuild of the data store (alone). None failed. Lint clean. In the clean copy with the final code: 707 unit tests passed, 5 skipped; 39 of 40 acceptance tests of P22 and P27, the one that failed compares the name of the value run, which is another one there. The steps of the evening run were rehearsed without download and without writing a log.

## 5. Known limits

- Pages with real lines of the paper log, the oil and gas log and the corrected chances could not be seen yet; tried with made-up logs only.
- NSE's live fund value cannot be compared with a NAV before tonight.
- P23 stays IMPLEMENTED until five live afternoons in a row (AC-23.4).
