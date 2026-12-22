# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P15 are verified; P16 is built and tested and waits for my confirmation of D-052 and D-053 (see records/STATUS.md).

Read first, in this order: CLAUDE.md, records/STATUS.md, records/FINDINGS.md, records/walkthroughs/P16_walkthrough.md, the last entries of records/PROGRESS_LOG.md, decisions D-039, D-040, D-052, D-053 and D-P16-PREREG-A, docs/stakeholder/, config/pre_registration.md, then docs/technical/phases/P17_*.md.

Goal of this chat: if I have confirmed, mark P16 verified and do P17, money first:
1. Gold: metal or futures? Test the switch between metal (or ETF) and MCX futures in real prices at every contract change, and turn it into one clear signal per contract (F28, D-053).
2. Trades: a model that predicts the gain before trading costs, subtracts the cost known that day and trades only when enough is left. It must beat "gaps of 2% or more" and "expected gain above known cost" (F22).
3. The forecasts I promised the panel: will the gap close in 1, 3 or 5 days, and is a lasting breakdown coming? Marks to beat are in Part A section A5.

What to know:
- The goal is a way to make or save money, as close as possible to what I presented and what the panel asked. I need results I can show; report weak ones honestly, but look for the version that works.
- Explain everything in plain words with rupee examples. No statistics terms in questions to me.
- Development data only: US to 2019, India to 2023. Held-out years open once, after MI-11.
- Do not spend effort on: US premium trades, pairs of ETFs, one-day futures mispricing, oil and gas forecasts.
- Run `esw monitors` at the start and commit outputs/forward_log.
- Mirae cannot be asked for data until after my second presentation. I can download files by hand.

How to work: small clear updates, regular commits, keep records/FINDINGS.md current, use subagents to save time, split slow jobs into parallel parts. This laptop has 16 GB of memory: at most 6 workers, 2 threads each.
```
