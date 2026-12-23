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
- Shown beside it: metal at 0.28% (one dealer's list price, F39); the frozen rule and "always the future" on the same months; the difference to "always the future". If the calm rule held the future all the time, only "hold the future" may be claimed.

## N2. H-TRADE-2, the dear-ETF trade in gold only

- As B3 (`esw.trading.dear_etf`), without silver: a gold ETF whose premium is positive and at least 200 bps above usual, fund trades at least Rs 10 lakh a day, one ETF trade costs at most 30 bps; out at the next close, back after 20 trading days; Rs 1 lakh, 8 g contract. Rs 10 lakh beside it.
- Counted: signals from 1 July 2025 on whose 20 days are over by 16 November 2026.
- **Pass, all three:** lower end of the 95% range of the average result per trade above 0 (draws of calendar months, as A4); at least 20 trades with signals in at least 6 different months; average still above 0 without the best episode.
- Episode: trades whose signals follow each other within 5 trading days, all funds together. Best episode: highest total result. (Part 1 had 6 episodes.)
- Chosen after seeing that silver lost in part 1. The dearer silver future explains only about a quarter of that loss.

## N3. For both

- The range corrected for two tests (97.5%) is shown beside the 95% range. It does not decide.
- What was tried before these two were chosen: 14 gold settings and 4 trade rules on data to June 2025 (`notebooks/p19_exploration/better_rules.py`).
- Known before: 2015 to 2023 and part 1. Calm rule +2.1% a year and +1.7% (in part 1 it held the future all the time). Gold-only trade +84 bps (55 trades) and +77 bps (20 trades).
- What we expect: gold-only trade open, few chances; calm rule close to "always the future". 17 months are short: a rule that truly earns 2% a year passes in about 1 of 3 cases.

## N4. Clarifications for the frozen rules, made before part 2 is opened

- **Whole months only.** Rates from month averages use complete calendar months: January 2024 to October 2026, the 34 months of A6. November 2026 ends on the 16th in our data and is shown, not counted.
- **One run for all months.** India from January 2024 to November 2026 is computed in one run; the months of part 1 must give the same forecasts and trades as before. Outcomes near 30 June 2025 that were missing in part 1 are now complete and count.
- Results of October 2025 (silver) and February 2026 (metals) stay description, not evidence (A8). Every money result is also shown without these two months.

## N5. What was already seen

As A8. In addition, part 1 is known, and the texts of the incident list for October 2025, November 2025 and February 2026 were read again while building the replays (I-010). The AI knows public news about part 2, among it the silver squeeze of October 2025 and the crash of early 2026.

## N6. Code (SHA-256, LF line ends)

  - `src/esw/evaluation/added_rules.py`: `⟨hash⟩`
