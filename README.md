# ETF Arbitrage-Stress Early Warning System

A research prototype for **gold and silver ETFs in India**, with Mirae Asset's GOLDETF and SILVERAG first and US commodity ETFs as background. Every evening it answers:

1. **How dear is each ETF, and how much of that should go** within 1, 3 and 5 trading days?
2. **Is the whole market about to break away?** Market alarm for gold and silver, and a risk screen for each fund.
3. **What did premiums cost buyers, in rupees**, and which fund costs least tonight?
4. **Why did the Indian price move differently from the world?** World price, rupee, import duty, price in India, NAV, ETF premium: the parts add up exactly.
5. **Should a gold fund hold metal or the MCX future?**

Every signal shows its reasons, its record, a past case and its risk. The forecasts are points cards that can be added up by hand. Their rules were frozen before the test years (US from 2020, India from 2024) were opened; the market alarm and "buy another gold ETF" were found later and must prove themselves in the live log. What did not work is told as plainly as what did.

> Model estimate for internal research. Not investment advice.

## Status

Built and checked (P00 to P27, December 2026). At 2:32 PM a Windows task names gold and silver ETFs that are dear while one can still act; every evening another one downloads the day's data, writes the signals into a log before the outcome is known, and makes a one-page brief, a dashboard and a scorecard. What was asked, what came out, every source and every failure: [final report](reports/final/Technical_Report.md), [two-page summary](reports/final/Summary_2page.pdf). Where things stand today: [`records/STATUS.md`](records/STATUS.md).

## Where to start

| You want to… | Read |
|---|---|
| See what Mirae asked for and how each ask is delivered | [`docs/stakeholder/`](docs/stakeholder/) |
| Understand the problem, the evidence and the approach | [`docs/research/ETF_Stress_Research_Document.md`](docs/research/ETF_Stress_Research_Document.md) (v2.0) |
| Know the exact definitions, architecture and conventions | [`docs/technical/00_System_Specification.md`](docs/technical/00_System_Specification.md) (v2.0) |
| Read the brief and use the dashboard | [`docs/operations/USER_GUIDE.md`](docs/operations/USER_GUIDE.md) |
| Run, repair and keep it going | [`docs/operations/RUNBOOK.md`](docs/operations/RUNBOOK.md) |
| Go on with the project later | [`records/PROJECT_STATE.md`](records/PROJECT_STATE.md) |
| See how each phase was planned | [`docs/technical/phases/`](docs/technical/phases/) (P00 → P27) |
| See what has actually been done | [`records/`](records/) |
| Do something only you can do (downloads, reviews, sign-offs) | [`docs/manual/MI-00_Index.md`](docs/manual/MI-00_Index.md) |
| Run a Claude Code session on this repo | [`CLAUDE.md`](CLAUDE.md) |

Full document map: [`docs/00_INDEX.md`](docs/00_INDEX.md). Superseded early drafts are not part of the public project.
