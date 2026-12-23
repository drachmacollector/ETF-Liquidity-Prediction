# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase.

**The project is built, checked and running (P00 to P22). Next is P23, the first of the phases for better results. Plan: [`P23_to_P28_Better_Results_Plan.md`](../docs/technical/phases/P23_to_P28_Better_Results_Plan.md).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P22 are built and checked. Now start phase P23, "the afternoon signal", from the plan for better results.

Read first, in this order: CLAUDE.md; docs/technical/phases/P23_to_P28_Better_Results_Plan.md (all of it, it is the plan); records/STATUS.md; decisions D-078 to D-084; findings F67 to F94; notebooks/p23_exploration/README.md and same_afternoon.py; docs/operations/FALLBACK.md.

Before you build, tell me in a few plain lines:
1. What you understood, and what P23 will give me at the end.
2. What logs/daily_log.txt and reports/forward/scorecard.md say: how many evenings were written in time since 23 December 2026, what did they say, is one missing? If a day is missing: `python -m esw daily`, but not while the Windows task runs (11:30 PM and 7:15 AM).
Then go on with P23 without waiting for me. Ask only the two questions of section 5 of the plan.

Rules that must not be broken:
- Only the ETFs the Head of ETF Products named: Indian gold and silver ETFs (Mirae's GOLDETF and SILVERAG first), US commodity ETFs. No overseas ETFs, no other countries, not even as a test.
- Build beside the old system. The three live signals, outputs/forward_log/monitors.csv and the frozen files stay as they are. Way back: tag fallback-2026-12-23 and D:\Code\Mirae\ESW_fallback_2026-12-23.
- Write each rule down and commit it before you look at any result. 2024 to 2026 are used up: a result there is an idea, not proof. Never change a rule until a failed test passes.
- A signal and a purchase never use the same price. Count episodes, not days. Always show the result without October 2025 and January to February 2026, gold and silver apart, and how many cases came since April 2026.
- Every figure must be true: Mirae's quant will check. Figures come from code, never typed. An independent reviewer with own code checks before the phase is called verified.
- The first look (Rs 1,980 on Rs 1 lakh, 14 of 16 episodes, against Rs 960 at the next close) is not reviewed. Test it, do not trust it. Section 3 of the plan lists its weak points.
- Nothing for Mirae now: no deck, notes, summary, report, PDF or sign-off request until I ask. No cloud move until I say so.
- FYERS is not needed and its free plan does not reach back far enough (D-084). Some prices are free for research only.
- Mirae cannot be asked for data until after my second presentation.
- If P23 fails, say so plainly and show what is left of it. The plan says what to do then.

How to work: plain words, rupee examples, no statistics terms in questions to me; times with AM and PM; commit and push regularly to main, 2 to 3 lines, no attribution lines; at most 4 workers with 2 threads each (16 GB of memory); scripts that finish in about a minute. At the end: acceptance report, walkthrough, all records updated, and a new handoff prompt for P24. One phase per chat: stop after P23.
```
