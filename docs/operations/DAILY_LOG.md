# The daily run of the forward log

The Windows task **ESW forward log** runs `scripts/daily_log.py` on this laptop. It downloads the newest prices, writes the signals of the day into `outputs/forward_log/monitors.csv`, commits that file with its run records (nothing else) and pushes to `origin main`. After that it makes the daily brief, the dashboard tables and the scorecard (20 seconds) and commits the text version of the brief. If that part fails, the log is already saved. Then come the paper log, the oil and gas log, the corrected chances and, last, one scorecard over all five logs (`reports/forward/all_logs.md`); each can fail without harm to the others. A Windows notification says what happened.

| When | Why |
|---|---|
| 11:30 PM, Monday to Friday | About 91% of the Indian gold and silver NAVs are out |
| 7:15 AM, Monday to Saturday | US funds, and Indian NAVs that came later (the last day is checked again before 8:00 AM) |

A third run at 2:32 PM, Monday to Friday, is a task of its own: "ESW afternoon", [AFTERNOON.md](AFTERNOON.md). The 7:15 AM run also writes the line on metal or future, which waits for MCX's file: if the laptop sleeps at 7:15 AM, that line is late (as on 24 December 2026).

To check it from the phone, with prompts for Claude Duet and the Android app: [PHONE_CHECK.md](PHONE_CHECK.md). The short status for that is `outputs/forward_log/latest.md`.

A line counts as evidence only if it was written before 8:00 AM on the next trading day (`backfilled` = False). One of the two runs is enough.

**What the laptop needs at 11:30 PM or 7:15 AM** (one of the two is enough):

| State of the laptop | Does the run happen? |
|---|---|
| On, signed in, internet; screen off or locked | Yes. No program has to be open, neither this project nor Claude Code |
| On battery | Yes while it is awake; after 10 minutes without use it goes to sleep |
| Asleep, also by closing the lid | **Do not count on it.** On mains power Windows is asked to wake it, on battery it never does. This laptop has only the newer kind of sleep ("S0"), for which many users report that timers do not wake it. Not tested here yet |
| Shut down or signed out | No |
| No internet | It waits 5 minutes, then reports a failure; the next run tries again |

Safest: mains power, lid open, screen locked (Windows key + L). On mains power this laptop does not fall asleep by itself. During a run the script keeps it awake.

A run without the laptop is planned for the time after P22: [CLOUD_MOVE.md](CLOUD_MOVE.md).

**A missed run of the evening log is not lost:** it starts by itself when the laptop is on again, and missing days are filled in. (The afternoon log, the oil and gas log and the corrected chances are never filled in later.) But lines written after 8:00 AM of the next trading day are marked as late and are no evidence.

| To do | How |
|---|---|
| See what happened | `logs/daily_log.txt` |
| Start it now | PowerShell: `Start-ScheduledTask 'ESW forward log'` |
| Pause / continue | `Disable-ScheduledTask 'ESW forward log'` / `Enable-ScheduledTask 'ESW forward log'` |
| Read the brief | `outputs/briefs/`, on the phone `outputs/forward_log/brief.md`; everything else: [RUNBOOK.md](RUNBOOK.md) |
| Remove | `Unregister-ScheduledTask 'ESW forward log'` |
| Create again, or after moving the project folder | `powershell -ExecutionPolicy Bypass -File scripts\install_daily_task.ps1` |

Each run keeps about 50 MB of raw files in `data/raw/live/`, about 2 GB a month.
