# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase.

**P00 to P27 are built. Open: the user's yes that the project is finished (MI-12, P22, P27, tag), and five live afternoons in a row (P23). No phase is waiting to be built; P28 (cloud) and the deck only on the user's word.**

**Commit IDs changed on 25 December 2026 (D-099): old IDs in logs and records are looked up in `records/commit_ids_2026-12-25.csv`. A cloud session must set the user's git name before its first commit (I-058).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P27 are built and checked. This chat looks after the live logs and closes what is still open. Do not start P28 (cloud), a deck or any new search unless I say so.

Read first: CLAUDE.md; records/STATUS.md; records/PROJECT_STATE.md; reports/forward/all_logs.md; logs/daily_log.txt; decisions D-082 to D-098; findings F95 to F124; issues I-030, I-050 and I-054 to I-057; docs/operations/RUNBOOK.md and AFTERNOON.md.

Tell me in a few plain lines:
1. The five live logs (`python -m esw.brief.together` makes reports/forward/all_logs.md new): days in time, late, partly, missing, and why. An evening that is missing: `python -m esw daily`, but not while a Windows task runs (2:32 PM, 11:30 PM, 7:15 AM). A missed afternoon, and a missed line of the oil and gas log or the corrected chances, is never filled in later.
2. How NSE's live fund value compared with the NAV of the same days, and how often our own estimate was empty (I-050).
3. What any signal said, and what became of it. Counts, not results, until the scorecard says "enough".

Then:
- If five afternoons in a row were in time: close AC-23.4 (records/acceptance/P23_acceptance.md) and set P23 to VERIFIED.
- If I have said that the project is finished: MI-12 part C done, P22 and P27 to VERIFIED, tag v3.0-research-complete, push the tag.
- If the first oil and gas or paper lines are there: open the pages Now, Contra trade and US oil and gas ETFs once and check that they read well (scripts/start_dashboard.bat). They had no line yet when they were built.
- Whatever fails: write it into records/ISSUES.md, repair it, test it, tell me in one line.

How each result may be told: STATUS.md, "Do not quote", and D-087, D-091, D-094, D-096, D-098.

Rules that must not be broken:
- Only the ETFs the Head of ETF Products named; Mirae's two funds first.
- The live logs, the frozen cards and the rule files in config/ stay as they are. Way back: tag fallback-2026-12-23 and D:\Code\Mirae\ESW_fallback_2026-12-23.
- Figures come from code, never typed. After changing code that makes a table, make the table again and test the file.
- Nothing the daily runs need is changed between 2:30 and 2:40 PM, 11:30 and 11:45 PM or 7:15 and 7:30 AM.
- Nothing for Mirae (deck, notes, summary, PDF) until I ask. No cloud move until I say so. Mirae cannot be asked for data until after my second presentation. Free prices are for research only.

How to work: decide yourself and tell me what you decided. Plain words, rupee examples, no statistics terms; times with AM and PM; commit and push to main, 2 to 3 lines, no attribution lines; at most 4 workers with 2 threads each. Run the tests in groups side by side, never pytest without a list of files, and tests/integration/test_rebuild_determinism.py only alone. At the end update all records and this handoff.
```
