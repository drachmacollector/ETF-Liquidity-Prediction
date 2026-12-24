# Documentation Index — ETF Arbitrage-Stress Early Warning System

**Documentation set version:** 2.1 · **As-of:** 23 December 2026 · **Status:** active, single source of truth (revised direction after the Mirae Asset review, D-027–D-034)

## 1. Reading order

| Order | Document | Role | Who needs it |
|---|---|---|---|
| 0 | [Stakeholder documents](stakeholder/) (SH-01 meeting summary, SH-02 pitch summary, SH-03 requirements traceability) | What Mirae asked for, what was pitched, and where each requirement is delivered | Everyone |
| 1 | [Research Document](research/ETF_Stress_Research_Document.md) (RD-01) | Why and what: ETF mechanics, the arbitrage pipe and how it breaks, NAV clocks and the two-layer gap, incident record, regulation (US/India), Mirae context and business value, literature, data landscape, feasibility, rationale, critical reassessment of the proposal, open questions | Everyone |
| 2 | [System Specification](technical/00_System_Specification.md) (TS-00) | Canonical definitions (premium, dislocation, episode, target), parameters, architecture, repository layout, data contracts, point-in-time rules, modelling and evaluation summary, outputs, tooling, Definition of Done, phase map | Builders, reviewers |
| 3 | Phase documents (below) | What to build, in order, with deliverables, tests, acceptance criteria and verification checklists | Builders, orchestrator |
| 3b | [Findings](../records/FINDINGS.md) | The story so far in plain language: results, data found, lessons, presentation points | Everyone, first for new sessions |
| 4 | [Documentation, Logging and Phase-Gate Protocol](process/Documentation_Logging_and_Phase_Gates.md) (PR-01) | How progress, decisions, issues, runs and verification are recorded; walkthrough standard; session ritual | Builders, orchestrator |
| 5 | [Manual interventions](manual/MI-00_Index.md) | Step-by-step guides for everything the user must do | The user |
| 5a | [Final report](../reports/final/Technical_Report.md), [two-page summary](../reports/final/Summary_2page.pdf), [model card](../reports/final/model_card.md), [data card](../reports/final/data_card.md) | What came out: every claim with source and limits | Everyone at Mirae |
| 5b | [User guide](operations/USER_GUIDE.md), [runbook](operations/RUNBOOK.md), [daily run](operations/DAILY_LOG.md), [afternoon signal](operations/AFTERNOON.md), [paper log](operations/PAPER_LOG.md), [oil and gas log](operations/OILGAS_LOG.md), [corrected chances](operations/SCREEN_LOG.md), [phone check](operations/PHONE_CHECK.md), [later move to GitHub](operations/CLOUD_MOVE.md), [way back to 23 December 2026](operations/FALLBACK.md) | Using and running brief, dashboard and live log | The user, whoever runs it at Mirae |
| — | [Source proposals](source/) | The two PDFs that define the revised direction | Context |

## 2. Phase documents

P00–P11 (v1.2 plan) were reused. P12–P22 are the v2.0 plan (D-031), all built; the old P12–P17 are in [`archive/v2_breakdown_only_phases/`](../archive/v2_breakdown_only_phases/).

