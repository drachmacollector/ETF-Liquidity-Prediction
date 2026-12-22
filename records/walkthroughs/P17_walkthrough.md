# P17 Walkthrough — Money Rules, Forecast Cards, Alert Levels, Part B

| Field | Value |
|---|---|
| Phase | P17 |
| Status at time of writing | See `records/STATUS.md` |
| Period | 2026-12-22 to 2026-12-23 (helpers: trading-cost evidence; forecast models) |
| Author | Claude Code |

## 1. What was completed

| Task | State | In short |
|---|---|---|
| Money 1: metal or futures | Done | Daily rule `esw.trading.gold_switch`, one signal per contract, in the daily monitors |
| Money 2: trades | Done | Rule for dear ETFs `esw.trading.dear_etf`; prediction models dropped |
| Money 4: buyers | Done | `esw.trading.buyers`: cheapest fund, waiting |
| T17.1 Cards | Done | Points card for every question and horizon, reasons included |
| T17.2 Trees | Done | 0 adopted |
| T17.3, T17.4 Confirmation, report | Done | Run `20261222-193050_models_dev` |
| T17.5 Alert levels | Done | Per market and horizon, in settings |
| T17.6 Trade signal | Changed | Fixed rule in place of a model (D-056) |
| T17.7 Part B | Done | `config/pre_registration.md`, frozen on 23 Dec 2026 after the user's approval (D-P17-PREREG-B) |

## 2. Findings

F29 to F38 in `records/FINDINGS.md`.

| Question | Old mark | Now | From 2021 |
|---|---|---|---|
| Gold fund, % a year | 1.75 | 2.2 (careful 1.8) | 1.5 (careful 1.0), was 0.2 |
| Trade, Rs 10 lakh, bps | +19 | +76 (-8 to 160), 21 trades | 3 trades |
| Gap closes in 5 days, India gold and silver, PR-AUC | 0.696 | 0.798 | 0.754 against 0.701 |
| Breakdowns warned at HIGH, India | 37 of 141 | 66 of 141 | 15 of 22, same as before |

The trade marks are not on equal terms: the new figure counts interest on the sale money (about 44 bps) and uses contracts that fit the order.

## 3. Checks made

- Forecast figures recomputed from the stored forecasts: equal.
- Signals recomputed with the data cut off at three dates: no earlier value changed.
- Every money rule: real prices, contracts that fit the order, dearer costs, later action, settings chosen on earlier years only.

## 4. Decisions

D-055 (gold rule), D-056 (trade rule), D-057 (`.gitignore`). H-FUND, H-TRADE and H-SELECT changed in Part A with the user's approval (D-P17-PREREG-B).

## 5. Deviations and limits

| Item | Effect |
|---|---|
| Half-spread of MCX gold and cost of metal have no source | Largest open point; the high case leaves 0.4% a year from 2021 |
| About 3,400 money settings and 1,374 forecast settings were tried | Development figures flatter |
| Confirmation years were visible while working | They are weaker evidence than planned |
| Breakdown card: no gain on 2021 to 2023, worse than B3 for gold and silver alone | B3 is shown beside it |
| No models for changes on normal days, `y_comp`, `rev_full` | Not needed for any test |
| Chance to confirm on the held-out years | Gold rule 70 of 100 at a true 2% a year, 20 at 1%; trades about 50 at 80 bps |

## 6. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Model of the trade gain from several signals | Dropped: unstable |
| Closing forecast as a trade filter | Dropped: no help |
| The ETF's own dearness inside the gold rule for holders | Dropped: no help |
| Trees, pooling with US or other Indian funds, adjusted probabilities | Dropped: no gain |

## 7. Requirements delivered

R01, R04, R10, R12, R13, R14, R17, P01, P05 (forecasts for 1, 3 and 5 days, signals, points and reasons, results as they are, alert levels).

## 8. How to reproduce

`esw study gold-switch` (1 min), `esw study money-rules` (1 min), `esw models dev` (10 min), `esw prereg-b --models-run 20261222-193050_models_dev`.

## 9. Handoff

P18 explains the frozen cards and rules. Before MI-11, offer the user to open the held-out years in two parts (D-054).
