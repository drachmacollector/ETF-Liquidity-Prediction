# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**P21 is verified: daily brief, dashboard and scorecard run. P22 (deck, final report) is the last phase.**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P21 are verified. Next is P22, the last phase.

THE GOAL, before anything else: section "THE GOAL" in CLAUDE.md (G1 to G7, D-070). G1 to G7 are built and checked; what is missing is the form for senior management: a short deck and a final report. Every figure must be true: Mirae's quant will check.

Read first, in this order: CLAUDE.md, records/STATUS.md, reports/value/value_one_page.md, records/FINDINGS.md (F67 to F80 and section 5), decisions D-070 to D-077, open items in records/ISSUES.md, records/walkthroughs/P21_walkthrough.md, docs/operations/RUNBOOK.md, docs/technical/phases/P22_*.md, docs/stakeholder/Pitch_Deck_Summary.md. Then start the dashboard (scripts/start_dashboard.bat) and look at every page once. Then tell me in a few plain lines what you understand and how you will start.

Start: look at logs/daily_log.txt and reports/forward/scorecard.md. The first live evening of the three signals is the data of 23 December 2026. How many evenings were written in time, what did they say? If a day is missing: `python -m esw daily`, not while the Windows task runs (11:30 PM and 7:15 AM).

Goal of this chat, P22:
1. Deck for the panel and senior management, about ten slides, numbers first, no statistics terms: the question of the meeting, the answer, the proof, what to do on Monday. With pictures of the dashboard: Mirae page on 21 January 2026, risk screen of SILVERAG on 14 October 2025 (the pitched mock-up, now real, F74; say also that it was back at WATCH on the 15th, that it gives the chance and not the direction, and that it stood at HIGH on 32 evenings), price chain, alarm history, money.
2. Two-page summary and a final report that names every claim, its source and its limits; the failures in two lines each.
3. Live scorecard as it stands on that day, only lines written in time, no claim beyond the counts.
4. Audit: 20 figures of deck and report recomputed from raw tables by an independent reviewer; requirement table (docs/stakeholder/Requirements_Traceability.md) with a final state for every row.
5. MI-12 with me: sign-off of deck and report, hosting yes or no (the wording of brief and dashboard is accepted, 23 December 2026).
6. Readiness checklist, records, tag.

What to know:
- Figures come from `esw.value.report.facts`, `esw.brief.records` and `esw.brief.exam`; never type one by hand. `esw daily --no-update` rebuilds brief, dashboard tables and scorecard in 20 seconds.
- Rupee figures of P20 were corrected in D-076 (overpaid Rs 2,855 crore, given away Rs 6,767 crore): older reports and notes hold the first count.
- Breakdown card: good for silver, far too high for gold (F74). Always show it per metal.
- Asterisk: the alarm and "another gold ETF" were found after the years had been seen. No asterisk: the premium call's cards and the breakdown card (frozen before the years were opened); its 1% limit and size repair were set later.
- Say "less dear", not "cheaper". Holder switch only for those who pay little tax. In silver no fund recommendation. SILVERAG is not cheaper than SILVERBEES.
- World price in the chain: New York close of the evening before.
- Do not start new searches for trades or signals.
- Union Budget 1 February 2027 is expected, not announced (reference/coming_dates_in.csv). After it: check the import duty the same evening (runbook).
- Some prices are free for research only (IBJA, republished MCX files): Mirae needs its own licences for more. The GitHub project is private (D-077): no link to it for Mirae, send files.
- The daily run stays on my laptop until the project is finished. Do not start the move to the cloud before I say so; the plan is docs/operations/CLOUD_MOVE.md (MI-16), as the very last step after P22.
- Write times with AM and PM.
- Mirae cannot be asked for data until after my second presentation. MI-15 (screenshots 28 Jan to 4 Feb 2027) is optional.

How to work: plain words, rupee examples, no statistics terms in questions to me; regular commits; at most 4 workers with 2 threads each (16 GB of memory); an independent review before a phase is called verified; all records updated at the end.
```
