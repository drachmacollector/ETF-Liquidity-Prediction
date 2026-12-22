# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

```
Continue the ETF Arbitrage-Stress project in this repository at phase P17. P00 to P16 are verified.

Read first, in this order: CLAUDE.md, records/STATUS.md, records/FINDINGS.md, records/walkthroughs/P16_walkthrough.md, the last entries of records/PROGRESS_LOG.md, decisions D-034, D-039, D-040 and D-052 to D-054 in records/DECISIONS.md, docs/stakeholder/, config/pre_registration.md, reports/trading/carry_dev.md, then docs/technical/phases/P17_*.md. Then tell me in a few plain lines what you understand and how you will start.

Goal of this chat: complete P17, money first.
1. Gold, metal or futures (F28, H-FUND)? It earned 1.75% a year from 2015 but only 0.2% from 2021. Find out why recent years are weak and whether a better rule fixes it (when to enter and leave, how much to switch, futures price against metal at the switch, cheaper roll days, real trading cost of the roll). End with one clear signal per contract: hold metal or futures, and the expected saving in rupees.
2. Trades (F22): a model that predicts the gain before trading costs, subtracts the cost known that day and trades only when enough is left. It must beat "gaps of 2% or more" (+43 bps) and "expected gain above known cost" (+19 bps). Look hard for a version that also works at Rs 10 lakh, for example only the cheapest funds.
3. The forecasts I promised the panel: will the gap close in 1, 3 or 5 days, and is a lasting breakdown coming? Marks to beat: Part A, section A5.
4. Savings for buyers: cheapest fund today (F6) and wait when it is dear (F24).

What to know:
- The goal is a way to make or save money, as close as possible to what I presented and what the panel asked. On development years you may change rules, periods, models and design freely and test again, as often as needed (D-054). Log every trial, because the best of many trials looks better than it is.
- Development data only: US to 2019, India to 2023. The later years are opened once, after my sign-off (MI-11). Before that, offer me to open them in two parts (D-054).
- Test every money idea in real traded prices before telling me a figure. First looks have been too rosy twice.
- Explain everything in plain words with rupee examples; no statistics terms in questions to me.
- Do not spend effort on: US premium trades, pairs of ETFs, one-day futures mispricing, oil and gas forecasts.
- Run `esw monitors` at the start and commit outputs/forward_log.
- Mirae cannot be asked for data until after my second presentation. I can download files by hand if a site blocks you.

How to work: small clear updates, regular commits, keep records/FINDINGS.md current, use subagents to save time, split slow jobs into parallel parts (16 GB of memory: at most 6 workers with 2 threads each). Ask before freezing Part B. Stop at a verified phase and update records/HANDOFF.md.
```
