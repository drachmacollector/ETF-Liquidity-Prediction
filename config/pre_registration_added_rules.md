# Added rules for India part 2 (addition to the signed pre-registration)

> Written on 23 Dec 2026, after India part 1 (January 2024 to June 2025) was seen and **before** any Indian day from 1 July 2025 on was opened. Allowed by A3 and A9 of `config/pre_registration.md`, which stays as signed. Approved by the user (D-065, D-066). Model estimate for internal research. Not investment advice.

## What stays the same

Every rule, model, level and pass mark of the signed pre-registration is judged on all Indian held-out months, January 2024 to November 2026. The two rules below have their own names, are judged on part 2 alone, and replace no verdict.

## N1. H-FUND-2, the calm gold rule

- As B2 (`esw.trading.gold_switch`): the same gap, 10 days, known the day before; the same prices, contracts, contract changes, costs and five equal parts on five days. One change:
- Into the future when the gap is above the cost of one change in and one out (as B2). **Back to metal only when the gap is below minus that cost** (B2: below 0).
- The rule runs from the first day of the data, so it starts part 2 with the position it has on that day.
- Measured as H-FUND: % a year on the money that may switch, against metal at the Indian spot price, month averages, base June 2025, range from blocks of three months.
- **Pass:** lower end of the 95% range above 0, with metal at 0.10% a purchase or sale (main cost case).
- Shown beside it: metal at 0.28% (one dealer's list price, F39); the frozen rule and "always the future" on the same months; the difference to "always the future". Unless the 95% range of that difference lies above 0, only "hold the future" may be claimed, not the rule. If the rule passes at 0.10% but not at 0.28%, every claim names the metal cost it needs.

## N2. H-TRADE-2, the dear-ETF trade in gold only

- As B3 (`esw.trading.dear_etf`), without silver: a gold ETF whose premium is positive and at least 200 bps above usual, fund trades at least Rs 10 lakh a day, one ETF trade costs at most 30 bps; out at the next close, back after 20 trading days; Rs 1 lakh, 8 g contract. Rs 10 lakh beside it.
- Counted: signals from 1 July 2025 on whose 20 days are over by 16 November 2026. The rule runs from the first day of the data: a trade opened in June 2025 blocks its fund until it is closed and is not counted.
- **Pass, all three:** lower end of the 95% range of the average result per trade above 0 (draws of calendar months, as A4); at least 20 trades with signals in at least 6 different months; average still above 0 without the best episode.
- Episode: trades whose signals follow each other within 5 trading days, all funds together. Best episode: highest total result. (Part 1 had 6 episodes.)
- Chosen after seeing that silver lost in part 1. The dearer silver future explains only about a quarter of that loss.

## N3. For both

- The range corrected for two tests (97.5%) is shown beside the 95% range. It does not decide.
- What was tried before these two were chosen: 14 gold settings and 4 trade rules on data to June 2025 (`notebooks/p19_exploration/better_rules.py`).
- Known before: 2015 to 2023 and part 1. Calm rule +2.1% a year and +1.7% (in part 1 it held the future 98% of the time). Gold-only trade +84 bps (55 trades) and +77 bps (20 trades).
- What we expect: gold-only trade open, few chances; calm rule close to "always the future". Part 2 has 16 whole months, which is short: a rule that truly earns 2% a year passes in about 1 of 3 cases.

## N4. Clarifications for the frozen rules, made before part 2 is opened

- **Whole months only.** Rates from month averages use complete calendar months: January 2024 to October 2026, the 34 months of A6. November 2026 ends on the 16th in our data; figures with it stand beside the main ones and do not decide. This was settled after part 1 was seen and before part 2 was opened.
- **One run for all months.** India from January 2024 to November 2026 is computed in one run; the months of part 1 should give the same forecasts and trades as before. Differences are listed and explained; the full run counts. Outcomes near 30 June 2025 that were missing in part 1 are now complete and count.
- **Contract periods of H-CARRY** count if they are completed by 16 November 2026. The last T-bill yield (23 September 2026) is carried forward.
- **October 2025 and February 2026 count.** Verdicts use all months, as A6 says. The result without the two months stands beside each money verdict (A8: some values of these months were seen before). If leaving them out changes an outcome, the same sentence says so.
- **Short parts:** a yearly rate from fewer than six months is shown without a range.

## N5. What was already seen

As A8. In addition, part 1 is known, and the texts of the incident list for October 2025, November 2025 and February 2026 were read again while building the replays (I-010). The AI knows public news about part 2, among it the silver squeeze of October 2025 and the crash of early 2026.

## N6. Code (SHA-256, LF line ends)

  - `src/esw/evaluation/added_rules.py`: `9341d1f5f73bbc0c985c6a317ce3e2f608b672f30618c15ac356d1fff656243c`
  - `src/esw/evaluation/lockbox_money.py`: `3337c314dbac7319831b102747d06f1f4f2025ded80b13a1834cec1666f56ce9`
  - `src/esw/evaluation/verdicts.py`: `00aacbe852b56652d6b737c07adbe6b2c0bd98a50f1e993cc3f0013b9709176e`
  - `src/esw/trading/carry_study.py`: `cdc4b2e22fbff11d5b0ff07eeb0b03be29cbd9b1a39c60209d5200b853240f6c`
