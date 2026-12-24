# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase.

**P26 is done and reviewed. Next is P25, risk screen and alarm, second version, then P27 (D-092). P23 is VERIFIED only after five live afternoons in a row. Plan: [`P23_to_P28_Better_Results_Plan.md`](../docs/technical/phases/P23_to_P28_Better_Results_Plan.md).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P24 and P26 are built and checked. Now start phase P25, "Risk screen and alarm, second version", from the plan for better results. After it comes P27 (D-092).

Read first, in this order: CLAUDE.md; docs/technical/phases/P23_to_P28_Better_Results_Plan.md (sections 1 to 5 and P25); records/STATUS.md; decisions D-072, D-075, D-076 and D-082 to D-094; findings F37, F42, F58, F64, F74, F77, F82, F95 to F115; issues I-040 and I-044 to I-050; records/walkthroughs/P26_walkthrough.md and P21_walkthrough.md; docs/operations/AFTERNOON.md, PAPER_LOG.md, OILGAS_LOG.md, FALLBACK.md; docs/stakeholder/ for the pitch (WATCH and HIGH) and what was said about October 2025 and January to February 2026 (00:55).

Before you build, tell me in a few plain lines:
1. What you understood, and what P25 will give me at the end.
2. The live logs. Evening: logs/daily_log.txt and reports/forward/scorecard.md, evenings written in time since 23 December 2026, any missing. Afternoon: outputs/forward_log/afternoon.csv and reports/forward/afternoon_scorecard.md, afternoons written before 2:45 PM since 24 December 2026 (24 December was in time), any missing and why (25 December is a holiday). Paper log: outputs/forward_log/contra_paper.csv, days since 24 December 2026. New, oil and gas: outputs/forward_log/oilgas.csv and reports/forward/oilgas_scorecard.md, US days since 24 December 2026. If five afternoons in a row were in time, close AC-23.4 and set P23 to VERIFIED. If an evening is missing: `python -m esw daily`, but not while a Windows task runs (2:32 PM, 11:30 PM, 7:15 AM). A missed afternoon is never filled in later.
3. How NSE's live fund value compared with the NAV of the same days (columns mirae_inav, mirae_value_est, mirae_price_nse), and whether our own estimate was empty again (I-050).
Then go on with P25 without waiting for me.

What P25 must answer:
- When the screen says HIGH or WATCH, how often does a lasting breakdown really follow: gold and silver apart, calm and storm apart? Today HIGH says about 20%; true were 38% in the silver storms, 2% outside them, 4% in gold.
- Can the chances be corrected with nothing but what was known on the day, year by year?
- Can false alarms in calm markets be at least halved without losing a warning in the two storms?

Rules that must not be broken:
- Only the ETFs the Head of ETF Products named; here Indian gold and silver ETFs, Mirae's two first.
- Be modest: 31 of the 39 silver breakdowns of single funds fall into October 2025 and January 2026, so these are two events. No higher score can be proven. Success is honest chances and fewer false alarms.
- Data check first, then the rule in writing with pass marks, committed before any result. The Indian years 2024 to 2026 are used up: test by leaving out one storm at a time and say that it is a second look.
- If the plain correction of chances (T25.2) is not beaten by relearning the card (T25.3), take the plain correction.
- Count events, not fund-days. Compare only the same cases. A stress test must be able to make the result worse. Before believing a very good result, write down from which figures "said" and "true" are made (I-048).
- After changing code that makes a table, make the table again and test the file, not only the code (I-046). Never change a module while a job that uses it runs. A habit of a source measured on old years must be checked on new ones (I-049).
- Build beside the old system. The live logs (monitors.csv, afternoon.csv, contra_paper.csv, oilgas.csv), the frozen cards and the rule files in config/ stay as they are. The alarm in the live log keeps its rule; the new version stands beside it. Way back: tag fallback-2026-12-23 and D:\Code\Mirae\ESW_fallback_2026-12-23.
- Every figure must be true: Mirae's quant will check. Figures come from code, never typed. An independent reviewer with own code, starting from the raw files, checks before the phase is called verified.
- Do not quote: for P23 Rs 1,980, Rs 2,183, "twice as much" (right: about Rs 1,100 a day later to Rs 2,000 the same day on Rs 1 lakh, gold only, 53 of 56 episodes, 2010 to 2023). For P24 the same-day trade (+Rs 717, +Rs 1,163) as a success, or the loss of creating units after costs. For P26 any gain of an oil or gas pair, or USO's good figures since April 2024 without the limit in D-094. No further versions of the contra trade or of the pairs.
- Nothing for Mirae now: no deck, notes, summary, report, PDF or sign-off request until I ask. No cloud move until I say so. Mirae cannot be asked for data until after my second presentation.
- Free prices are for research only.

How to work: decide yourself and choose what brings the best true result; tell me what you decided. Plain words, simple rupee examples, no statistics terms in questions to me; times with AM and PM; commit and push regularly to main, 2 to 3 lines, no attribution lines; at most 4 workers with 2 threads each (16 GB of memory); scripts that finish in about a minute. Run the tests in groups side by side, never pytest without a list of files, and tests/integration/test_rebuild_determinism.py only alone. At the end: acceptance report, walkthrough, all records updated, and a new handoff prompt for P27. One phase per chat: stop after P25.
```
