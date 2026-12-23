# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**P20 is in progress. The goal is fixed in `CLAUDE.md` (THE GOAL, G1 to G7, D-070): something genuinely positive and valuable for Mirae, checked and true.**

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P19 are verified, P20 is in progress.

THE GOAL, before anything else: section "THE GOAL" in CLAUDE.md (G1 to G7, D-070). We must end with a genuinely positive, checked result of considerable value for Mirae: what they asked for in the meeting and what I presented to them. Not a list of failed tests. If something does not work, find another way and keep going until G1, G2 and G3 each have a strong result. Every figure must be true: Mirae's quant will check.

Read first, in this order: CLAUDE.md, records/STATUS.md, records/HANDOFF.md, docs/stakeholder/Meeting_2026-12-16_Summary.md (and the transcript in docs/, minutes 23 to 46), docs/stakeholder/Pitch_Deck_Summary.md, records/FINDINGS.md (F55 to F66), decisions D-066 to D-071, open items in records/ISSUES.md, notebooks/p20_exploration/*.py. Then tell me in a few plain lines what you understand and how you will start.

Goal of this chat, in this order:
1. G1, premium call (F63, strongest): on unseen years a gold or silver ETF 1% dearer than usual was cheaper again within 5 days in 95% of 412 fund-days. Count episodes, show it per fund with Mirae's first, by size of the gap, against the simple method; find out why the fall is underestimated (said 1.5 points, was 2.5) and correct it for live use.
2. G2, market alarm (F64): on eleven days before the crash of 30 January 2026, silent in calm years, but only same-day in October 2025. Make it earlier: inputs about London silver, premium in India, volumes, fund-of-funds stops, US silver funds; train on data to September 2025 or earlier, judge on severe events, count every false alarm, compare with a simple alarm. State openly that October 2025 has been seen.
3. G3, rupees (F65): about Rs 3,100 crore overpaid in gold and silver ETFs from 2024 to November 2026, about half on days when it was visible the evening before. Check with the day's average price; per fund and per rupee traded (Mirae's silver fund 0.21%, SILVERBEES 0.27%, TATSILV 0.75%); add what buying another fund saves (F60) and what holders, buyers and the AMC should do. This is the page for senior management.
4. G4, price chain (F66): ready; make it a picture for January to November 2026 (gold -24.0% in the world, -21.4% in India) and for any two dates.
5. An independent review of 1 to 4, then P20 report, one page, numbers first. Then P21: dashboard and daily brief with G1 to G6 and Mirae's own funds on top; P22: deck.
6. Start the live log of the premium call, the alarm and F60 in `esw monitors` as early as possible.

What to know:
- The trading ideas did not pass after costs (F55 to F57, F62). They go into the annex, two lines each. Do not start more trade searches before 1 to 4 are done.
- All years are open now. New models can be trained on everything, but a claim "on years it had never seen" holds only for the frozen forecasts in runs/20261223-092953_lockbox_in_all, or for a model trained strictly on earlier data.
- The breakdown forecasts of the exam leave out days that turned out to be inside a breakdown; `market_alarm.py` computes all days as they would run live. Use that for G2.
- Mirae's funds: GOLDETF (gold), SILVERAG (silver); overseas funds MAFANG, MAHKTECH, MASPTOP50.
- Open: I-018, I-020. MI-15 (screenshots 28 Jan to 4 Feb 2027) optional. Mirae cannot be asked for data until after my second presentation.
- Run `esw monitors` at the start and commit outputs/forward_log.

How to work: plain words, rupee examples, no statistics terms in questions to me; regular commits; at most 4 workers with 2 threads each (16 GB of memory); an independent review before a phase is called verified. Stop at a verified phase with all records updated.
```
