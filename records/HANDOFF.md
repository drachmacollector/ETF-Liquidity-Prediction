# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**The project is built, checked and running. The user wants better results before anything goes to Mirae (D-082). Proposed next phase: P23.**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P21 are verified, P22 is done (sign-off rests). Next is P23, better results: decision D-082, findings F88 to F94.

Read first: CLAUDE.md, records/STATUS.md, records/PROJECT_STATE.md, reports/final/Technical_Report.md, records/FINDINGS.md (F67 to F87 and section 5), decisions D-070 to D-081, records/ISSUES.md (I-030, I-034 to I-038), records/walkthroughs/P22_walkthrough.md.

Start: look at logs/daily_log.txt and reports/forward/scorecard.md. How many evenings were written in time since 23 December 2026, what did they say, is one missing? If a day is missing: `python -m esw daily`, not while the Windows task runs (11:30 PM and 7:15 AM). Tell me in a few plain lines.

Then only what I ask for. Possible next steps:
- P23 as proposed in D-082 and D-083, if I have said go. Only Indian gold and silver ETFs, US commodity ETFs as today; no overseas ETFs, no other countries. Build beside the old system, never change the three live signals. Way back: docs/operations/FALLBACK.md.
- Nothing for Mirae (no summary, report, deck) until I ask. My sign-off (MI-12) and the tag `v2.0-research-complete` come when I call the project finished.
- Cloud move of the daily run (MI-16, docs/operations/CLOUD_MOVE.md): only when I say "start the cloud move".
- Deck for the second presentation: only when I ask (D-078). Figures from src/esw/final/ledger.py, pictures from src/esw/final/pictures.py, points and questions in FINDINGS section 5.
- After the Union Budget (1 February 2027 expected): did the import duty change? The same evening one row in reference/duty_india.csv.

What to know:
- After any change of a figure: `python -m esw value build`, `desk --base`, `daily --no-update`, `report final`. Never type a figure by hand: the build refuses it.
- Do not quote: Rs 3,950 crore behind metal (now 3,190, D-081), runs before 20261223-161539_value for that figure.
- The risk screen works in storms (silver 47 of 123 at HIGH), hardly outside them (3 of 124); in gold it says far too much (9 of 236). Always say it.
- The ten days of warning before October 2025 come from the part of the alarm found afterwards; the part fixed beforehand came on the day of the break.
- "Another gold ETF" is a smaller loss, not a profit; the last case was on 16 February 2026.
- 5 of 16 tests fixed beforehand are met, none of the 3 main ones.
- Say "less dear", not "cheaper". Holder switch only for those who pay little tax. In silver no fund recommendation. SILVERAG is not cheaper than SILVERBEES.
- No unseen Indian year is left. New rules are judged only on minute prices of 2018 to 2023, if they can be had, or on live days.
- Some prices are free for research only. The GitHub project is private: no link to it for Mirae, send files.
- Mirae cannot be asked for data until after my second presentation. MI-15 (screenshots 28 January to 4 February 2027) is optional.

How to work: plain words, rupee examples, no statistics terms in questions to me; times with AM and PM; regular commits; at most 4 workers with 2 threads each (16 GB of memory); all records updated at the end.
```
