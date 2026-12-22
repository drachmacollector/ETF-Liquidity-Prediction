# P12 Walkthrough — Pivot Data Probes and Acquisition

| Field | Value |
|---|---|
| Phase | P12 |
| Status at time of writing | IN PROGRESS: everything done except MCX silver futures (MI-13), which must be loaded before the phase closes (D-043) |
| Period | 2026-12-22 → |
| Author | Claude Code |

## 1. Entry conditions

- [x] P11 VERIFIED; v2.0 documents committed.

## 2. What was completed

| Task | State | In short |
|---|---|---|
| T12.1 Probe matrix | Done | `reports/data/source_probe_matrix_v2.csv` |
| T12.2 MCX futures | Gold done, **silver open** | 81 GOLD contracts, 2013-07 to 2026-11 (D-042) |
| T12.3 Rates, macro, positioning | Done | T-bill, SOFR, fed funds, TIPS, breakeven, WTI and gas spot, CFTC for four markets |
| T12.4 Contract and calendar tables | Done | US expiries verified; MCX expiries by rule |
| T12.5 Street prices | Done | IBJA AM/PM from 2014 out of archived pages |
| T12.6 Excluded US funds | Done | CORN, WEAT, SOYB in; SIVR, PPLT, PALL out with reasons (D-041) |
| T12.7 Costs | Done | 183 dated rows; brokerage is an assumption (C1, C2). ETF spreads from NSE impact cost, 41 months |
| T12.8 Curation | Done | `futures_daily`, `spot_street`, new series; commands `esw ingest-p12`, `esw build chain` |

Also done: GOLDBEES and LIC gold NAV back to 2007 and 2011 (I-003 closed); three closed gold ETFs added (D-044); frozen MCX spot treated as missing (D-045).

Written early, outside this phase: waterfall and basis tables (P13), reversion targets and trade engine (P14, P16), the rule-based score (D-039), and the four-period data guard. Those phases still have to run their own tasks, reports and acceptance.

## 3. Sources that did not work

| Source | What happened | What was used instead |
|---|---|---|
| mcxindia.com | Blocks scripts (403) | Public copy for gold, browser exports for silver |
| LBMA prices | Blocks scripts (403) | GLD and SLV NAV divided by ounces per share |
| NSE bullion futures files | Not found (404) | Not needed |
| abrdn daily NAV | Not published | Funds stay out |

## 4. Findings that matter later

- **MCX gold data are genuine.** Lots never exceed MCX's own daily totals for 2023 and equal them on 99 of 256 days; the official average price is inside the day's range on 99.6% of days.
- **Known fact reproduced:** MCX gold futures stood about 2% below local spot in the second half of 2013.
- **US commodity premiums are mostly clock noise.** Elevated gaps close within 5 days about 99% of the time, but entering the next day captures about 0 bps.
- **Simple trades in Indian gold ETFs do not clearly beat realistic costs** (exploratory, development data, many settings tried; `esw study hedged`, `esw study switching`). At gaps of 2% or more, 20-day hold, ETF against MCX future with measured costs: +33 and +53 bps (rich and cheap side) for Rs 1 lakh orders, -22 and -10 bps for Rs 10 lakh. Before costs both are clearly positive (+101 and +157 bps). So the gap closing is real, and choosing trades by expected gain minus known cost is the task for the models. Earlier figures in the log that assumed a 5 bps spread, or no costs, are replaced.
- **Trading costs are now measured, not guessed** (I-011): NSE's monthly impact-cost files, `esw.trading.spread`. Costs for orders above Rs 1 lakh are extrapolated, and signal days may cost more than the six-month average.
- **IBJA silver is 1.6 to 2.2% above MCX in 2014-2016**, then close to it. Do not pool levels across mid-2017.

## 5. Decisions

D-038 to D-045 in `records/DECISIONS.md`. D-040 (trade-definition fixes) and D-039 (rule-based score) need the user's approval with Part A v2 in P16.

## 6. Deviations from the plan

| Planned | Actual | Effect |
|---|---|---|
| MCX futures from 2005, all contract sizes | GOLD (1 kg) from 2013-07 | Gold basis covers 2013-2023 in development; other sizes not needed |
| MIBOR and repo | Not taken | T-bill yield is the funding rate |
| IBJA from the site | Archived pages | Patchy from 2020 to early 2025 |

## 7. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Make "which gold ETF is cheapest to buy" a headline output: +46 bps over 20 days when GOLDBEES is 1% or more dearer than the cheapest liquid fund, no extra cost to a buyer | To propose in P16 with a proper test |
| Treat the US premium as a timing monitor and put US effort into basis and breakdown warning | To propose once P13 fair NAV is built |

## 8. Requirements advanced

R04, R05, R06, R08, R15, R16, P04: see `docs/stakeholder/Requirements_Traceability.md` §4.

## 9. How to reproduce

`esw ingest-p12` → `esw ingest-in-nav-history` → `esw curate` → `esw build pricing` → `esw build chain` → `esw build labels` (about 5 minutes) → `esw build features` (about 5 minutes) → `esw ingest-p12 --part report`. IBJA PDFs need `pdftotext` (comes with Git for Windows).

## 10. Handoff to P13

Start from the curated tables above and the code in `src/esw/{basis,waterfall}`. Still to do in P13: fair-NAV roll-forward, street price as a fallback for frozen spot, known-fact checks, the plain-language disconnect report, monitors and the forward log.
