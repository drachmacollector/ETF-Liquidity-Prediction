# Project Status Board

Single source of truth for **actual** progress. Status vocabulary and update rules: [`docs/process/Documentation_Logging_and_Phase_Gates.md`](../docs/process/Documentation_Logging_and_Phase_Gates.md) §3.

**Last updated:** 2026-12-23, 10:30 PM — **P22 is done; the user wants better results before anything goes to Mirae (D-082).** Everything was built again in a clean copy with the same results; two independent reviewers checked figures and sentences; summary, final report, user guide, cards and project state are written; every requirement has a final state. No deck: postponed by the user (D-078).
**Read:** [`Summary_2page.pdf`](../reports/final/Summary_2page.pdf), then [`Technical_Report.pdf`](../reports/final/Technical_Report.pdf). For whoever goes on: [`PROJECT_STATE.md`](PROJECT_STATE.md).
**Look at it:** double-click `scripts/start_dashboard.bat`; brief in `outputs/briefs/`, on the phone `outputs/forward_log/brief.md`. Guides: [`USER_GUIDE.md`](../docs/operations/USER_GUIDE.md), [`RUNBOOK.md`](../docs/operations/RUNBOOK.md).
**THE GOAL (D-070):** G1 to G7 delivered; the deck part of G7 is made when the user asks.
**Corrected in P22, do not quote the old figure:** buyers were Rs 3,190 crore behind metal, not 3,950 (D-081). The risk screen works in storms, hardly outside them (F82).
**Runs by itself (D-074, D-075):** Windows task "ESW forward log", 11:30 PM and 7:15 AM: data, log, commit, then brief, dashboard tables and scorecard. Protocol `logs/daily_log.txt`. First live evening: data of 23 December 2026, written at 11:30 PM that night. Up to 10 PM: 0 evenings written in time, none missing.
**Next:** P23 in a new chat, plan for P23 to P28: [`P23_to_P28_Better_Results_Plan.md`](../docs/technical/phases/P23_to_P28_Better_Results_Plan.md) (D-084); prompt in [`HANDOFF.md`](HANDOFF.md). Only the ETFs named in the meeting (D-083). Nothing is made for Mirae until the user asks; summary and report are internal memory; sign-off and hosting (MI-12) rest.
**Waiting on user:** nothing that blocks. Is the laptop awake at 2:30 PM on working days (question 1 of the plan)? Advice: a backup of `data/raw` on another disk; the fallback copy lies on the same disk. The daily run moves to the cloud only when the user says so (D-077, MI-16). MI-14 waits until after the second Mirae presentation (D-043).
**Commit policy:** commit and push regularly with 2–3 line messages; phase commits after each verified phase (D-003; user instruction 17 Dec 2026).
**Guiding directive:** D-034 (results over the plan; propose better alternatives with evidence and approval).

## Phases

