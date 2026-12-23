# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase.

**P24 is half done. Paste the block below, with this first line added: "P24 was begun on 24 December 2026; go on from 'State of P24' in records/HANDOFF.md."**

## State of P24

Done: T24.1 to T24.3 (D-088, F102, I-044, I-045). Code: `esw.ingest.histdata`, `esw.ingest.dukascopy`, `esw.contra.clock`, `esw.contra.check`. No trade result has been looked at.

Next, in this order:
1. Finish I-045 (two commands), log the files of `data/raw/in_sid/` with checksums, unit tests for the new code.
2. Write and commit `config/contra_rule.md` before any result. Draft: (a) H-TRADE with both prices of 3:00 to 3:30 PM, entry the day after; (b) entry on the day itself, signal from the day's average price less the closing half hour (35% taken off, F96) against yesterday's NAV moved with the future, ratio of the opening only; (c) as (b), out the day after half the gap is gone, at most 20 days. Judged per episode at Rs 1 lakh on 2015 to 2023, whole 95% range above 0 for (a), 98% for (b) and (c) because they are extra tries; then 2024 to 2026 once, same sign without the storms. Beside it: doubled costs, future 0.3% dearer, days with 50 trades, Rs 10 lakh, night prices on the same cases, another big ETF instead of the future.
3. Copy `dear_etf.py` to `esw.contra`; with night prices the copy must give the old trades exactly. Development years with the normal store, later years with `held_out.settings_for("in_all")`.
4. Part B. Read so far: GOLDETF 1,10,000 units = 1 kg (SID May 2025, p. 8 and 52); SILVERAG 30,000 units = 30 kg (SID November 2024, p. 10 and 39). Direct deals at the price at which the metal is really bought, no cut-off time (SILVERAG p. 56); others above Rs 25 crore; charges borne by the market maker, amount not stated; GOLDETF p. 27 and 28: units may be suspended when gold is short. SILVERAG's newest SID is of 30 November 2026 (AMFI).
5. When it was impossible: a blog (Cofacto, 16 October 2026) says six fund houses stopped direct gold ETF purchases above Rs 25 crore in June 2026, and Kotak, UTI and HDFC in October 2026. Second-hand; look for the fund houses' notices and whether market makers were exempt.

**P23 (afternoon signal) is built, tested and reviewed and runs at 2:32 PM; five live afternoons are missing before it is VERIFIED. Next is P24. Plan: [`P23_to_P28_Better_Results_Plan.md`](../docs/technical/phases/P23_to_P28_Better_Results_Plan.md).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P23 are built and checked. Now start phase P24, "contra trade with prices of the same hour, and creating units", from the plan for better results.

Read first, in this order: CLAUDE.md; docs/technical/phases/P23_to_P28_Better_Results_Plan.md (sections 1 to 5 and P24); records/STATUS.md; decisions D-082 to D-087; findings F55 to F57, F88 to F101; issues I-039 to I-043; records/walkthroughs/P23_walkthrough.md; reports/afternoon/afternoon_tests.md; docs/operations/AFTERNOON.md and FALLBACK.md.

Before you build, tell me in a few plain lines:
1. What you understood, and what P24 will give me at the end.
2. The live logs. Evening: what logs/daily_log.txt and reports/forward/scorecard.md say, evenings written in time since 23 December 2026, any missing. Afternoon: outputs/forward_log/afternoon.csv and reports/forward/afternoon_scorecard.md, afternoons written before 2:45 PM since 24 December 2026, any missing and why. If five in a row were in time, close AC-23.4 and set P23 to VERIFIED. If an evening is missing: `python -m esw daily`, but not while a Windows task runs (2:32 PM, 11:30 PM, 7:15 AM). A missed afternoon is never filled in later.
3. How NSE's live fund value compared with the NAV of the same days (columns mirae_inav, mirae_value_est, mirae_price_nse).
Then go on with P24 without waiting for me.

What P24 must answer: "This is trading at a premium, futures are available, I take a contra position: what is my possible earning?" with ETF and future at the same hour (part A), and what the fund house or a market maker can earn by creating units (part B).

Rules that must not be broken:
- Only the ETFs the Head of ETF Products named: Indian gold and silver ETFs (Mirae's GOLDETF and SILVERAG first), US commodity ETFs. No overseas ETFs, no other countries, not even as a test.
- Build beside the old system. The three evening signals, outputs/forward_log/monitors.csv, afternoon.csv, config/afternoon_rule.md and the frozen files stay as they are. src/esw/trading/dear_etf.py is frozen: copy, do not edit. Way back: tag fallback-2026-12-23 and D:\Code\Mirae\ESW_fallback_2026-12-23.
- First prove the estimate of the future at 3:15 PM (T24.3). Go on only if its typical error is clearly below the gaps we trade (target below 0.3%).
- Write each rule down and commit it before you look at any result. Choose on 2015 to 2023; 2024 to 2026 are used up. Never change a rule until a failed test passes.
- A signal and a purchase never share a price, not even in part (F96). Compare only the same cases (I-040). A stress test must be able to make the result worse. Count episodes, not days. Always show the result without October 2025 and January to February 2026, gold and silver apart, and the cases since April 2026.
- Every figure must be true: Mirae's quant will check. Figures come from code, never typed. An independent reviewer with own code, starting from the raw files, checks before the phase is called verified.
- Do not quote for P23: Rs 1,980, Rs 2,183, "twice as much". Right is about Rs 1,100 (a day later) to Rs 2,000 (same day) on Rs 1 lakh, gold only, 53 of 56 episodes, 2010 to 2023.
- Nothing for Mirae now: no deck, notes, summary, report, PDF or sign-off request until I ask. No cloud move until I say so. Mirae cannot be asked for data until after my second presentation.
- FYERS is not needed (D-084). Prices from Yahoo, Dukascopy and NSE's page are free for research only. Dukascopy: one request every 6 seconds, in the background.
- If part A fails: say so plainly, do not try further versions, and show what is left (the choice of the fund, creating units in time).

How to work: plain words, rupee examples, no statistics terms in questions to me; times with AM and PM; commit and push regularly to main, 2 to 3 lines, no attribution lines; at most 4 workers with 2 threads each (16 GB of memory); scripts that finish in about a minute. Run the tests in groups side by side, never pytest without a list of files, and tests/integration/test_rebuild_determinism.py only alone. At the end: acceptance report, walkthrough, all records updated, and a new handoff prompt for the next phase (P25, or P27 if P24 fails). One phase per chat: stop after P24.
```
