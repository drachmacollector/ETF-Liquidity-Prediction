# P19 Walkthrough — The First Exam on Unseen Years

| Field | Value |
|---|---|
| Phase | P19 |
| Status at time of writing | See `records/STATUS.md` |
| Period | 2026-12-23 |
| Author | Claude Code (helpers: replays; independent review before and after) |

## 1. What was completed

| Task | State | In short |
|---|---|---|
| I-017, cap at 30 June 2025 | Done | A copy of the data that ends there; the normal store refuses later Indian rows (D-064) |
| T19.1 Forecasts | Done | US 2020 to Nov 2026, India Jan 2024 to Jun 2025, one run each |
| T19.2 Tests and robustness | Done | `lockbox_annex_v2.md` |
| T19.3 Replays | Done | 14 files; two Indian incidents of part 2 stay closed |
| T19.4 Where it works | Done | The opposite of the panel's claim |
| T19.5 Report | Done | `reports/evaluation/lockbox_report_v2.md` |

## 2. Results of part 1 (interim)

Final results: section 9. Findings F45 to F54.

| Test | Result | Met |
|---|---|---|
| H-CARRY | +2.5% a year (-2.5 to 7.5) | not yet |
| H-TRADE | +5 bps a trade (-124 to 50): gold +77, silver -139 | not yet |
| H-REV | +0.010 (-0.013 to 0.024) | not yet |
| H-FUND | +1.7% a year (-0.1 to 3.8) | not yet |
| H-DPREM | error 26% smaller | met so far |
| H-BRK India / US | +0.028 (0.009 to 0.058) / +0.042 (-0.008 to 0.076) | met so far / no (final) |
| H-BASIS India / US | +0.05 (-0.10 to 0.20) / +0.09 (0.01 to 0.20) | not so far / yes (final) |
| H-WHERE, H-SIMPLE, H-SELECT, H-L1, H-EXPL | see report | not so far |

## 3. Surprises

- 93% of Indian gold and silver gaps now close within 5 days (52% before).
- The gold rule changed six times a year and is as good as its price of metal.
- Silver lost in 8 of 10 trades. The dearer silver future (F10) explains about a quarter of it.
- US HIGH warnings were right more often than on the older years, but nearly all in spring 2020.

## 4. Decisions

D-064 (capped copy). D-065 proposes two more rules and waits for the user.

## 5. Deviations and limits

| Item | Effect |
|---|---|
| `frozen=True` replaced by the capped copy and its settings; `--frozen` stays on the command | Stricter than planned |
| Value of data on new units (Spec §9.6) not measured | The US card holds no such signal, so there is nothing to compare |
| US-to-India comparison done as exploratory | Report §4 |
| H-TRADE, H-SIMPLE, H-SELECT computed here, not in P20 | The user needs them to decide on part 2 |
| Part 1 is short, and one duty cut shapes several results | Interim figures only |

## 6. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Calm gold rule: leave the future only when it is dearer by one change in and out | Proposed for part 2 (D-065) |
| Dear-ETF trade in gold only | Proposed for part 2 (D-065). A check of the future's price gave the same trades |
| Taking the cost of the silver future off the gap | No help |
| Gap of 3% instead of 2% | Better before 2024, one single event in part 1 |
| Averaging the gold signal over 20 days | Weaker |

## 7. Requirements delivered

R02, R03, R17.

## 8. How to reproduce

`esw evaluate capped-store us`, `esw evaluate capped-store in_part1` (3 minutes together), `esw evaluate lockbox --market US|IN --rehearse dev` (older years). The opening itself is done once. `esw report lockbox --us-run … --in-run …` writes the annex and the replays.

## 9. Part 2 and final results

Opened on 23 Dec 2026 after the user's go-ahead (D-066), with two added rules frozen first (D-067). Report: `reports/evaluation/lockbox_report_v2.md`. Findings F55 to F61.

| Test | Result on all months | Met |
|---|---|---|
| H-CARRY, H-TRADE, H-REV (main) | -1.5% a year; +99 bps (-114 to 499); +0.005 | no, no, no |
| H-FUND | +0.9% a year (-0.1 to 2.1) | no |
| H-SIMPLE | +61 bps (21 to 81) | yes, but not without October 2025 and February 2026 |
| H-DPREM, H-BRK India, H-BASIS | error 20% smaller; +0.035; +0.18 | yes |
| H-WHERE, H-SELECT, H-L1, H-EXPL, H-BRK US | see report | no |
| H-FUND-2, H-TRADE-2 (added) | +0.3% a year; -244 bps | no |

**Surprises.** Gold futures became dear and the signal left them by itself. We had dropped silver after it lost, then gold lost and silver won. Waiting for a dear fund looked good against gold and was bad in rupees.

**Better alternative found.** Buy another gold fund today instead of the dear one (F60, D-068).

**Limits.** All held-out months are used. New claims need live days.

## 10. Handoff

P20 puts the kept products of D-068 into rupees. P21 logs the live test of F60 from its first day.
