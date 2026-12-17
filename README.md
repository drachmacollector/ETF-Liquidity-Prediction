# ETF Arbitrage-Stress Early Warning System

A research prototype for **commodity ETFs**: US gold, silver, oil, gas and broad-commodity ETFs, and every Indian gold and silver ETF, with Mirae Asset's products highlighted. Every trading day it answers five questions:

1. **Where is the gap?** A *gap waterfall* breaks the ETF's price into the links of its price chain: the London/New York price, the rupee, import duty, the domestic premium, futures vs spot, NAV, and the ETF's own premium. It also explains why Indian prices moved differently from global ones.
2. **Is today's premium or discount sustainable?** The probability that an elevated gap closes within 1, 3 or 5 trading days, and by how much.
3. **Is the spot–futures basis out of line?** Fair value from cost of carry, mispricing, implied financing rate vs T-bill/MIBOR.
4. **Is the arbitrage mechanism about to break?** The probability that a large, persistent price–NAV dislocation starts within 1, 3 or 5 days, with the strained mechanism and the closest past incident.
5. **What can be done, and what is it worth?** Explicit internal signals (e.g. "Premium rich: sell/hedge candidate", "Switch to a cheaper same-metal ETF") with their out-of-sample, cost-adjusted track record.

Models are interpretable first (points-based scorecards with reasons). Stronger models are used only where they clearly win. Everything is validated once on held-out data: US from 2020, India from 2024.

> Model estimate for internal research. Not investment advice.

## Status

The foundations (P00–P11) are built and verified: data for 38 US and 68 Indian ETFs, a point-in-time store, the pricing layer, labels, 93 features, and an evaluation harness with baselines. On 17 Dec 2026 the plan was revised after a review with Mirae Asset ([summary](docs/stakeholder/Meeting_2026-12-16_Summary.md)). Next is P12 (new futures, spot, rates and cost data). See [`records/STATUS.md`](records/STATUS.md).

## Where to start

| You want to… | Read |
|---|---|
| See what Mirae asked for and how each ask is delivered | [`docs/stakeholder/`](docs/stakeholder/) |
| Understand the problem, the evidence and the approach | [`docs/research/ETF_Stress_Research_Document.md`](docs/research/ETF_Stress_Research_Document.md) (v2.0) |
| Know the exact definitions, architecture and conventions | [`docs/technical/00_System_Specification.md`](docs/technical/00_System_Specification.md) (v2.0) |
| Build the next phase | [`docs/technical/phases/`](docs/technical/phases/) (P12 → P22) |
| See what has actually been done | [`records/`](records/) |
| Do something only you can do (downloads, reviews, sign-offs) | [`docs/manual/MI-00_Index.md`](docs/manual/MI-00_Index.md) |
| Run a Claude Code session on this repo | [`CLAUDE.md`](CLAUDE.md) |

Full document map: [`docs/00_INDEX.md`](docs/00_INDEX.md). Superseded material: [`archive/`](archive/README.md).
