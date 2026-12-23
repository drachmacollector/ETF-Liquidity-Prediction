# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**P17 is verified.** Part B is frozen (D-P17-PREREG-B). Next phase: P18.

```
Continue the ETF Arbitrage-Stress project in this repository at phase P18. P00 to P17 are verified.

Read first, in this order: CLAUDE.md, records/STATUS.md, records/HANDOFF.md, records/FINDINGS.md, records/walkthroughs/P17_walkthrough.md, the last entries of records/PROGRESS_LOG.md, decisions D-052 to D-P17-PREREG-B in records/DECISIONS.md, config/pre_registration.md (frozen), reports/trading/gold_switch_dev.md, reports/trading/money_rules_dev.md, reports/models/model_dev_report_v2.md, then docs/technical/phases/P18_*.md. Then tell me in a few plain lines what you understand and how you will start.

Goal of this chat: complete P18, so that every signal explains itself.
1. For each of the three outputs (metal or futures, dear ETF, will the gap close / is a breakdown coming): the signal, the reasons in plain words, what it earned or how often it was right before, and the main risk.
2. The closest past case for each signal.
3. Root-cause tags checked against the incident list, as Part A says (H-EXPL).
4. Settle OQ-40 (which costs H-SIMPLE uses) with me before the P18 freeze.
5. Prepare MI-11, my sign-off for opening the held-out years. Offer me to open them in two parts (D-054) and explain in plain words what I would gain and lose.

What to know:
- Results to plan with (F29 to F38): gold rule about 1.8% a year from 2015 and 1.0% from 2021; dear-ETF trade +76 bps at Rs 10 lakh on 21 trades, not proven; the forecasts beat simple methods clearly up to 2020 and a little from 2021.
- First real quotes are in (F39): MCX futures cost less than assumed, metal from a dealer's price list more. The biggest open question is what a large buyer pays for metal. I may add more screenshots from 28 Jan to 4 Feb 2027 (MI-15): look in data/manual_drop/trading_costs/.
- Development data only: US to 2019, India to 2023, until I sign MI-11. Part B is frozen: rules, models, alert levels and the code listed in its section B6 do not change without a logged reason, a new hash and my approval.
- Explain everything in plain words with rupee examples; no statistics terms in questions to me.
- Run `esw monitors` at the start and commit outputs/forward_log. It now also logs the metal-or-future signal.
- Mirae cannot be asked for data until after my second presentation. I can download files by hand if a site blocks you.

How to work: small clear updates, regular commits, keep records/FINDINGS.md current, use subagents to save time, at most 6 workers with 2 threads each (16 GB of memory). Stop at a verified phase and update records/HANDOFF.md.
```
