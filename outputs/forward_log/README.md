# Forward log

This page describes `monitors.csv`, the evening log. The other live logs in this folder have their own pages: `afternoon.csv` ([AFTERNOON.md](../../docs/operations/AFTERNOON.md)), `contra_paper.csv` ([PAPER_LOG.md](../../docs/operations/PAPER_LOG.md)), `oilgas.csv` ([OILGAS_LOG.md](../../docs/operations/OILGAS_LOG.md)), `screen.csv` ([SCREEN_LOG.md](../../docs/operations/SCREEN_LOG.md)). All together: `reports/forward/all_logs.md`.

`monitors.csv` records, day by day, what the rule-based monitors said **before** the outcome was known. It starts on 17 November 2026, the first trading day after the research data end. No machine learning is involved. Model estimate for internal research. Not investment advice.

**Read the `backfilled` column first.** `False` means the line was written before 8:00 AM (local time of the market) on the next trading day, so it is real forward evidence. `True` means it was written later, from data of that day. The days from 17 November to 21 December 2026 were filled in on 22 December 2026: they show what the monitors would have said, not what they did say.

## Monitors

| Monitor | Fires when |
|---|---|
| `basis_mispricing` | A future is more than 3 scale units away from its fair value, on the same side, for 2 or more days |
| `backwardation` | The later MCX gold or silver contract is cheaper than the near one for 3 or more days, although the curve normally slopes up |
| `layer1_extreme` | The Indian premium of gold or silver over import cost is more than 3 scale units from normal |
| `etf_elevated` | An ETF's premium or discount is unusually far from its own normal (System Specification §4.17.1) |
| `peer_gap` | An Indian fund costs at least 50 bps more, against its NAV, than the cheapest liquid fund of the same metal |
| `cheapest_fund` | Logged every day: the cheapest liquid gold and silver ETF to buy |
| `metal_or_future` | Logged every day from the run of 23 December 2026 on, once the futures file of the day is out: should a gold fund hold metal or the MCX future? (`src/esw/trading/gold_switch.py`) |
| `market_alarm` | Logged every day for gold and silver from the run of 23 December 2026 on: calm, PRESSURE (heavy ETF trading and metal dear in India) or ALARM (half of the funds at HIGH) (`src/esw/value/market_alarm.py`) |
| `premium_call` | A gold or silver ETF is unusually dear, 1% or more: how much of it should be gone in 1, 3 and 5 trading days (`src/esw/value/premium_call.py`) |
| `buy_other_fund` | A gold or silver ETF is 2% dearer than usual and another one at least 0.5% cheaper after costs: which one to take instead (`src/esw/value/overpaid.py`, D-068) |
| `run_summary` | Logged every day: how many monitors fired. 0 means a quiet day, not a missing one |

Funds covered: US commodity ETFs, Indian gold, silver and international ETFs. "Liquid" means at least Rs 10 lakh traded a day (20-day median). One bp is 0.01%. A scale unit is the robust day-to-day spread of the past year. Thresholds are in `MonitorParams` (`src/esw/monitors/rules.py`).

## Columns

| Column | Meaning |
|---|---|
| `asof_date`, `market`, `monitor`, `id`, `name` | The trading day and what the line is about |
| `direction`, `value`, `unit`, `threshold`, `text` | The reading, the limit it is compared with, and a plain sentence |
| `data_through` | Last date of each input used. An older date than `asof_date` means that input was missing |
| `decision_time_utc`, `logged_at_utc`, `backfilled` | When a decision would be taken, when the line was written, and whether it was written too late to count |
| `revision` | 0 for the first line. If data of a past day change, a new line with a higher number is added; old lines are never edited |
| `git_commit` | Code version (`+dirty`: with uncommitted changes) |

## How to run

`update_live()` in `src/esw/monitors/live.py` downloads the new days into `data/live/`; `run_all()` in `src/esw/monitors/log.py` adds every complete day not yet logged. The frozen research store is not touched. **It runs by itself at 11:30 PM and 7:15 AM (Windows task, `docs/operations/DAILY_LOG.md`). By hand: `esw monitors --refresh` before 8:00 AM India time, then commit the file**: Indian NAVs are published late in the evening and US NAVs overnight. A day is skipped until at least half of the funds have both price and NAV.

## Limits

- MCX does not let scripts download its spot price. After the last MCX export in `data/manual_drop/in_spot/`, the price comes from the IBJA midday and afternoon rates, blended to 3:15 PM and moved to MCX's level; on days without them, from the NAVs of Indian gold and silver ETFs (D-051). No manual step is needed.
- COMEX backwardation is not covered: only one COMEX contract is free, and comparing it with the London price, set hours earlier, gave false alarms on a third of the days up to 2019.
- On the day a US fund pays a distribution its published NAV may still include it. Such a day looks like a discount of a few percent; the fund is left out and named in `run_summary`.
- Oil and gas basis is not covered: the free futures curve ended in April 2024.
- `peer_gap` compares premiums to NAV and leaves out trading costs. A firing is not a profitable trade by itself.
