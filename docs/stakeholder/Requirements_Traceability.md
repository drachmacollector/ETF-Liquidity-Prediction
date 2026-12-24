# Requirements traceability: meeting asks and pitch commitments → spec → phase → acceptance

| Field | Value |
|---|---|
| Document ID | SH-03 |
| Version | 1.2 (24 Dec 2026, P27): section 4 brought up to date with P23 to P26 |
| Sources | [Meeting summary](Meeting_2026-12-16_Summary.md) (S*, N*, U* items), [Pitch deck summary](Pitch_Deck_Summary.md) (P01–P08) |
| Rule | Every requirement maps to a System Specification section, a phase task and an acceptance criterion. P22 (AC-22.4) audits this table: each row must end as DELIVERED, CHANGED (decision ID) or NOT DELIVERED (reason). |
| Standing directive | D-034: these are the minimum. Better methods found during the build may replace the planned ones after justification and user approval. |

Spec = [System Specification v2.0](../technical/00_System_Specification.md). Phases P12–P22 are in [`docs/technical/phases/`](../technical/phases/).

## 1. Meeting requirements

| REQ | Source | Requirement | Spec | Phase / task | Acceptance |
|---|---|---|---|---|---|
| R01 | S1, S15 | Forecast the premium/discount itself: probability that an elevated premium reverts (by at least half) within 1, 3, 5 days; expected change (quantiles) | §4.17 | P14 T14.1; P17 | AC-14.1, AC-17.4 |
| R02 | S2–S4 | Show where it works: US commodity vs other US vs India gold/silver vs India equity/international; test the claim that Indian equity premiums are not market-driven | §5.1, §9.4 (H-WHERE) | P16 T16.6; P19 T19.4 | AC-16.5, AC-19.4 |
| R03 | S5 | US results are a headline, not only training data | §5.1, §9 | P19 T19.1; P22 | AC-19.3, AC-22.3 |
| R04 | S6, S9, S14 | Spot–futures basis: fair value, mispricing, implied rate vs T-bill/MIBOR, term structure; forecast basis reversion/change; MCX, COMEX, NYMEX | §4.16, §4.18 | P12 T12.2–T12.4; P13 T13.2; P14 T14.2; P17 | AC-12.2, AC-13.2, AC-14.2, AC-17.4 |
| R05 | S7, S8 | Explain the price chain London → FX → duty → domestic premium → spot → futures → NAV → ETF, daily and as a period attribution (e.g. why India fell 38% when global fell 50%); street (IBJA) vs MCX spot vs MCX futures | §4.15 | P12 T12.5; P13 T13.1, T13.4, T13.6; P21 T21.6 | AC-13.1, AC-13.4, AC-13.6, AC-21.6 |
| R06 | S9 | Supply/demand drivers as features (positioning, flows, festival and wedding demand, import proxies, backwardation) | §4.14 (families BAS, MAC, POS) | P15 T15.2–T15.3 | AC-15.2, AC-15.3 |
| R07 | S10 | Commodity-first scope | §5.1 (D-027) | all | AC-16.5 (universe in Part A) |
| R08 | S11–S13 | Crisp problem statement + action statement: contra trade (ETF vs futures/spot), average earning after costs | §4.19, §9.5 | P14 T14.4; P16 T16.3; P20 | AC-14.4, AC-16.2, AC-20.1, AC-20.2 |
| R09 | S12 | Views for the ETF holder and the would-be buyer (and the AMC/FoF route) | §4.19.4 | P20 T20.4 | AC-20.4 |
| R10 | S15 | Explicit trading signals ("premium rich: sell/hedge candidate"), with backtested evidence | §4.21 (D-029) | P17 T17.6; P21 T21.2 | AC-17.3, AC-21.2 |
| R11 | S14 | Mirae gold/silver focus; deliverable fit for senior management | §10.4 | P21 T21.3; P22 T22.3 | AC-21.3, AC-22.3 |
| R12 | N1, N2 | Model transparency; a rule-based bucket score | §8.1, §8.3 (B-RULE) | P16 T16.4; P17 | AC-16.3, AC-17.1 |
| R13 | N3 | Evidence for every feature (predictive power with uncertainty, stability by period) | §8.4 | P15 T15.6 | AC-15.5 |
| R14 | N4 | Simple, explainable primary model (logistic scorecard); stronger models only if they clearly win | §8.1–8.2 (D-030, D-034) | P17 T17.1–T17.3 | AC-17.1, AC-17.2 |
| R15 | N5 | Macro features | §4.14 (MAC) | P12 T12.3; P15 T15.1 | AC-12.3, AC-15.1 |
| R16 | N6 | Trading realism: capacity, turnover, costs | §4.19.3, §9.5 | P20 T20.3 | AC-20.3 |
| R17 | Opening question | Real, honestly measured success numbers | §9 | P17 (dev), P19–P20 (out of sample) | AC-17.4, AC-19.3, AC-20.2 |
| R18 | U1 | US module usable by Mirae's global business (Global X) | §10.4 | P21 T21.3 | AC-21.3 |

