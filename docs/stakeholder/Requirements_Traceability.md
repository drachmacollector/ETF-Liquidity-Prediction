# Requirements traceability: meeting asks and pitch commitments → spec → phase → acceptance

| Field | Value |
|---|---|
| Document ID | SH-03 |
| Version | 1.0 (17 Dec 2026) |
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

## 4. Status

| REQ | State after P21 (2026-12-23) |
|---|---|
| R01 | DELIVERED: premium call for 1, 3 and 5 days, 94% of 368 calls since 2024 right after 5 days (P20) |
| R04 | DELIVERED as monitor and tables (six markets); forecasts in P17. The useful signal is the futures curve against the T-bill yield |
| R05 | DELIVERED: `reports/pricing/waterfall_report.md`, eight worked examples and every year since 2008; any fund and dates with picture: `esw value chain` (P20); interactive for any fund and dates in the dashboard (P21), with a page to save and send |
| R06, R15 | DELIVERED: supply and demand, macro and positioning features (D-049) |
| R08, R16 | DELIVERED with a negative answer: no contra trade passed after costs on unseen years (P19). What pays is buying another fund (P20) |
| R09, B05 | DELIVERED: actions for buyer, holder and AMC with their record (P20); map of all funds over 30 evenings and cheapest fund after costs in the dashboard (P21) |
| R13 | First evidence report done; refreshed in P17 |
| P01, P02 | Targets built (1, 3, 5 days; with creation stops) |
| P03 | DELIVERED for US gold and silver; not possible for US futures funds, not needed in India |
| P04 | CHANGED (D-041): CORN, WEAT, SOYB added; SIVR, PPLT and PALL stay out because no daily NAV history is published |
| P07 | DELIVERED: Akshaya Tritiya, Dhanteras, wedding season, Budget, rebalancing |
| B01 | RUNNING: rule monitors since 17 Nov 2026, premium call, market alarm and other fund since the data of 23 Dec 2026; scorecard `esw report forward` (P21) |
| R10 | DELIVERED: signal sheet and table with reasons, points, record, horizon, past case and risk (P21) |
| R11 | DELIVERED: brief and dashboard with GOLDETF and SILVERAG on top (P21); deck in P22 |
| R18 | CHANGED (D-075): one background page on US commodity ETFs; no US signals, because 99% of US gaps close by themselves |
| P01, P05, P08 | DELIVERED: risk screen with chances for 1, 3 and 5 days, levels, 60-day premium with usual range, reasons with points, closest incident (P21) |
| B03 | DELIVERED: page "Why did the price move?", readable without the rest (P21) |
| P06 | DELIVERED: the alarm against "the gap is already big" (P20 annex §2) |
| R12, R17 | DELIVERED: results on unseen years (P19), numbers for management (P20) |
| all others | Planned |

Updated at the end of each phase from P12 onwards.
