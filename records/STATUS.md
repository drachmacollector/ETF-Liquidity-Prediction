# Project Status Board

Single source of truth for **actual** progress. Status vocabulary and update rules: [`docs/process/Documentation_Logging_and_Phase_Gates.md`](../docs/process/Documentation_Logging_and_Phase_Gates.md) §3.

**Last updated:** 2026-12-25, morning. **The project is finished: the user said so on 25 December 2026 (D-100).** P22 and P27 are VERIFIED, MI-12 part C is done, tag `v3.0-research-complete`. The five live logs run on. The user now studies the project in detail before making the presentation; questions, repairs and improvements may come from that and are welcome.
**Read:** [`all_logs.md`](../reports/forward/all_logs.md) (all live logs), [`Technical_Report.md`](../reports/final/Technical_Report.md) sections 6.7 to 6.11, then the test pages of [P23](../reports/afternoon/afternoon_tests.md), [P24](../reports/contra/contra_tests.md), [P25](../reports/screen/screen_tests.md), [P26](../reports/oilgas/oilgas_tests.md) and [`PROJECT_STATE.md`](PROJECT_STATE.md). Summary and report are internal memory, not for Mirae (D-082).
**Look at it:** dashboard with `scripts/start_dashboard.bat`; afternoon signal in `outputs/forward_log/afternoon.md`; brief in `outputs/forward_log/brief.md`. Guides: [`USER_GUIDE.md`](../docs/operations/USER_GUIDE.md), [`RUNBOOK.md`](../docs/operations/RUNBOOK.md).
**THE GOAL (D-070):** G1 to G7 delivered; the deck part of G7 is made when the user asks.
**Do not quote:** "UNG fell 1% or more behind in 31 of 31 months" (29; 31 is for half a percent, D-098); the afternoon rule's Rs 1,100 to 2,000 as the record of "another gold ETF*" (that is +Rs 1,060 since 2024 and +Rs 700 in 2010 to 2023); 53 of 56 for a purchase a day later (49); "one block was enough" without its small print (F123); "right on average" for the chance at HIGH in silver, "said 29%, true 29%" (F119); "HIGH only in a tense market" for gold, or without saying that it was found after the result and that it would lose 3 of 4 other warnings since 2024 and 16 of 67 in 2016 to 2023 (D-096); USO's good figures since April 2024 without their limit (D-094); any gain of an oil or gas pair (F114); the same-day contra trade (Rs 717, Rs 1,163) as a success, or the loss of creating units after costs (D-091); Rs 1,980 or Rs 2,183 for the afternoon signal, or "twice as much as a day later" (D-087); Rs 3,950 crore (D-081).
**Runs by itself:** Windows tasks "ESW forward log", 11:30 PM and 7:15 AM (D-074, D-075), and "ESW afternoon", 2:32 PM Monday to Friday. Protocol `logs/daily_log.txt`. State on 25 December 2026, 10:05 AM, days in time: evening 2 of 2; metal or future 1 of 2; afternoon 1 of 1; corrected chances 1 of 1; oil and gas 1 partly (USO; BNO and UNG not possible around the change of contract, as the rule says); paper log 1 not possible (Yahoo has no world gold or silver price from 10:25 AM to 8:00 PM of 24 December). **The laptop is switched off at night** (about 1:30 to 3:00 AM until 9:45 to 11:50 AM), so the 7:15 AM run comes late on every day of the week (I-054).
**Next:** answer the user's questions while they study, and repair what they find. P23 becomes VERIFIED after five afternoons in a row in time (AC-23.4; 1 so far, 31 December 2026 at the earliest). **The cloud move (P28) has started (D-102):** the runs work on GitHub and write to the branch `cloud-test`; the laptop still does the runs that count. Key and timer are set (27 December); next: five trading days side by side, 28 December to 1 January; the deck waits for the user's word. Prompt for a later chat: [`HANDOFF.md`](HANDOFF.md).
**Waiting on user:** what happens to the two data releases before the project is made public (D-103, I-064; still private). Else: nothing for the cloud until the five days are over (then yes or no to the switch). Two open questions that block nothing: is the laptop awake at 2:30 PM (OQ-42; at 7:15 AM it is not), can Mirae's people buy another house's ETF (OQ-43)? Advice: a backup of `data/` on another disk. MI-14 waits until after the second Mirae presentation (D-043).
**Commit policy:** commit and push regularly with 2–3 line messages; phase commits after each verified phase (D-003; user instruction 17 Dec 2026).