## 2. Pitch commitments

| ID | Commitment | Spec | Phase / task | Acceptance |
|---|---|---|---|---|
| P01 | Probabilities for 1, 3 and 5 days | §4.20 | P14 T14.3; P17 | AC-14.3, AC-17.4 |
| P02 | Breakdown includes creation suspension | §4.17.4 | P14 T14.3 | AC-14.3 |
| P03 | NAV rolled forward with futures/FX | §4.15.3 | P13 T13.3 | AC-13.3 |
| P04 | SIVR, PPLT, PALL in the universe | §5.2 | P12 T12.6 | AC-12.6 |
| P05 | NORMAL / WATCH / HIGH levels | §4.20 | P17 T17.5 | AC-17.3 |
| P06 | Beat "alert when today's gap is already big" | §8.3 (B1) | P16 T16.4 | AC-16.3 |
| P07 | Festival (incl. Akshaya Tritiya), rebalancing, Budget-week features | §4.14 (CAL) | P15 T15.4 | AC-15.3 |
| P08 | Risk screen per ETF | §10.3 | P21 T21.3 | AC-21.3 |

## 3. Beyond the ask (bonus)

| ID | Item | Spec | Phase | Acceptance |
|---|---|---|---|---|
| B01 | Forward (live) log of rule-based monitors from P13, then of model signals from P21: dated evidence that predictions preceded outcomes | §10.5 | P13 T13.7; P21 T21.4 | AC-13.7, AC-21.4 |
| B02 | Value-of-data analysis: what Mirae's internal creation/redemption and market-maker data would add (US full vs core model) | §9.6 | P20 T20.5 | AC-20.5 |
| B03 | Distributor-education explainer (interactive gap waterfall) | §10.3 | P21 T21.6 | AC-21.6 |
| B04 | Senior-management deck | §10.4 | P22 T22.3 | AC-22.3 |
| B05 | Opportunity heat map across all Indian gold/silver ETFs (which fund is cheapest to buy today vs peers and vs the FoF route) | §4.19.4 | P20 T20.4; P21 | AC-20.4 |

## 4. Final state (P22, 23 December 2026; brought up to date in P27, 24 December 2026)

Checked row by row by a separate reviewer in P22, the rows changed since then by another one in P27: DELIVERED only if the thing exists and does what the row asks (AC-22.4). Results, with sources and limits: [final report](../../reports/final/Technical_Report.md).

