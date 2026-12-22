# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

```
Continue the ETF Arbitrage-Stress project in this repository at phase P13. P00 to P12 are done and verified.

Read first, in this order: CLAUDE.md, records/STATUS.md, records/FINDINGS.md (the story so far: results, data, lessons), records/walkthroughs/P12_walkthrough.md, the last entries of records/PROGRESS_LOG.md, decisions D-034 to D-046 in records/DECISIONS.md, records/ISSUES.md, docs/stakeholder/, then docs/technical/phases/P13_*.md (and P14, P15) and the System Specification sections they name. Then tell me in a few lines what you understand and how you will start.

Goal of this chat: complete P13 properly (gap waterfall, spot-futures basis, fair NAV, monitors, plain-language "why did India move differently" report), then P14 and P15 if they fit. Stop at a verified phase and update records/HANDOFF.md with the next prompt.

What to know:
- The goal is something that can make money and that Mirae would use. Simple "trade every big gap" rules do not clearly beat real costs. Choosing trades by expected gain minus known cost is the open question. Leads: the buyer's "cheapest fund today" view, rich silver ETFs against futures, and the high yield in silver futures.
- Part of the P13, P14 and P16 code already exists and is tested (src/esw/basis, waterfall, trading, labels/reversion.py). Review it and build on it; those phases still need their own tasks, reports and acceptance.
- Always show results after costs, using esw.trading.spread (NSE's measured costs). Count one trade at a time, enter a day later, and measure profit in traded prices.
- Development data only: US to 2019, India to 2023. Never look at later results.
- D-039 and D-040 need my approval before the P16 freeze; explain them simply when you get there.
- I can download files by hand if a site blocks you. Mirae cannot be asked for data until after my second presentation.

How to work: small clear updates in simple language, regular commits, keep records/FINDINGS.md current, use subagents to save time, and ask me only when a decision really needs me. If you see a better method, explain why and ask before switching. There is no time limit; quality matters most.
```
