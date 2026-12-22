# P14 Walkthrough — Targets v2 and Trade Outcomes

| Field | Value |
|---|---|
| Phase | P14 |
| Status at time of writing | See `records/STATUS.md` |
| Period | 2026-12-22 |
| Author | Claude Code |

## 1. Entry conditions

- [x] P13 verified. [x] MI-08 done (D-035, D-036).

## 2. What was completed

| Task | State | In short |
|---|---|---|
| T14.1 Does an unusual premium close? | Done | 1, 3 and 5 days; also for the premium without the clock effect |
| T14.2 Indian premium and futures mispricing | Done | Never measured across a contract change |
| T14.3 Breakdowns, with and without creation stops | Done | The stops add cases mainly in Indian funds that hold foreign shares |
| T14.4 Trade outcomes | Done | 572,615 rows: every trade type, holding periods of 1 to 20 days, both exit rules, two order sizes |
| T14.5 Data gates | 13 of 19 pass | The six misses are the futures-mispricing gates, one per market. Decision asked: D-050 |
| T14.6 Target card | Done | `reports/labels/target_card_v2.md` |
| T14.7 Catalogue | Done | Two incidents added, one extended (D-048) |
| Added | Done | The owner's study: gold through futures and T-bills against the ETF |

## 3. Findings (development period)

| Question | Answer |
|---|---|
| Does an unusual premium close by half in 5 days? | US commodity funds 98 to 100%, Indian gold 54%, Indian silver 48% |
| Does trading it pay? India, gap of 200 bps or more, up to 20 days, Rs 1 lakh | ETF dear: +31 bps (-13 to 72), 91 trades. ETF cheap: +53 bps (1 to 93), 70 trades |
| The same at Rs 10 lakh | -26 and -12 bps |
| US | Nothing: -9 to -27 bps even at the lowest plausible cost |
| Pairs of Indian ETFs | Lose in every case |
| Betting on one-day futures mispricing | Gold earns 2 bps before costs of 44. Most of it is clock noise |
| A buyer who waits 20 days when a gold ETF is dear | Avoids 101 bps of premium (26 to 170), but is out of the gold market while waiting |
| **Owning gold through the future and T-bills instead of the ETF** | **+1.9 to +2.2% a year from 2015, ahead in 7 to 8 of 9 years** |

The ETF-against-future figures equal those of the P12 study, so the two calculations agree.

## 4. Decisions

D-048 (how outcomes are built). D-050 (futures gate) waits for the user. D-039 and D-040 still wait for the P16 freeze. Relevant for D-040: on no development day did the two measures of "unusual" point in opposite directions, so item 3 changes little.

## 5. Deviations from the plan

| Planned | Actual | Effect |
|---|---|---|
| Trades of Rs 1 crore | Rs 1 lakh and Rs 10 lakh | No cost evidence above that |
| T-BUYER by fund of funds | Not built | No fund-of-funds NAVs in our data |
| Outcomes for all splits | Development only | Held-out years are built in P19 |
| Oil-fund premiums of March 2020 in the catalogue | Left for P19 | Avoids looking at held-out premiums |

## 6. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Model the time until a gap closes instead of yes or no | To propose in P17; the 1, 3 and 5 day targets already show the shape |
| Predict the trade's gain directly, then subtract the known cost | Recommended for P17: closing and earning are driven by different signals (P15) |
| Make "cheapest way to own gold" a headline output | Recommended; to be proposed with the P16 pre-registration |

## 7. How to reproduce

`esw build targets` → `esw report targets`, about 2 minutes.

## 8. Handoff

P16 joins `targets_v2`, `targets_layer1`, `targets_basis` and `trade_outcomes` with the features, only inside the evaluation code.