| ID | State | What there is, and what is missing |
|---|---|---|
| R01 | **DELIVERED** | Premium call for 1, 3 and 5 days (`esw.value.premium_call`), dashboard "All funds". Limit: which gaps close is told no better than by a simple table |
| R02 | **DELIVERED** | `reports/evaluation/lockbox_report_v2.md` section 7. The opposite of the panel's view came out: other Indian funds are easier to forecast than gold and silver |
| R03 | **CHANGED** (D-075) | US results are one background page, no headline: 99% of unusual US commodity gaps were half gone on at least one of the next five days. New since P26 (24 December 2026): why USO, BNO and UNG do not follow the price in the news, exact for any two dates, and how far they will fall behind (`reports/oilgas/oilgas_tests.md`, dashboard "US oil and gas ETFs", live log). Forecast met for gas; for oil only with a limit (D-094) |
| R04 | **CHANGED** (D-055, D-080) | Fair value, mispricing and curve for MCX and COMEX (`reports/pricing/basis_report.md`, page "Metal or future"); daily gold signal. T-bill yield instead of MIBOR. Forecast for oil and gas spot dropped, because their official prices come ten days late (F27). Since P26: the distance between two futures contracts says how far an oil or gas ETF will fall behind; met for gas, missed for oil in 2020 to March 2024 (F111, F112). No pair of funds earns it |
| R05 | **DELIVERED** | Price chain for any fund and dates (`esw value chain`, page "Why did the price move?"); street, spot and future in `reports/pricing/waterfall_report.md` |
| R06 | **DELIVERED** | Supply and demand signs built and tested (D-049). No forecast card uses them; the alarm\* uses ETF trading and the price of metal in India |
| R07 | **DELIVERED** (D-027) | Commodity first, in the end gold and silver in India |
| R08 | **DELIVERED**, with a negative answer | Contra trade tested twice, the second time with prices of the same hour (P24): a day after the signal it does not pay. Average earning and where the money goes: dashboard "Contra trade". Watched on paper without money. What helps a buyer is another gold ETF |
| R09 | **DELIVERED** for buyer, holder and Mirae; **fund-of-funds route not delivered** | Brief, dashboard pages "Now" (2:32 PM, while one can still act) and "Mirae's funds"; for the fund house "Units needed": how many new units would have calmed GOLDETF and SILVERAG. The route through funds of funds is not covered: their NAVs were not collected (D-048) |
| R10 | **DELIVERED** | Afternoon signal (P23) and evening signals; signal sheet and table with record, horizon, reasons, past case and risk (`outputs/samples/`) |
| R11 | **DELIVERED** without the deck | Brief, dashboard, two-page summary and final report with GOLDETF and SILVERAG first. Deck: see B04 |
| R12 | **DELIVERED** | Points cards, every signal shows its points; rule-based score as a yardstick (`config/b_rule_annex.md`) |
| R13 | **CHANGED** (D-P17-PREREG-B) | `reports/features/feature_evidence.csv` for all catalogue signs. Most signs of the final cards were built later in P17; their evidence is the selection log and the points, not this file |
| R14 | **DELIVERED** (D-030) | Points cards; trees tried and never clearly better (`reports/models/model_dev_report_v2.md`) |
| R15 | **DELIVERED** | Macro signs built; two of them (expected gold swings, US credit) are in the breakdown card |
| R16 | **CHANGED**: costs and turnover delivered, capacity not | Orders of Rs 1 lakh and Rs 10 lakh with measured costs. The largest possible order was not worked out |
| R17 | **DELIVERED** | Results on years the cards had not seen, with every failure, also those of P23 to P26 (final report, sections 6.7 to 6.11 and 8) |
| R18 | **CHANGED** (D-075) | One page on US commodity ETFs and, since P27, one on oil and gas ETFs with a daily line per fund; no buy or sell signals |
| P01 | **DELIVERED** | Chances for 1, 3 and 5 days on the risk screen |
| P02 | **CHANGED** (Specification 4.17.4) | The label with stopped unit creation is reported beside the main one; the risk screen shows the main one |
| P03 | **CHANGED** (D-047) | For US gold and silver. In India it changes little, for US oil and grain funds it is not possible |
| P04 | **CHANGED** (D-041) | Corn, wheat and soybean funds instead; no free daily NAV history for the three |
| P05 | **CHANGED** (D-P17-PREREG-B) | WATCH from 5.6%, HIGH from 14.7% within five days, instead of the 15% and 30% of the example |
| P06 | **DELIVERED** | Alarm: better since 2024, worse in 2014 to 2023. Risk screen: scores higher (final report, section 6.3), but its chances are not honest in gold and in calm silver; in silver HIGH counts only in a tense market, a reading found after the result that would lose 3 of 4 other warnings since 2024 and 16 of 67 in 2016 to 2023 (P25, `reports/screen/screen_tests.md`) |
| P07 | **DELIVERED** | Dates verified and tested as signs; no card uses them. The brief names coming dates |
| P08 | **DELIVERED** | Dashboard page "Risk screen" |
| B01 | **DELIVERED**, running | Five live logs (evening, afternoon, paper, US oil and gas, corrected chances) with one scorecard over all, `reports/forward/all_logs.md`. Lines of the evening log before 23 December 2026 were written late and are no proof |
| B02 | **NOT DELIVERED** | Nothing to compare: India publishes no daily units, and the US card does not use them. Possible with Mirae's own data |
| B03 | **DELIVERED** | Page "Why did the price move?", can be saved and sent |
| B04 | **NOT DELIVERED**, postponed by the user (D-078) | The deck is made when the second presentation comes near |
| B05 | **DELIVERED** for ETFs | Map of all funds over 30 evenings and cheapest fund after costs. Without funds of funds (D-048) |

\* Signal found after 2024 to 2026 had been looked at; its proof is the live log.
