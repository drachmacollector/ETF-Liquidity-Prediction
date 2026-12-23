# P23 Acceptance Report — The Afternoon Signal

| Field | Value |
|---|---|
| Phase | P23 (plan D-084, rule D-086) |
| Prepared | Claude Code, 2026-12-24 |
| Overall result | **PASS for everything that can be tested today; AC-23.4 (five live afternoons) is pending** |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-23.1 | Price store rebuilt twice with the same result; difference to NSE reported | PASS | `tests/acceptance/test_p23_acceptance.py`; `reports/afternoon/afternoon_tests.md` section 5: last price within 0.2% of NSE's close on 91% of 17,599 fund-days |
| AC-23.2 | Rule committed before any outcome of E1 | PASS | Rule file in commit `8ef3e10`, 23 December 2026, 11:50:21 PM; first test run 11:50:55 PM; hash in D-086; never changed since |
| AC-23.3 | E1 to E3 reported whatever they are | PASS | E1 met, E2 met, E3 met (reviewer: same episode count 14 of 16, sums 2.5% and 4.7% apart); also the weak checks: opening price +365, no gain from speed there |
| AC-23.4 | Five afternoons in a row written and pushed before 3:30 PM | **PENDING** | Windows task "ESW afternoon" installed, first run 24 December 2026, 2:32 PM. 25 December is a holiday; the fifth afternoon is 31 December 2026 at the earliest. The whole run was rehearsed as the task starts it: 21 seconds |
| AC-23.5 | `monitors.csv` and the hashes of the frozen files unchanged | PASS | Test compares with the tag `fallback-2026-12-23`: config, trading, value, monitors and models unchanged except for the new rule file; old lines of the log identical |
| AC-23.6 | Independent review done, must-fix points closed | PASS | One reviewer, own code, from the raw NSE files. 3 must-fix points: two corrected, one (price limits) stated with its effect (D-087, I-039, I-040) |

## 2. Main result

Bought instead of the dear fund, Rs 1 lakh, after trading costs, sold after 20 trading days, 2010 to 2023, same 193 purchases:

| | On average | Better in |
|---|---|---|
| Same afternoon | +Rs 2,042 (range 1,617 to 2,474) | 53 of 56 episodes |
| Next day's close | +Rs 1,110 (709 to 1,515) | 49 of 56 |
| Same afternoon, closing half hour taken out of the signal (20% or 35% of the money) | +Rs 1,848 or +Rs 1,430 | 57 of 63, 57 of 65 |

## 3. Tests

636 unit tests passed, 1 skipped (part 2 is open); 266 acceptance; 21 integration, among them the rebuild of the data store (18 tables exactly as before). None failed. Lint clean.

## 4. Known limits

- Silver: 2 episodes in the test years. Nothing is proven there.
- No signal since 4 February 2026. The first judgement (10 live episodes) can take years.
- The test used the day's average price and the close, not prices of 2:15 PM. Real hourly prices exist only for 2024 to 2026, which are used up: 8 episodes.
- Thin funds: Rs 1 lakh is realistic, Rs 10 lakh often is not (reviewer: with high costs the switching holder keeps Rs 594 instead of Rs 1,563).
- The reviewer is an AI assistant. Not checked by them: live run, scorecard, value estimate.
- Prices from Yahoo and NSE's page are for research only.
