# P21 Acceptance Report — Daily Brief, Dashboard, Scorecard

| Field | Value |
|---|---|
| Phase | P21 (scope of D-070 and D-075) |
| Prepared | Claude Code, 2026-12-23 |
| Overall result | **PASS** |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-21.1 | The daily chain runs end to end in under 15 minutes | PASS | Windows task started for real on 23 Dec 2026, 18:11: finished 18:16:44 with download, log check, brief, scorecard, commit and push (4 min 54 s). `esw daily --no-update` alone: 17 to 20 seconds |
| AC-21.2 | Brief and signal sheet with signals, track record, reasons, price chain, futures; only what was known that evening | PASS | `outputs/samples/` (22 Jul 2024, 8 Oct 2025, 30 Jan 2026, 22 Dec 2026). Five past evenings stay the same letter for letter when all later data are removed; the record equals the one page; 69,749 chances equal the exam; the 200 fullest of 733 briefs fit on one page |
| AC-21.3 | Every dashboard view opens, with risk screen, Mirae page and US page | PASS | Ten pages on three evenings each, every evening button, every choice of a fund, every button of the price chain (tests and a real browser) |
| AC-21.4 | Live log runs and is committed; scorecard works | PASS | `esw report forward`; judges the calls since 17 Nov 2026 like the value study (15 of 15, all written late). No line in time yet: the first live evening is the data of 23 Dec 2026 |
| AC-21.5 | Wording scan, disclaimer everywhere, MI-12 part A | PASS, MI-12 part A requested | Scan over briefs, sheets, tables and all pages; "candidate" beside every buy or switch. The user's own reading (MI-12) is asked for and changes only words |
| AC-21.6 | Price chain page for any date and window | PASS | Eight random funds and windows add up; printed points add up to the printed total; impossible dates give a clear message |

Changed against the phase plan (D-075): no US brief and signals, no separate `forward_log.csv`, incident replay replaced by "any evening since 2024".

## 2. Independent reviews

Two reviewers, 9 must-fix points each, all done; see the walkthrough §5. The figures reviewer looked again: the nine points are right; six smaller ones found (wrong fund named as the dearest, one number for silver that was for both metals, F74 one evening short) and corrected. Accepted: frozen sentences with "usual swings", duty table of 2018 to 2021 (I-029).

## 3. Tests

601 unit, 250 acceptance, 15 integration; none failed, 1 skipped (part 2 is open), lint clean. This time with `test_rebuild_determinism.py`, because the calendar code changed: two rebuilds give the data store exactly as before.

## 4. Checked by hand

- Brief of 8 October 2025 against the tables of that evening: same calls, same alarm, nothing from later days.
- Every page looked at in a browser, at 1440 and 1366 pixels; phone width looked at by the second reviewer (readable, wide tables scroll).
- Signal card of SILVERAG, 26 November 2026, read aloud: action, horizon, record and risk are clear.

## 5. Known limits

- No live line of the new signals has been judged yet. First judgement after 20 calls in 5 events.
- Import duty is kept by hand; the daily run asks after a Budget and after common jumps of gold and silver.
- The breakdown chance is far too high for gold; shown with its record.
- The dashboard must be restarted after a change of its code; new data are picked up by themselves.
