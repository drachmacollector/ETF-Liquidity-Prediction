# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase.

**P24 is done and reviewed: the contra trade fails its main test. Next is P27, put together and checked. P25 (right-sized chances of the risk screen) and P26 (US oil and gas ETFs) can come first if the user says so. P23 is VERIFIED only after five live afternoons. Plan: [`P23_to_P28_Better_Results_Plan.md`](../docs/technical/phases/P23_to_P28_Better_Results_Plan.md).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P24 are built and checked. Now start phase P27, "put together, checked, closed", from the plan for better results. (If I write "P25 first" or "P26 first" below, do that phase instead.)

Read first, in this order: CLAUDE.md; docs/technical/phases/P23_to_P28_Better_Results_Plan.md (sections 1 to 5, P25, P27); records/STATUS.md; decisions D-082 to D-091; findings F67 to F75, F81 to F85, F95 to F109; issues I-039 to I-047; records/walkthroughs/P24_walkthrough.md; reports/contra/contra_tests.md; reports/afternoon/afternoon_tests.md; docs/operations/AFTERNOON.md, FALLBACK.md, USER_GUIDE.md.

Before you build, tell me in a few plain lines:
1. What you understood, and what P27 will give me at the end.
2. The live logs. Evening: logs/daily_log.txt and reports/forward/scorecard.md, evenings written in time since 23 December 2026, any missing. Afternoon: outputs/forward_log/afternoon.csv and reports/forward/afternoon_scorecard.md, afternoons written before 2:45 PM since 24 December 2026, any missing and why (25 December is a holiday). If five in a row were in time, close AC-23.4 and set P23 to VERIFIED. If an evening is missing: `python -m esw daily`, but not while a Windows task runs (2:32 PM, 11:30 PM, 7:15 AM). A missed afternoon is never filled in later.
3. How NSE's live fund value compared with the NAV of the same days (columns mirae_inav, mirae_value_est, mirae_price_nse).
4. Ask me once, in plain words: shall the same-day contra trade run as a paper log (OQ-44), and do I want P25 or P26 before closing? Go on with P27 without waiting.

What P27 must give: dashboard page "Now" (afternoon signal, age of the prices), the contra answer with its table and where the money goes, units needed for GOLDETF and SILVERAG, the evening brief with one new block on what the afternoon said, one scorecard for both logs, internal report and requirement table updated, everything rebuilt in a clean copy, two independent reviewers (figures, sentences). Then ask me whether the project is finished.

Rules that must not be broken:
- Only the ETFs the Head of ETF Products named: Indian gold and silver ETFs (Mirae's GOLDETF and SILVERAG first), US commodity ETFs. No overseas ETFs, no other countries.
- Build beside the old system. The three evening signals, outputs/forward_log/monitors.csv, afternoon.csv, config/afternoon_rule.md, config/contra_rule.md and the frozen files stay as they are. Way back: tag fallback-2026-12-23 and D:\Code\Mirae\ESW_fallback_2026-12-23.
- No further versions of the contra trade. 2024 to 2026 are used up.
- Every figure must be true: Mirae's quant will check. Figures come from code, never typed.
- After changing code that makes a table, make the table again and test the file, not only the code (I-046). Never change a module while a job that uses it runs.
- Do not quote: for P23 Rs 1,980, Rs 2,183, "twice as much" (right: about Rs 1,100 a day later to Rs 2,000 the same day on Rs 1 lakh, gold only, 53 of 56 episodes, 2010 to 2023). For P24 the same-day trade (+Rs 717, +Rs 1,163) as a success, or the loss of creating units after costs. Right: a day later it does not pay (+Rs 276, range -193 to +754); on the same day it is not firm.
- Nothing for Mirae now: no deck, notes, summary, report, PDF or sign-off request until I ask. No cloud move until I say so. Mirae cannot be asked for data until after my second presentation.
- Prices from Yahoo, HistData, Dukascopy and NSE's page are free for research only.

How to work: plain words, rupee examples, no statistics terms in questions to me; times with AM and PM; commit and push regularly to main, 2 to 3 lines, no attribution lines; at most 4 workers with 2 threads each (16 GB of memory); scripts that finish in about a minute. Run the tests in groups side by side, never pytest without a list of files, and tests/integration/test_rebuild_determinism.py only alone. At the end: acceptance report, walkthrough, all records updated, and a new handoff prompt. One phase per chat.
```