| Phase | Title | Status | Started | Implemented | Verified | Walkthrough | Acceptance | Blockers | Notes |
|---|---|---|---|---|---|---|---|---|---|
| P00 | Environment, repository and governance | VERIFIED | 2026-11-17 | 2026-11-17 | 2026-11-17 | [P00](walkthroughs/P00_walkthrough.md) | [P00](acceptance/P00_acceptance.md) | | 47 tests pass; uv env (D-001) |
| P01 | Source verification and access probes | VERIFIED | 2026-11-17 | 2026-11-17 | 2026-11-17 | [P01](walkthroughs/P01_walkthrough.md) | [P01](acceptance/P01_acceptance.md) | | 65 tests pass; D-005–D-009; I-001–I-005 |
| P02 | Reference data: universe, identifiers, calendars | VERIFIED | 2026-11-17 | 2026-11-18 | 2026-11-18 | [P02](walkthroughs/P02_walkthrough.md) | [P02](acceptance/P02_acceptance.md) | | 100 tests pass; D-010–D-014; MI-09 requested |
| P03 | Incident and operational-event catalogue | VERIFIED | 2026-11-18 | 2026-11-18 | 2026-11-18 | [P03](walkthroughs/P03_walkthrough.md) | [P03](acceptance/P03_acceptance.md) | | 24 incidents (25 after MI-08, D-036), 48 events, 596 capacity rows; MI-08 done 2026-12-17 |
| P04 | US ETF data acquisition | VERIFIED | 2026-11-18 | 2026-11-18 | 2026-11-18 | [P04](walkthroughs/P04_walkthrough.md) | [P04](acceptance/P04_acceptance.md) | | 38 US included; D-015 |
| P05 | India ETF data acquisition | VERIFIED | 2026-11-18 | 2026-11-18 | 2026-11-18 | [P05](walkthroughs/P05_walkthrough.md) | [P05](acceptance/P05_acceptance.md) | | 4,918 bhavcopies 2007-2026 |
| P06 | Underlying, market-wide and FX data | VERIFIED | 2026-11-18 | 2026-11-18 | 2026-11-18 | [P06](walkthroughs/P06_walkthrough.md) | [P06](acceptance/P06_acceptance.md) | | 49 series; D-017 |
| P07 | Curation, alignment, PIT store, data quality | VERIFIED | 2026-11-18 | 2026-11-18 | 2026-11-18 | [P07](walkthroughs/P07_walkthrough.md) | [P07](acceptance/P07_acceptance.md) | | DATA_CUTOFF 2026-11-16 |
| P08 | Pricing layer | VERIFIED | 2026-11-19 | 2026-11-19 | 2026-11-19 | [P08](walkthroughs/P08_walkthrough.md) | [P08](acceptance/P08_acceptance.md) |  | 315k rows; D-019, D-020 |
| P09 | Labels: episodes and targets | VERIFIED | 2026-11-19 | 2026-12-03 | 2026-12-03 | [P09](walkthroughs/P09_walkthrough.md) | [P09](acceptance/P09_acceptance.md) | | Gate passed 72/30/277; D-021, D-024 |
| P10 | Feature engineering | VERIFIED | 2026-11-19 | 2026-12-03 | 2026-12-03 | [P10](walkthroughs/P10_walkthrough.md) | [P10](acceptance/P10_acceptance.md) | | 93 features (69 core); D-022, D-023 |
| P11 | Evaluation harness, baselines, pre-registration A | VERIFIED | 2026-12-03 | 2026-12-03 | 2026-12-03 | [P11](walkthroughs/P11_walkthrough.md) | [P11](acceptance/P11_acceptance.md) | | Harness and baselines reused by P16; Part A v1 superseded (D-031); MI-10 done (D-032) |
| P12 | Pivot data probes and acquisition (futures, street spot, rates, macro, costs) | VERIFIED | 2026-12-22 | 2026-12-22 | 2026-12-22 | [P12](walkthroughs/P12_walkthrough.md) | [P12](acceptance/P12_acceptance.md) | | D-037 to D-046; MI-13 closed |
| P13 | Commodity pricing v2: waterfall, basis, fair NAV, monitors | VERIFIED | 2026-12-22 | 2026-12-22 | 2026-12-22 | [P13](walkthroughs/P13_walkthrough.md) | [P13](acceptance/P13_acceptance.md) | | D-047; forward log running since 17 Nov 2026 data |
| P14 | Targets v2: reversion, basis, multi-horizon breakdown, trades | VERIFIED | 2026-12-22 | 2026-12-22 | 2026-12-22 | [P14](walkthroughs/P14_walkthrough.md) | [P14](acceptance/P14_acceptance.md) | | D-048, D-050; all 16 data gates pass |
| P15 | Features v2: basis, macro, positioning; feature evidence | VERIFIED | 2026-12-22 | 2026-12-22 | 2026-12-22 | [P15](walkthroughs/P15_walkthrough.md) | [P15](acceptance/P15_acceptance.md) | | D-049; 129 features (two more planned, no source); evidence report refreshed in P17 |
| P16 | Evaluation and trading harness v2; pre-registration A v2 | VERIFIED | 2026-12-22 | 2026-12-22 | 2026-12-22 | [P16](walkthroughs/P16_walkthrough.md) | [P16](acceptance/P16_acceptance.md) | | D-052 to D-054 |
| P17 | Models: scorecard primary, challenger; thresholds; Part B | VERIFIED | 2026-12-22 | 2026-12-23 | 2026-12-23 | [P17](walkthroughs/P17_walkthrough.md) | [P17](acceptance/P17_acceptance.md) | | D-055 to D-057, D-P17-PREREG-B |
| P18 | Explainability: reasons, tags, analogues, narratives | VERIFIED | 2026-12-23 | 2026-12-23 | 2026-12-23 | [P18](walkthroughs/P18_walkthrough.md) | [P18](acceptance/P18_acceptance.md) | | D-058 to D-062, D-P18-PREREG-EXPL |
| P19 | Lockbox evaluation US 2020+ / India 2024+; replays; where it works | VERIFIED | 2026-12-23 | 2026-12-23 | 2026-12-23 | [P19](walkthroughs/P19_walkthrough.md) | [P19](acceptance/P19_acceptance.md) | | D-064 to D-068; F45 to F61; opened in two parts |
| P20 | Business value: premium call, market alarm, rupees overpaid, price chain (was: trading backtest) | VERIFIED | 2026-12-23 | 2026-12-23 | 2026-12-23 | [P20](walkthroughs/P20_walkthrough.md) | [P20](acceptance/P20_acceptance.md) | | D-069 to D-073; F62 to F73 |
| P21 | Daily brief, signal sheet, dashboard, forward log | VERIFIED | 2026-12-23 | 2026-12-23 | 2026-12-23 | [P21](walkthroughs/P21_walkthrough.md) | [P21](acceptance/P21_acceptance.md) | | D-075, D-076; F74 to F79; MI-12 part A done |
| P22 | Final validation, summary, report (deck postponed) | IMPLEMENTED | 2026-12-23 | 2026-12-23 | | [P22](walkthroughs/P22_walkthrough.md) | [P22](acceptance/P22_acceptance.md) | | D-078 to D-082; sign-off rests until the user calls the project finished |
| P23 | Afternoon signal | NOT_STARTED | | | | | | | Plan D-084; first look F88 |
| P24 | Contra trade with prices of the same hour; creating units | NOT_STARTED | | | | | | | F57, F90 |
| P25 | Risk screen and alarm, second version | NOT_STARTED | | | | | | | F74, F82 |
| P26 | US oil and gas ETFs: spot against future | NOT_STARTED | | | | | | user's word on USL, UNL | Not looked at yet |
| P27 | Put together, reviewed, closed | NOT_STARTED | | | | | | | Closes MI-12 and P22 |
| P28 | Off the laptop | NOT_STARTED | | | | | | user's word (D-077) | MI-16 |

