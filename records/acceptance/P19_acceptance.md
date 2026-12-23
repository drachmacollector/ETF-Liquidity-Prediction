# P19 Acceptance Report — The Held-Out Years, US and India Part 1

| Field | Value |
|---|---|
| Phase | P19 |
| Prepared | Claude Code, 2026-12-23 |
| Overall result | **PASS** for the US years and all Indian held-out months (part 1 and part 2, D-063 and D-066). Passing means the exam was held and reported correctly, not that the ideas passed it |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-19.1 | US run once, frozen settings, hash check in the run README | PASS | `20261223-084731_lockbox_us`, "First and only run", hash `ee10d1e19284…` |
| AC-19.2 | India run once per opening, frozen settings | PASS | `20261223-085302_lockbox_in_part1` (nothing after 30 Jun 2025, tested), then `20261223-092953_lockbox_in_all`, which repeats part 1 exactly |
| AC-19.3 | A line for every pre-registered test except H-TRADE | PASS | `reports/evaluation/lockbox_verdicts.csv`; H-TRADE, H-SIMPLE and H-SELECT included too, as the frozen text asks; both added rules in `added_rules.csv` |
| AC-19.4 | H-WHERE and a plain conclusion | PASS | Report §5: not met, the opposite holds |
| AC-19.5 | Replays for every listed incident with data | PASS | `reports/replays/`, `index.csv`; Oct 2025 and Feb 2026 in India added after part 2 |
| AC-19.6 | Robustness complete, frozen files unchanged | PASS | Annex; hash checked after each run; tests of P17 and P18 compare the frozen code |

## 2. Checks before the opening

- The new code repeated all 78 development forecast files exactly (largest difference 0) and every known money figure.
- The capped copy, cut at 30 June 2023, gave the same forecasts as the normal store (1e-16).
- Independent review, all must-fix points solved (I-019). Both openings rehearsed through the real command.
- Second independent review after the opening: every recomputed figure matches (H-REV, H-BRK, H-DPREM, H-BASIS, H-EXPL, H-TRADE, H-SELECT, H-CARRY); no Indian row after 30 June 2025 in 342 files; 33 frozen hashes unchanged. Five wrong and ten unclear statements in the report were corrected.

## 3. Part 2

- Added rules frozen with pass marks and code hashes before the opening (`config/pre_registration_added_rules.md`, D-067), after a third independent review.
- Fourth review after the opening: recomputed figures match, one doubtful price disclosed (I-020), one wrong claim on waiting withdrawn, eight statements corrected.

## 4. Test counts

527 unit, 217 acceptance and 14 integration tests; none failed, lint clean. Not repeated: `test_rebuild_determinism.py` (rebuilds the whole data store; no data code changed).
