# Model card

*For anyone who uses or checks the forecasts. Results with sources and limits: [Technical_Report.md](Technical_Report.md). Model estimate for internal research. Not investment advice.*

## What there is

| | Question | Kind | Output |
|---|---|---|---|
| **Closing card** | Will half of an unusual premium be gone in 1, 3, 5 trading days? | Points card, 8 signs | Chance |
| **Size of the change** | How much of it goes? | Built on the closing card, plus the middle error of the last 200 finished cases | Points of premium |
| **Breakdown card** | Will a lasting breakdown start within 1, 3, 5 trading days? | Points card, 8 signs | Chance; NORMAL, WATCH, HIGH |
| **Market alarm\*** | Is the whole gold or silver ETF market about to break away? | Rule: ETF trading, metal dear in India, share of funds at HIGH | calm, PRESSURE, ALARM |
| **Another gold ETF\*** | The fund you want is dear: which one instead? | Rule: lowest premium plus trading cost | Buy candidate |
| **Metal or future** | What should a gold fund hold? | Rule: MCX future against metal plus T-bill interest, ten days | metal, futures, no change |

\* Rule found after 2024 to 2026 had been looked at.

A points card is a logistic regression on grouped signs: each group has its points, the sum gives the chance. Signs, groups' limits and settings: `config/model_configs/rev_IN_core.yaml`, `y_IN_all.yaml`, `thresholds.yaml`.

## Training and freezing

- Signs and settings were chosen on India 2014 to 2023 and the US to 2019, and frozen before later years were opened (`config/pre_registration.md`).
- The cards are fitted again each January on all earlier years, with the same signs and settings. In 2026 they stand on data to the end of 2025; the first new fit comes in January 2027.
- The test years were opened on 23 December 2026, the US once, India in two parts. No unseen year is left. New proof comes only from the live log.

## Meant for

Internal use at Mirae: product desk, sales, risk, research. Indian gold and silver ETFs with at least a year of prices.

## Not meant for

- Advice to clients. Any outside use needs Mirae's compliance.
- The direction of gold or silver, or of an ETF price.
- Automatic trading. Trades built on these forecasts did not hold after costs.
- Equity, bond and overseas ETFs. Overseas ETFs are shown, nothing is forecast.
- Large orders: trading costs are measured for Rs 1 lakh and estimated beyond that.

## Known weaknesses

- The breakdown chance is far too high for gold ETFs. In silver it is no true frequency either: in the two storms a breakdown followed in 47 of 123 cases at HIGH (one fund on one evening), outside them in 3 of 124. For gold and silver alone a lead over simple methods is not proven; in gold a plain table did slightly better.
- The size forecast said too little in the storms of 2025 and 2026.
- In 2024 to 2026 the plainest rule, "all of the premium goes", was a little closer than our size forecast. In 2014 to 2023 it was much worse.
- The premium call is weakest while PRESSURE is on.
- Changes of the import duty and other one-day events come without warning.
- Since 1 April 2026 NAVs follow the Indian price and unusual gaps have become rare, so the cards rest mostly on an older kind of market.

## Watch in use

- Scorecard of the live log: `reports/forward/scorecard.md`, first judgement after 20 calls in 5 events, 5 alarms, 10 episodes.
- The daily run complains about missing signals, old T-bill yields and possible duty changes ([RUNBOOK.md](../../docs/operations/RUNBOOK.md)).
- Our suggestion for a limit: if the premium call is right in fewer than 87 of 100 cases over at least 20 calls, it is no better than calling every fund that is 1% dear. Then stop and look.