| Phase | Document | Depends on |
|---|---|---|
| P00 | [Environment, repository and governance](technical/phases/P00_Environment_Repository_and_Governance.md) | — |
| P01 | [Source verification and access probes](technical/phases/P01_Source_Verification_and_Access_Probes.md) | P00 |
| P02 | [Reference data: universe, identifiers, calendars, NAV clocks, regime tables](technical/phases/P02_Reference_Data_Universe_and_Calendars.md) | P01 |
| P03 | [Incident and operational-event catalogue](technical/phases/P03_Incident_and_Operational_Event_Catalogue.md) | P02 |
| P04 | [US ETF data acquisition](technical/phases/P04_US_ETF_Data_Acquisition.md) | P02 |
| P05 | [India ETF data acquisition](technical/phases/P05_India_ETF_Data_Acquisition.md) | P02 |
| P06 | [Underlying, market-wide and FX data](technical/phases/P06_Underlying_Market_and_FX_Data_Acquisition.md) | P02 |
| P07 | [Curation, alignment, point-in-time store, data quality](technical/phases/P07_Curation_Alignment_PIT_Store_and_Data_Quality.md) | P03–P06 |
| P08 | [Pricing layer](technical/phases/P08_Pricing_Layer.md) | P07 |
| P09 | [Labels: dislocation episodes and targets](technical/phases/P09_Labels_Dislocation_Episodes_and_Targets.md) | P08 |
| P10 | [Feature engineering: stress signals](technical/phases/P10_Feature_Engineering_Stress_Signals.md) | P08 |
| P11 | [Evaluation harness, baselines, pre-registration (A, v1; superseded by D-031)](technical/phases/P11_Evaluation_Harness_Baselines_and_Preregistration.md) | P09, P10 |
| P12 | [Pivot data probes and acquisition](technical/phases/P12_Pivot_Data_Probes_and_Acquisition.md) | P11 |
| P13 | [Commodity pricing layer v2: waterfall, basis, fair NAV, monitors](technical/phases/P13_Commodity_Pricing_Layer_v2_Waterfall_and_Basis.md) | P12 |
| P14 | [Targets v2: reversion, basis, multi-horizon breakdown, trades](technical/phases/P14_Targets_v2_Reversion_Basis_Breakdown_Trades.md) | P13 + MI-08 |
| P15 | [Features v2: basis, macro, positioning, feature evidence](technical/phases/P15_Features_v2_Basis_Macro_Positioning_and_Evidence.md) | P13 |
| P16 | [Evaluation and trading harness v2, pre-registration A v2](technical/phases/P16_Evaluation_and_Trading_Harness_v2_and_Preregistration.md) | P14, P15 |
| P17 | [Models: scorecard and challenger; thresholds; Part B](technical/phases/P17_Models_Scorecard_and_Challenger.md) | P16 |
| P18 | [Explainability: reason codes, tags, analogues, narratives](technical/phases/P18_Explainability_Reason_Codes_Analogues_Narratives.md) | P17 |
| P19 | [Lockbox evaluation (US 2020+, India 2024+), replays, where it works](technical/phases/P19_Lockbox_Evaluation_US_and_India_Replays_Where_It_Works.md) | P18 + MI-11 |
| P20 | [Trading-signal backtest and business value](technical/phases/P20_Trading_Signal_Backtest_and_Business_Value.md) | P19 |
| P21 | [Daily brief, signal sheet, dashboard, forward log](technical/phases/P21_Daily_Brief_Signal_Sheet_Dashboard_and_Forward_Log.md) | P18 (evidence: P19, P20) |
| P22 | [Final validation, report, management deck](technical/phases/P22_Final_Validation_Report_and_Management_Deck.md) | P19–P21 |
| **P23–P28** | [**Plan for better results**](technical/phases/P23_to_P28_Better_Results_Plan.md): afternoon signal, same-clock contra trade, risk screen, US oil and gas, closing, cloud (D-084; P23 to P27 built, P28 waits for the user's word) | P22 |

```
P00 → P01 → P02 → P03–P06 → P07 → P08 → P09, P10 → P11      (VERIFIED foundation)
P11 → P12 → P13 ─┬→ P14 ─┐
                 └→ P15 ─┴→ P16 → P17 → P18 ─[MI-11]→ P19 → P20 ─┐
                                          └────────→ P21 ─────────┴→ P22
```

## 3. Records (actual progress)

[`records/STATUS.md`](../records/STATUS.md) · [`PROGRESS_LOG.md`](../records/PROGRESS_LOG.md) · [`DECISIONS.md`](../records/DECISIONS.md) · [`ISSUES.md`](../records/ISSUES.md) · [`OPEN_QUESTIONS.md`](../records/OPEN_QUESTIONS.md) · [`MANUAL_ACTIONS.md`](../records/MANUAL_ACTIONS.md) · [`walkthroughs/`](../records/walkthroughs/) · [`acceptance/`](../records/acceptance/)

## 4. Precedence when documents disagree

Logged decision amending a section → frozen pre-registration → System Specification → phase documents → Research Document (facts and rationale only). Stakeholder documents record requirements, not build rules. The standing directive D-034 allows any planned method to be replaced by a better one through a justified, approved and logged proposal. Contradictions are logged as issues, never resolved silently.

## 5. Changelog

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-11-17 | First full documentation set for the revised direction; v0/v1 material archived |
| 2.1 | 2026-12-23 | End of P22: final report, user guide, cards and project state added |
| 2.0 | 2026-12-17 | Commodity-first revision after the Mirae Asset review: stakeholder documents, Research Document v2.0, System Specification v2.0, phases P12–P22 (old P12–P17 archived), MI-13, MI-14, process rules (D-027–D-034) |
