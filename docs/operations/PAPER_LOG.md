# The paper log: dear ETF against future

Phase P24, decision D-092. *Model estimate for internal research. Not investment advice.*

**No money and no orders.** The trade "sell the dear gold or silver ETF, buy the MCX future on the same day" met its written mark on old years but was not firm (`reports/contra/contra_tests.md`). This log shows, on days nobody has seen, whether there is something in it.

| What | Where |
|---|---|
| Rule | Rule B of [`config/contra_rule.md`](../../config/contra_rule.md), never changed |
| Program | `python -m esw.contra.paper`, started by `scripts/daily_log.py` after the evening log is saved |
| Log | `outputs/forward_log/contra_paper.csv`; lines are added, never changed; from 24 December 2026 |
| Scorecard | `reports/forward/contra_paper_scorecard.md` |
| Protocol | `logs/daily_log.txt`, lines with "Paper log" |

**When.** MCX's file of a day comes the next morning, so the lines are normally written by the 7:15 AM run of the next day. That is after the trade would have been opened and 20 trading days before its result. The rule leaves nothing to choose. A line counts when it was written before the close of the next trading day; later ones stay in the log and are not counted.

**Every day has a line** for gold and for silver: "paper trade", "nothing dear" or "not possible" (no world price at MCX's opening, or no NAV of the day before; happens after holidays).

**If it fails**, the evening log is not touched; the message says "the paper log was not written". Run `python -m esw.contra.paper` by hand, before 3:30 PM if the line is to count.

**First judgement** after 10 episodes. That can take a year or more. Until then these are counts, not results, and nobody quotes them.

**Switch off:** remove the call of `paper_log()` in `scripts/daily_log.py`.
