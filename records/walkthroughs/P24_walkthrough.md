# P24 Walkthrough — Contra Trade with Prices of the Same Hour, and Creating Units

| Field | Value |
|---|---|
| Phase | P24 |
| Status | VERIFIED |
| Period | 2026-12-24, 12:50 AM to about 1:40 AM |
| Author | Claude Code (helper: one independent reviewer) |

## 1. What was completed

| Task | In short |
|---|---|
| T24.1 world metal by the minute | `esw.ingest.histdata` (2014 to 13 November 2026), `esw.ingest.dukascopy` (check and hole of 2023) |
| T24.2 future at 3:15 PM | `esw.contra.clock`: world metal times the ratio future / world, on the line between MCX's true opening and settlement |
| T24.3 proof | `esw.contra.check`; the error is below the mark of 0.3% outside silver storms |
| T24.4, T24.5 trade | `config/contra_rule.md`, `esw.contra.trade`, `run`, `tables` |
| T24.6 rules of units | `reference/creation_rules_in.csv` |
| T24.7, T24.9 earning of a market maker | `esw.contra.units`; silver 9 to 27 October 2025 shown apart |
| T24.8 units needed | Same module; table in section 6 of the page |

Page with all results: `reports/contra/contra_tests.md`.

## 2. Results

F102 to F109. In one sentence: selling a dear ETF and buying the future a day later does not pay, on the same day it is not firm, a market maker finds no reliable earning in public prices, and on most dear days one block of 1 kg would have calmed GOLDETF.

## 3. Surprises

- **A file from an old version of our own code** (I-046). The code was right, the table on the disk was not. Only the reviewer noticed.
- **The verdict turned for two of three rules after the repair.** That is why both states are told and nobody should quote B as a success.
- **HistData's clock is not what HistData says**, and changes in 2019 (I-044).
- **Most "gaps" to Indian metal in 2024 and 2025 were no premium:** Indian metal was cheaper than import cost.

## 4. Decisions and deviations from the plan

D-088 to D-091. HistData instead of ten hours of Dukascopy. Ratio between morning and night instead of the night alone. B and C judged more strictly than planned.

## 5. Better alternatives considered

- True MCX minute prices: only with a paid account (D-084). They would remove the estimate, not the costs.
- Trading more cheaply: at half of our costs all rules gain before 2024. That is a question for a professional desk.
- A paper log of rule B: built afterwards on the user's word (D-092), `docs/operations/PAPER_LOG.md`.

## 6. Requirements delivered

G3: an honest answer to "what is my possible earning?", with the money split into gap, interest, future and costs. G5: price of the future at any hour. For the fund house: units needed per dear day. G6: rule, record, review.

## 7. How to check it yourself

Open `reports/contra/contra_tests.md`. Again from the start: `python -m esw.contra.check`, `python -m esw.contra.run choice`, `... run second`, `... run units`, `python -m esw.contra.report`.

## 8. For the next phase

P26 comes next (D-092). For the dashboard in P27: the contra answer with its table and split, units needed for Mirae's two funds. Rules of units and dates of closed subscriptions are in `reference/creation_rules_in.csv`.
