# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

```
Continue the ETF Arbitrage-Stress project in this repository at phase P16. P00 to P13 and P15 are verified. P14 is built and tested; it closes with my decision on D-050 (check records/DECISIONS.md whether I have answered).

Read first, in this order: CLAUDE.md, records/STATUS.md, records/FINDINGS.md, the walkthroughs P13, P14 and P15 in records/walkthroughs/, the last entries of records/PROGRESS_LOG.md, decisions D-034 to D-050 in records/DECISIONS.md, records/ISSUES.md, docs/stakeholder/, then docs/technical/phases/P16_*.md (and P17) and the System Specification sections they name. Then tell me in a few lines what you understand and how you will start.

Goal of this chat: complete P16 (evaluation and trading harness, baselines, pre-registration Part A v2), then P17 if it fits. Stop at a verified phase and update records/HANDOFF.md with the next prompt.

What to know:
- The goal is something that can make money and that Mirae would use.
- Strongest lead: owning gold through the MCX future with the cash in T-bills beat the gold ETFs by about 2% a year after costs, 2015 to 2023 (esw.trading.carry, D-048). Give it a proper pre-registered test. Tax, margin and fund rules are open.
- Second lead: Indian gold gaps of 2% or more against the future, small orders. A gap closing and a trade earning are different things: predict the gain before costs, subtract the known cost, trade only if enough is left. Signals that held up: size of the premium, ETF's distance from Indian gold (reports/features/feature_evidence.md).
- Do not spend effort on: US premium trades, pairs of ETFs, one-day futures mispricing. They lose after costs.
- Before the freeze I must approve D-039 (rule-based score) and D-040 (trade-definition fixes). Explain both simply and ask.
- Always show results after costs with esw.trading.spread. One trade at a time, enter a day later, profit in traded prices.
- Development data only: US to 2019, India to 2023. Never look at later results.
- Run `esw monitors` at the start of the chat and commit outputs/forward_log, so that the live record grows.
- I can download files by hand if a site blocks you (a fresh MCX spot export would help the live log). Mirae cannot be asked for data until after my second presentation.

How to work: small clear updates in simple language, regular commits, keep records/FINDINGS.md current, use subagents to save time, split slow jobs into parallel parts, and ask me only when a decision really needs me. If you see a better method, explain why and ask before switching. There is no time limit; quality matters most.
```
