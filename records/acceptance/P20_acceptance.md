# P20 Acceptance Report — What the System Is Worth to Mirae

| Field | Value |
|---|---|
| Phase | P20 (scope of D-068 and D-070; criteria in section 1a of the phase document) |
| Prepared | Claude Code, 2026-12-23 |
| Overall result | **PASS** |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-20.1 | Premium call from the frozen exam forecasts, cases and events, per fund, every wrong call, simple rule beside it | PASS | `value_annex.md` §1: 368 calls, 39 events, 94%; 21 wrong calls listed; plain rules 87% and "all of it goes". Recomputed in `test_ac_20_1` without the package |
| AC-20.2 | Market alarm: every spell and break, false alarms, simple alarms, what was chosen after looking | PASS | §2: 12 times on, 3 right, 6 false, 3 with or after a break; 3 breaks missed; 2014 to 2023 shown; asterisk on the page |
| AC-20.3 | Rupees at average prices, checked in later prices, per fund, actions with their result | PASS | §3; recomputed in `test_ac_20_3` |
| AC-20.4 | Price chain exact for any fund and dates | PASS | `test_ac_20_4`; `esw value chain FUND FROM TO` |
| AC-20.5 | Signals logged before the outcome is known | PASS | 50 days of `market_alarm`, 15 premium calls since 17 Nov 2026, all marked as backfilled; first live evening is 23 Dec 2026 |
| AC-20.6 | One page, annex, wording scan, disclaimer, independent review | PASS | `reports/value/`; all six must-fix points and nine should-fix points handled (D-073) |

## 2. Independent review

- All 15 groups of figures on the page recomputed from raw tables: all match. No look into the future in signals, limits, forecasts or fund choice.
- Six must-fix points, all about meaning, solved in D-073: old NAV of days when London was closed, storms shown apart, both sides of the comparison with rivals, episodes and single purchases, tax, record of 2014 to 2023.
- The reviewer could not run the live path on shortened data. Done afterwards: on data cut at 26 November 2026 it writes the same 29 lines as on all data.

## 3. Tests

555 unit, 223 acceptance, 14 integration; none failed, 1 skipped (part 2 is open), lint clean. Not repeated: `test_rebuild_determinism.py` (rebuilds the data store; no data code changed).

## 4. Known limits

- The pressure signal was picked after October 2025 and January 2026 had been seen, and warned of nothing in 2014 to 2023. Only live days can prove it.
- 64% of the money lies in two storms; since April 2026 the market is calm.
- I-020 (one MCX file of 30 January 2026) stays open; it touches only a dropped trade.
