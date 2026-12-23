# The afternoon signal: how it runs

Phase P23. Rule: [`config/afternoon_rule.md`](../../config/afternoon_rule.md). *Model estimate for internal research. Not investment advice.*

| What | Where |
|---|---|
| Windows task | "ESW afternoon", Monday to Friday, 2:32 PM; made by `scripts/install_afternoon_task.ps1` |
| Program | `scripts/afternoon_log.py`, then `esw.afternoon.live` |
| The answer of the day | `outputs/forward_log/afternoon.md` (also on the phone through GitHub), and a Windows notification |
| The log | `outputs/forward_log/afternoon.csv`; lines are added, never changed; the first run of a day counts |
| Scorecard | `reports/forward/afternoon_scorecard.md` |
| Protocol | `logs/daily_log.txt`, lines with "Afternoon" |

**What it does.** It reads the 5-minute prices of about 2:15 PM (Yahoo) and compares all gold ETFs, and all silver ETFs, per gram of metal. If one is 1.5% dearer than usual against the others, it names it and a less dear one. If not, it writes "nothing is dear". Mirae's funds always appear. Beside them stand NSE's live fund value and our own estimate of it. The evening log and its three signals are not touched.

**On time** means written before 2:45 PM. A later line stays in the log but does not count. No line at all counts as missed. After 6:00 PM nothing is written any more.

| Message | Meaning | What to do |
|---|---|---|
| "No gold ETF is dear against the others" | The normal case, on most days | Nothing |
| "Not possible: the prices and NAVs of ... are not here" | The evening or morning run did not work | Look at `logs/daily_log.txt`; `python -m esw daily` in the evening |
| "Problem: NSE page" | NSE's page did not answer | Nothing; the signal does not need it |
| "FAILED: no internet connection" | Laptop offline | Nothing; the day counts as missed |

**Switch off:** in PowerShell `Unregister-ScheduledTask 'ESW afternoon'`. The evening task stays.

**Prices** from Yahoo are for research only and up to 15 minutes old.
