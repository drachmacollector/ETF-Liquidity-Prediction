# The daily run of the forward log

The Windows task **ESW forward log** runs `scripts/daily_log.py` on this laptop. It downloads the newest prices, writes the signals of the day into `outputs/forward_log/monitors.csv`, commits that file with its run records (nothing else) and pushes to `origin main`. After that it makes the daily brief, the dashboard tables and the scorecard (20 seconds) and commits the text version of the brief. If that part fails, the log is already saved. A Windows notification says what happened.

| When | Why |
|---|---|
| 23:30, Monday to Friday | About 91% of the Indian gold and silver NAVs are out |
| 07:15, Monday to Saturday | US funds, and Indian NAVs that came later (the last day is checked again before 08:00) |

To check it from the phone, with prompts for Claude Duet and the Android app: [PHONE_CHECK.md](PHONE_CHECK.md). The short status for that is `outputs/forward_log/latest.md`.

A line counts as evidence only if it was written before 08:00 on the next trading day (`backfilled` = False). One of the two runs is enough.

**The laptop must be on or asleep on mains power, with you signed in** (a locked screen is fine). On battery Windows does not wake it. A missed run starts by itself when the laptop is on again; after 08:00 its lines are marked as backfilled.

| To do | How |
|---|---|
| See what happened | `logs/daily_log.txt` |
| Start it now | PowerShell: `Start-ScheduledTask 'ESW forward log'` |
| Pause / continue | `Disable-ScheduledTask 'ESW forward log'` / `Enable-ScheduledTask 'ESW forward log'` |
| Read the brief | `outputs/briefs/`, on the phone `outputs/forward_log/brief.md`; everything else: [RUNBOOK.md](RUNBOOK.md) |
| Remove | `Unregister-ScheduledTask 'ESW forward log'` |
| Create again, or after moving the project folder | `powershell -ExecutionPolicy Bypass -File scripts\install_daily_task.ps1` |

Each run keeps about 50 MB of raw files in `data/raw/live/`, about 2 GB a month.