Superseded plan rows (v1.2 P12–P17: model development, explainability, US lockbox, India transfer, brief/dashboard, final validation) were never started; their documents are archived (D-031).

## Key frozen artefacts (filled as they are created)

| Artefact | Value | Recorded in |
|---|---|---|
| `DATA_CUTOFF` | 2026-11-16 | P07 |
| Pre-registration Part A v1 hash (superseded, never signed; D-031) | `b9930d16fbd196a23cd53243ae608fe9b9032e57d9e2ba26c6433c979dd952a7` | D-P11-PREREG-A |
| Pre-registration Part A v2 hash (replaced by the Part B freeze) | `a46049431e7b49510b2249dfb7ceaa70a4f29f8f3146a95dbe591744dbd35c6f` | D-P16-PREREG-A |
| India split | dev ≤ 2023-12-31; lockbox ≥ 2024-01-01 | D-028 |
| Pre-registration Part A+B hash | `3f6ba5581f1b65c8caa4135e20ed85e1cbc993646df161bcfe29aca67216fbd7` | D-P17-PREREG-B |
| Pre-registration hash after sign-off | `ee10d1e19284d7cba5742b411c294539d20b5488bb3b870a9fd5441db60fd64d` | D-063 |
| Pre-registration final hash | `135bb4c8a7b3b2852f6737b5cf579736879056de9ef5d2283757d509aabb99aa` | D-P18-PREREG-EXPL |
| MI-11 sign-off date | 2026-12-23, US and India part 1 only (D-063) | MANUAL_ACTIONS |
| Lockbox run IDs (US; India part 1; India all months) | `20261223-084731_lockbox_us`; `20261223-085302_lockbox_in_part1`; `20261223-092953_lockbox_in_all` | P19 |
| Added rules hash | `d5543e1a830c21054a6d0aa7528a97aa63798ef189cccecc4341d0e57717b249` | D-067 |
| Business value run | `20261223-161539_value` (loss against the metal price, D-081; all other figures as in `20261223-122552_value`) | P20, P21, P22 |
| Production models | the frozen cards of P17 (`config/model_configs/`), fitted each January on all earlier years up to 16 Nov 2026; no other model | P21 (D-075) |
