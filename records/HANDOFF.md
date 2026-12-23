# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**P20 is verified. The goal is fixed in `CLAUDE.md` (THE GOAL, G1 to G7, D-070).**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P20 are verified. Next is P21.

THE GOAL, before anything else: section "THE GOAL" in CLAUDE.md (G1 to G7, D-070). G1 to G4 are delivered and checked. This chat builds what Mirae will see: dashboard and daily brief (G7), with G1 to G6 and Mirae's own funds on top. Every figure must be true: Mirae's quant will check.

Read first, in this order: CLAUDE.md, records/STATUS.md, reports/value/value_one_page.md, reports/value/value_annex.md, records/FINDINGS.md (F67 to F73), decisions D-068 and D-070 to D-073, open items in records/ISSUES.md, records/walkthroughs/P20_walkthrough.md, docs/technical/phases/P21_*.md, docs/stakeholder/Pitch_Deck_Summary.md (page 14, risk screen). Then tell me in a few plain lines what you understand and how you will start.

Start: the forward log runs by itself (Windows task "ESW forward log", D-074, docs/operations/DAILY_LOG.md). Look at logs/daily_log.txt for problems, `git pull` is not needed. Do not run `esw monitors` while the task runs. Look at the first live lines of premium_call, market_alarm and buy_other_fund (data of 23 December 2026 on). If a day is missing: `python -m esw monitors --refresh`, then commit outputs/forward_log.

Goal of this chat, P21:
1. Daily brief, one page, India gold and silver first, Mirae's GOLDETF and SILVERAG on top: how dear is each fund and what should be gone in 1, 3 and 5 days (G1); calm, PRESSURE or ALARM with the reasons (G2); which fund to buy instead (G3); price chain of the day and since a chosen date (G4); metal or future (G5); points card, reasons, record and a past case per signal (G6, from esw.explain). Name coming Budget and duty dates (I-023).
2. Dashboard (Streamlit is installed): Mirae page, all funds, alarm with history, price-chain explorer for any two dates, money page, track record with live lines apart from older ones, risk screen as pitched on slide 14, US commodity page as background.
3. Scorecard of the live log: how the lines written before the outcome did.
4. Tests, wording scan, look at every page in a browser, independent review, records. Stop at a verified phase. P22 (deck, final report) is the next chat.

What to know:
- Numbers for texts come from `esw.value.report.facts`; never type a figure by hand. Rebuild with `esw value build` (30 seconds).
- Words matter: the alarm's pressure stage and "another gold ETF" were found after the years had been seen (asterisk). Say "less dear", not "cheaper": the ETF price itself fell in only 43% of calls. Holder switch only for those who pay little tax. SILVERAG is not cheaper than SILVERBEES.
- Do not start new trade searches. Failed trades: two lines each in the annex.
- Mirae's funds: GOLDETF, SILVERAG; overseas funds MAFANG, MAHKTECH, MASPTOP50.
- Open: I-018, I-020, I-023. MI-15 (screenshots 28 Jan to 4 Feb 2027) optional; MI-12 (wording and branding) belongs to P21. Mirae cannot be asked for data until after my second presentation.
- The browser plugin is off by default; switch it on for this project only when the dashboard needs a real look.

How to work: plain words, rupee examples, no statistics terms in questions to me; regular commits; at most 4 workers with 2 threads each (16 GB of memory); an independent review before a phase is called verified; all records updated at the end.
```
