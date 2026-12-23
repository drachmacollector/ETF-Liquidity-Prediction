# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase.

**P24 is done and reviewed; the paper log of the same-day contra trade runs. Next is P26, US oil and gas ETFs, then P25, then P27 (D-092). P23 is VERIFIED only after five live afternoons. Plan: [`P23_to_P28_Better_Results_Plan.md`](../docs/technical/phases/P23_to_P28_Better_Results_Plan.md).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P24 are built and checked. Now start phase P26, "US oil and gas ETFs: spot against future", from the plan for better results. After it come P25 and P27 (D-092).

Read first, in this order: CLAUDE.md; docs/technical/phases/P23_to_P28_Better_Results_Plan.md (sections 1 to 5 and P26); records/STATUS.md; decisions D-082 to D-092; findings F1, F15, F27, F95 to F109; issues I-040 and I-044 to I-047; records/walkthroughs/P24_walkthrough.md; docs/operations/AFTERNOON.md, PAPER_LOG.md, FALLBACK.md; docs/stakeholder/ for what the Head of ETF Products said about the US and about spot against futures (28:17, 31:39, 34:44).

Before you build, tell me in a few plain lines:
1. What you understood, and what P26 will give me at the end.
2. The live logs. Evening: logs/daily_log.txt and reports/forward/scorecard.md, evenings written in time since 23 December 2026, any missing. Afternoon: outputs/forward_log/afternoon.csv and reports/forward/afternoon_scorecard.md, afternoons written before 2:45 PM since 24 December 2026, any missing and why (25 December is a holiday). Paper log: outputs/forward_log/contra_paper.csv, days since 24 December 2026. If five afternoons in a row were in time, close AC-23.4 and set P23 to VERIFIED. If an evening is missing: `python -m esw daily`, but not while a Windows task runs (2:32 PM, 11:30 PM, 7:15 AM). A missed afternoon is never filled in later.
3. How NSE's live fund value compared with the NAV of the same days (columns mirae_inav, mirae_value_est, mirae_price_nse).
Then go on with P26 without waiting for me.

What P26 must answer:
- "Oil rose 10%, why did USO rise only 4%?" An exact split for USO, BNO and UNG: oil, change of contracts, fee, rest. It must add up.
- How much will the ETF fall behind in the next 20 trading days, seen from the distance between the contracts today, and how often was that right?
- Can a pair earn it: USO against USL, UNG against UNL, both at the same closing time, after spreads and borrowing fees?

Rules that must not be broken:
- Only the ETFs the Head of ETF Products named: US commodity ETFs, here oil and gas (USL and UNL allowed, D-092), and Indian gold and silver ETFs. No overseas ETFs of Indian houses, no other countries.
- Data check first, then the rule in writing with pass marks, committed before any result. Learn on years to 2019. The years 2020 to 2026 were not opened for this question: open them once, after the rule is written.
- Traps: USO changed what it holds in spring 2020; reverse splits of USO and UNG; USL and UNL trade little, so their spread decides; the 2020 oil crash is one event. EIA spot prices come ten days late (F27): use futures.
- A signal and a trade never share a price. Compare only the same cases. A stress test must be able to make the result worse. Count episodes, not days. Show the result without the spring of 2020, and oil and gas apart.
- After changing code that makes a table, make the table again and test the file, not only the code (I-046). Never change a module while a job that uses it runs. Test the clock and the contract dates of every source against a second one.
- Build beside the old system. The live logs (monitors.csv, afternoon.csv, contra_paper.csv), config/afternoon_rule.md, config/contra_rule.md and the frozen files stay as they are. Way back: tag fallback-2026-12-23 and D:\Code\Mirae\ESW_fallback_2026-12-23.
- Every figure must be true: Mirae's quant will check. Figures come from code, never typed. An independent reviewer with own code, starting from the raw files, checks before the phase is called verified.
- Do not quote: for P23 Rs 1,980, Rs 2,183, "twice as much" (right: about Rs 1,100 a day later to Rs 2,000 the same day on Rs 1 lakh, gold only, 53 of 56 episodes, 2010 to 2023). For P24 the same-day trade (+Rs 717, +Rs 1,163) as a success, or the loss of creating units after costs. No further versions of the contra trade.
- Nothing for Mirae now: no deck, notes, summary, report, PDF or sign-off request until I ask. No cloud move until I say so. Mirae cannot be asked for data until after my second presentation.
- Free prices are for research only.

How to work: decide yourself and choose what brings the best true result; tell me what you decided. Plain words, simple money examples, no statistics terms in questions to me; times with AM and PM; commit and push regularly to main, 2 to 3 lines, no attribution lines; at most 4 workers with 2 threads each (16 GB of memory); scripts that finish in about a minute. Run the tests in groups side by side, never pytest without a list of files, and tests/integration/test_rebuild_determinism.py only alone. At the end: acceptance report, walkthrough, all records updated, and a new handoff prompt for P25. One phase per chat: stop after P26.
```
