# P24 Acceptance Report — Contra Trade with Prices of the Same Hour, and Creating Units

| Field | Value |
|---|---|
| Phase | P24 (plan D-084, rules D-089, review D-091) |
| Prepared | Claude Code, 2026-12-24 |
| Overall result | **PASS** (all criteria of the phase). The trade itself: **main test not met** |

## 1. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-24.1 | Error of the 3:15 PM estimate reported | PASS | Middle error 2015 to 2023: gold 0.12%, silver 0.17%; 2024 to 2026: 0.12%, 0.24%; storms 0.25%, 0.66%. `reports/contra/contra_tests.md` section 4 |
| AC-24.2 | Rules committed before outcomes | PASS | `config/contra_rule.md`, commit `0bb040e`, first run after it; hash in D-089; never changed since (tested) |
| AC-24.3 | One table "contra position: average earning, cases, worst case, without the storms", both metals | PASS | Same page, section 1 |
| AC-24.4 | Creation rules with sources | PASS | `reference/creation_rules_in.csv`, 18 rows, page and date; five checked by the reviewer |
| AC-24.5 | Independent review | PASS | Own code from the raw files. 2 must-fix points, both repaired (I-046, I-047). The reviewer's repaired figures equal ours: A +276, B +717, C +543 |

## 2. Results

| Rs on Rs 1 lakh, after costs, per episode | 2015 to 2023 | 2024 to 2026 without the storms | Written mark |
|---|---|---|---|
| A: signal in the evening, trade at the next close (main test) | +276 (-193 to +754), 20 of 37 with a gain | +88 (-1,225 to +1,436), 9 of 22 | **not met** |
| B: signal and trade the same day | +717 (+91 to +1,514), 26 of 38 | +1,163 (-432 to +3,220), 13 of 27 | met, not firm |
| C: as B, out when half of the gap is gone | +543 (+76 to +1,246), 26 of 45 | +203 (-512 to +1,280), 9 of 27 | met, not firm |
| Creating units, same hour, metal at 0.28% | below 0 after costs | below 0 after costs | **not met** |

B and C met the mark only after two faults had been repaired, with the results already seen. They gained nothing in 2021 to 2023, once in five episodes since April 2026, and small changes bring the range back to 0. They are not recommended.

## 3. Tests

On the code of the phase: 651 unit tests passed, 1 skipped (as before P24); 277 acceptance; 21 integration, among them the rebuild of the data store. None failed. 20 of the integration tests ran before the repair; they do not use the code of P24. Lint clean. The paper log (D-092) came afterwards with 4 unit tests and 1 integration test of its own; all unit and acceptance tests passed again.

## 4. Known limits

- The future's price at 3:15 PM is an estimate. In silver storms one day in ten is wrong by 3% or more.
- World prices come from one source; the second one shows the same prices and proves only the clock.
- On about 40 to 50 nights of 2023 only the morning ratio is known (I-045).
- 2024 to 2026 were seen before, and were run again after the repair.
- Costs of large ETF sales are scaled up from orders of Rs 1 lakh. MCX's own text on the daily settlement price was not found; the average of the last half hour fits the prices.
- Silver: 7 to 9 episodes until 2023.
- The reviewer is an AI assistant. Not checked by them: the "spot" row of the error table, how the usual premium is built, the final units table after the last repair.
