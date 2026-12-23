# P23 Walkthrough — The Afternoon Signal

| Field | Value |
|---|---|
| Phase | P23 |
| Status | IMPLEMENTED; VERIFIED after five live afternoons (AC-23.4) |
| Period | 2026-12-23, late evening, to 2026-12-24 |
| Author | Claude Code (helper: one independent reviewer) |

## 1. What was completed

| Task | In short |
|---|---|
| T23.1 price store | `esw.ingest.yf_hours`: 39 funds, hourly since January 2024, 5-minute bars since 28 September 2026, world gold, silver, rupee. Raw copies are never overwritten |
| T23.2 source check | Within 0.2% of NSE's close on 91% of fund-days. The "fault in the 5-minute gold prices" was a fault of the old script (I-041) |
| T23.3 rule | `config/afternoon_rule.md`, committed first |
| T23.4 tests | `esw.afternoon.run`, `tables`, `report`; page `reports/afternoon/afternoon_tests.md` |
| T23.5 value at 2:15 PM | Middle error 0.2% gold, 0.4% silver, 1.4% silver in the storms. Shown with its error, decides nothing |
| T23.6 live run | `scripts/afternoon_log.py`, task "ESW afternoon" at 2:32 PM, guide `docs/operations/AFTERNOON.md` |
| T23.7 scorecard | `reports/forward/afternoon_scorecard.md` |
| T23.8 | Tests, review, records |

## 2. Results

F95 to F101. In one sentence: when a gold ETF was 1.5% dearer than usual against the others, another one did better in 53 of 56 episodes of 2010 to 2023, by about Rs 1,100 (a day later) to Rs 2,000 (same day) on Rs 1 lakh.

## 3. Surprises

- **Better than expected**, so it was looked at with suspicion. The reason found: the day's average price contains the closing half hour, the hour of the purchase. Without it the figure is up to a third smaller, and still clearly positive.
- **The next morning is nearly as good as the same afternoon** (+1,902 at the opening price). Expensive is waiting for the next close (F97). An idea, not proof.
- **Which other fund one takes hardly matters.** The biggest one is as good (F98).
- **NSE's page answers scripts now**, with live fund value, bid and ask (D-085).

## 4. Decisions and deviations from the plan

D-085 to D-087. Price per gram of metal instead of price against yesterday's NAV; other fund chosen by level, distance from usual and costs; no case left out because of later NAVs.

## 5. Independent review

Own code, from the raw NSE files: all 197 cases the same, sums the same. Three must-fix points: compare the same purchases (2,042, not 2,183), price limits not checked by the code, doubled costs were no stress test. All answered in D-087.

## 6. Better alternatives considered

- Buy at the next opening; always take the biggest fund: both seen after the result, so only noted.
- NSE's page as the main price source: kept as the second one, because the tests used Yahoo's prices of 2:15 PM.

## 7. Requirements delivered

G1: which fund is dear now, said while one can act. G3: rupees saved, with cases and range. G6: rule, record and scorecard. For Mirae: GOLDETF and SILVERAG stand in every message.

## 8. How to check it yourself

After 2:40 PM on a trading day open `outputs/forward_log/afternoon.md`. Tests: `reports/afternoon/afternoon_tests.md`. Again from the start: `python -m esw.afternoon.run`, then `python -m esw.afternoon.report`.

## 9. For the next phase

P24 can use the price store and `esw.afternoon.value_now.rupee_price`. The minute prices of world metal start in October 2026 only; for older years Dukascopy is needed. NSE's page gives bid and ask of a fund during market hours (`esw.ingest.nse_now`).
