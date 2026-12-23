# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**P19 is verified for the US years and India part 1.** India from July 2025 on is closed. Fill in the two choices in the first lines.

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P19 are verified for the US years and India part 1 (January 2024 to June 2025).

My decision on D-065 (two more rules, written down before part 2): <add both / only the calm gold rule / none>.
My decision on India part 2 (July 2025 to November 2026): <I authorise opening India from 1 July 2025 to 16 November 2026 / not yet>.

Read first, in this order: CLAUDE.md (the rule on records is mandatory), records/STATUS.md, records/HANDOFF.md, records/FINDINGS.md (F45 to F54 are new), open items in records/ISSUES.md, records/walkthroughs/P19_walkthrough.md, the last entries of records/PROGRESS_LOG.md, decisions D-061 and D-063 to D-065 in records/DECISIONS.md, config/pre_registration.md (frozen and signed), reports/evaluation/lockbox_report_v2.md. Then tell me in a few plain lines what you understand and how you will start.

Goal of this chat:
1. If I chose more rules (D-065): write them down exactly, with pass marks and a hash, in their own file (the signed pre-registration does not change), code and test them on the years already open, show me in plain words, freeze with my approval. Before part 2 is opened.
2. If I authorised part 2: extend the capped copy to 16 November 2026 (`OPENINGS` and `IN_OPEN_END` in the code), rehearse, have it reviewed, open once. The frozen rules are then judged on all months from January 2024, the added rules on part 2 alone. Add the two Indian incidents and their replays (October 2025, February 2026) as description only.
3. Then P20: trading results and business value, in rupees.

What to know:
- The results are in runs 20261223-084731_lockbox_us and 20261223-085302_lockbox_in_part1. They are not repeated.
- Part 2 is read only through `esw.evaluation.held_out`. The normal store refuses Indian rows after 30 June 2025. `esw monitors` is the only exception.
- Settings for part 2 must judge the frozen rules on all months: test years 2024 to 2026 in one run.
- The gold rule stands or falls with the price of metal (F46): 0.10% is assumed, one dealer asked 0.28%. I may add screenshots from 28 Jan to 4 Feb 2027 (MI-15): data/manual_drop/trading_costs/.
- One event is one event: 12 of 20 gold trades came from the duty cut of July 2024.
- The AI knows public news about part 2 (silver in October 2025, the crash of early 2026). Say so wherever part 2 is reported.
- Mirae cannot be asked for data until after my second presentation.
- Run `esw monitors` at the start and commit outputs/forward_log.

How to work: plain words, rupee examples, no statistics terms in questions to me; regular commits; subagents to save time, at most 4 workers with 2 threads each (two big jobs at once filled the 16 GB of memory); an independent review before anything is opened and before a phase is called verified. Stop at a verified phase with all records updated.
```
