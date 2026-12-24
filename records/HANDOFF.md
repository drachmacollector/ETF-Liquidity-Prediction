# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase.

**P25 is done and reviewed. Next is P27, put together, checked, closed (D-092). P23 is VERIFIED only after five live afternoons in a row. Plan: [`P23_to_P28_Better_Results_Plan.md`](../docs/technical/phases/P23_to_P28_Better_Results_Plan.md).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P26 are built and checked. Now start phase P27, "Put together, checked, closed", from the plan for better results. It is the last phase before the project can be called finished.

Read first, in this order: CLAUDE.md; docs/technical/phases/P23_to_P28_Better_Results_Plan.md (sections 1, 2, P27 and 9); records/STATUS.md; records/PROJECT_STATE.md; decisions D-070, D-075, D-076 and D-082 to D-096; findings F67 to F121; issues I-040 to I-053; records/walkthroughs/P21, P22, P23, P24, P25 and P26; docs/operations/AFTERNOON.md, PAPER_LOG.md, OILGAS_LOG.md, SCREEN_LOG.md, FALLBACK.md, RUNBOOK.md; docs/stakeholder/Requirements_Traceability.md.

Before you build, tell me in a few plain lines:
1. What you understood, and what P27 will give me at the end.
2. The live logs. Evening: logs/daily_log.txt and reports/forward/scorecard.md, evenings written in time since 23 December 2026, any missing. Afternoon: outputs/forward_log/afternoon.csv and reports/forward/afternoon_scorecard.md, afternoons written before 2:45 PM since 24 December 2026 (24 December was in time), any missing and why (25 December is a holiday). Paper log: contra_paper.csv. Oil and gas: oilgas.csv. New, corrected chances on trial: outputs/forward_log/screen.csv and reports/forward/screen_scorecard.md, evenings since 24 December 2026. If five afternoons in a row were in time, close AC-23.4 and set P23 to VERIFIED. If an evening is missing: `python -m esw daily`, but not while a Windows task runs (2:32 PM, 11:30 PM, 7:15 AM). A missed afternoon, and a missed line of the trial logs, is never filled in later.
3. How NSE's live fund value compared with the NAV of the same days (columns mirae_inav, mirae_value_est, mirae_price_nse), and whether our own estimate was empty again (I-050).
Then go on with P27 without waiting for me.

What P27 must deliver (T27.1 to T27.6):
- Dashboard: a first page "Now" (afternoon signal with the age of its prices in minutes), the contra answer with its table, units needed for Mirae's funds, a page on US oil and gas ETFs (split between any two dates, today's lines), the risk page with the reading of P25. Old pages stay.
- Evening brief unchanged, with one new block: what the afternoon said and what became of it.
- One scorecard over all five logs (evening, afternoon, paper, oil and gas, corrected chances).
- Technical report and summary updated as internal memory with P23 to P26; requirement table with the new states. Not for Mirae.
- Everything rebuilt in a clean copy, all tests, two independent reviewers (one for figures with own code, one who reads every sentence as Mirae's quant and product head would).
- At the end ask me one question: is the project finished? Only on my yes: MI-12, P22 and P27 to VERIFIED and the tag v3.0-research-complete.

How each result may be told (also on the dashboard):
- P23: about Rs 1,100 (a day later) to Rs 2,000 (same day) on Rs 1 lakh, gold only, 53 of 56 episodes, 2010 to 2023. Never Rs 1,980, Rs 2,183 or "twice as much".
- P24: the contra trade does not pay a day later. Never the same-day trade (+Rs 717, +Rs 1,163) as a success, nor the loss of creating units after costs.
- P25: silver at HIGH since 2024 was followed by a lasting breakdown in 1 of 76 cases in a calm market and 49 of 171 in a tense one, outside the two storms 2 of 60. HIGH counted only in a tense market: false evenings outside the storms 213 to 88, whole false warnings 111 to 77, all 29 storm warnings kept; always with "found after the result" and its price (3 of 4 other warnings since 2024, 16 of 67 in 2016 to 2023). Never "said 29%, true 29%", never the corrected chance as proven. Gold at HIGH: 9 of 236, 3 without the old NAV of 1 February 2026.
- P26: exact split; the forecast for UNG; for USO only with the limit in D-094. No gain of any pair.

Rules that must not be broken:
- Only the ETFs the Head of ETF Products named; Mirae's two funds first.
- No new searches, no further versions of the contra trade, the pairs, the corrected chances or the alarm. P27 puts together what exists.
- The live logs (monitors.csv, afternoon.csv, contra_paper.csv, oilgas.csv, screen.csv), the frozen cards and the rule files in config/ stay as they are. Way back: tag fallback-2026-12-23 and D:\Code\Mirae\ESW_fallback_2026-12-23.
- Every figure must be true: Mirae's quant will check. Figures come from code, never typed. When two tables hold the same version, compare them (I-051). Show every measure of a result, not only the good one, and before "nothing helps" try the plainest rule (I-052).
- After changing code that makes a table, make the table again and test the file (I-046). Never change a module while a job that uses it runs, and nothing the daily run needs between 11:30 and 11:45 PM or 7:15 and 7:30 AM.
- Nothing for Mirae now: no deck, notes, summary, report, PDF or sign-off request until I ask. No cloud move until I say so. Mirae cannot be asked for data until after my second presentation.
- Free prices are for research only.

How to work: decide yourself and choose what brings the best true result; tell me what you decided. Plain words, simple rupee examples, no statistics terms in questions to me; times with AM and PM; commit and push regularly to main, 2 to 3 lines, no attribution lines; at most 4 workers with 2 threads each (16 GB of memory); scripts that finish in about a minute. Run the tests in groups side by side, never pytest without a list of files, and tests/integration/test_rebuild_determinism.py only alone. At the end: acceptance report, walkthrough, all records updated, and a handoff. One phase per chat: stop after P27.
```
