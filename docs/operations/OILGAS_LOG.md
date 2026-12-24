# The oil and gas log: how far will USO, BNO and UNG fall behind?

Phase P26, decision D-094. *Model estimate for internal research. Not investment advice.*

**No money, no orders, no buy or sell signal.** Every US trading day one line per fund: how far the ETF is expected to fall behind (or run ahead of) the quoted price of oil or gas in the next 20 trading days. After 20 trading days the true figure is put beside it.

| What | Where |
|---|---|
| Rule | Part B of [`config/oilgas_rule.md`](../../config/oilgas_rule.md), never changed |
| Program | `python -m esw.oilgas.live`, started by `scripts/daily_log.py` after the evening log and the paper log are safe |
| Log | `outputs/forward_log/oilgas.csv`; lines are added, never changed; from the US day of 24 December 2026 on |
| Scorecard | `reports/forward/oilgas_scorecard.md`, single results in `oilgas_results.csv` beside it |
| Protocol | `logs/daily_log.txt`, lines with "Oil and gas log" |

**When.** US prices settle at 2:30 PM in New York, after midnight in India. The 7:15 AM run writes the line of the night before. It counts when it was written before the next US trading day opens (8:00 PM in India, 7:00 PM in summer). If the laptop is off for days, the days between have no line; they are never filled in.

**"Not possible"** means Yahoo had no price of one of the two contracts, or its quoted price is not that of the near contract (happens around the last trading day).

**First results** in the last week of January 2027. Lines of neighbouring days overlap, so 20 lines are about one independent case.

**If it fails**, the evening log is not touched; the message says "the oil and gas log was not written". Run `python -m esw.oilgas.live` by hand.

**Switch off:** remove the call of `oilgas_log()` in `scripts/daily_log.py`.
