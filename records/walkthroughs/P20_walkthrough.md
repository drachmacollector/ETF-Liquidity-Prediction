# P20 Walkthrough — What the System Is Worth to Mirae

| Field | Value |
|---|---|
| Phase | P20 |
| Period | 2026-12-23 |
| Author | Claude Code (helper: one independent reviewer) |

## 1. What was completed

| Task | In short |
|---|---|
| G1 premium call | 94% of 368 calls lower after 5 days; Mirae 18 of 18; size forecast repaired; per fund, size and market state |
| G2 market alarm | Pressure (heavy trading, metal dear in India) and alarm (half of the funds at HIGH); 10 trading days before October 2025 |
| G3 rupees | About Rs 2,900 crore overpaid, Rs 6,500 crore given away, checked in later prices; actions for buyer, holder, Mirae |
| G4 price chain | `esw value chain GOLDBEES 2026-01-29 2026-10-30`, with picture |
| Live log | `market_alarm`, `premium_call`, `buy_other_fund` in `esw monitors` |
| Report | `reports/value/value_one_page.md`, `value_annex.md`, five pictures; `esw value build` (30 seconds) |

## 2. Surprises

- October 2025 was visible, but not in the ETF gap: ETF trading ran at 3 to 5 times normal and silver in India stood 2 to 4% above import cost from 22 September on.
- When pressure builds, the premium call is weakest. The two signals complete each other.
- 44 of the 412 exam calls stood on an old NAV (London closed) and only corrected themselves.
- With average prices instead of closing prices, Mirae's silver fund is not cheaper than SILVERBEES.
- The dear ETF hardly ever gets cheap by falling: NAV rises 5.0%, the ETF 2.4%.

## 3. Decisions

D-072 (rules for the live log), D-073 (corrections after the review).

## 4. Deviations

The trading backtest of the original plan was computed in P19 and did not pass; it is in the annex in four lines. Value of internal data (T20.5) was left out: the US card holds no signal on new units.

## 5. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Alarm fitted on many signals, refitted every year | Learns the old-NAV gaps of 2010 to 2016; no better |
| Alarm on the gap itself | Since 2024 one warning a day ahead, 11 false; better in 2014 to 2023 with 29 false alarms |
| MCX and COMEX futures against spot, US silver funds, fund-of-funds stops as early signs | Moved together with the premium (7 to 10 October 2025) or after it |
| Size forecast "all of it goes" | A little better today, much worse before 2024; kept as the yardstick |
| Shorter memory for the size forecast (100 or 400 cases, half weight) | About the same; 200 chosen on 2014 to 2023 |

## 6. Requirements delivered

R01 (premium forecast), R05 (price chain, any dates), R09 and B05 (buyer, holder, AMC), R10 (signals with record, in the live log), R16 and R17 (honest numbers), P06 (against the simple alarm). R08: answered in P19 and here: no proven profit from the contra trade; buying another fund is the action that pays.

## 7. How to reproduce

`python -m esw value build`, `python -m esw value chain SILVERBEES 2025-10-01 2025-10-15 --picture x.png`, `python -m esw monitors`.

## 8. Handoff

P21: dashboard and daily brief with these signals, Mirae's funds on top. The brief should name Budget and duty days (I-023) and take its numbers from `esw.value.report.facts`.