**Commit IDs changed on 25 December 2026 (D-099).** IDs written before that day are looked up in `records/commit_ids_2026-12-25.csv`. Do not push the old history (`ESW_old_history_2026-12-25.bundle`).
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
| P22 | Final validation, summary, report (deck postponed) | VERIFIED | 2026-12-23 | 2026-12-23 | 2026-12-25 | [P22](walkthroughs/P22_walkthrough.md) | [P22](acceptance/P22_acceptance.md) | | D-078 to D-082; signed off by the user (D-100) |
| P23 | Afternoon signal | IMPLEMENTED | 2026-12-23 | 2026-12-24 | | [P23](walkthroughs/P23_walkthrough.md) | [P23](acceptance/P23_acceptance.md) | five live afternoons (AC-23.4), 1 so far | D-085 to D-087; F95 to F101 |
| P24 | Contra trade with prices of the same hour; creating units | VERIFIED | 2026-12-24 | 2026-12-24 | 2026-12-24 | [P24](walkthroughs/P24_walkthrough.md) | [P24](acceptance/P24_acceptance.md) | | D-088 to D-091; F102 to F109. Main test of the trade not met |
| P25 | Risk screen and alarm, second version | VERIFIED | 2026-12-24 | 2026-12-24 | 2026-12-24 | [P25](walkthroughs/P25_walkthrough.md) | [P25](acceptance/P25_acceptance.md) | | D-095, D-096; F116 to F121. All three marks not met; trial log runs |
| P26 | US oil and gas ETFs: spot against future | VERIFIED | 2026-12-24 | 2026-12-24 | 2026-12-24 | [P26](walkthroughs/P26_walkthrough.md) | [P26](acceptance/P26_acceptance.md) | | D-093, D-094; F110 to F115. Gas forecast met, USO 2020 to 2024 and the pair not |
| P27 | Put together, reviewed, closed | VERIFIED | 2026-12-24 | 2026-12-24 | 2026-12-25 | [P27](walkthroughs/P27_walkthrough.md) | [P27](acceptance/P27_acceptance.md) |  | D-097, D-098; F122 to F124. Closed MI-12 and P22 (D-100) |
| P28 | Off the laptop | IN_PROGRESS | 2026-12-25 | | | | | five trading days side by side, then the user's yes | D-102, I-061 to I-063 |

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
| Afternoon rule hash | `8248287e03ce60e953a814943db7fc0369c66f48a5ab7e29f717b2744af716b4` | D-086 |
| Contra rule hash | `e95c3b57c943ac1a2a95e32b224f96d796d151ecd08ecde1dd9a63e4cffea5c2` | D-089 |
| Contra runs (final) | `20261223-200413_contra_choice`, `20261223-200429_contra_second`, `20261223-200321_contra_units` | P24 |
| Oil and gas rule hash | `eb5ceff0ed598ac955ea67c6a51482dc3b2cf07a632302e802681809e7bd0d3c` | D-093 |
| Oil and gas runs (final) | `20261224-094306_oilgas_learn`, `20261224-095741_oilgas_exam` | P26 |
| Screen rule hash | `2411abd6ef8362f28309fc87e816c043011fe096bc8975767d347fbd201755c6` | D-095 |
| Screen run (final) | `20261224-102341_screen` | P25 |
| Afternoon test run | `20261223-183615_afternoon` | P23 |
| Business value run | `20261223-161539_value` (loss against the metal price, D-081; all other figures as in `20261223-122552_value`) | P20, P21, P22 |
| Production models | the frozen cards of P17 (`config/model_configs/`), fitted each January on all earlier years up to 16 Nov 2026; no other model | P21 (D-075) |
