"""Unattended run of the afternoon signal, started by the Windows task "ESW afternoon" at 2:32 PM (docs/operations/AFTERNOON.md).

1. `esw.afternoon.live`: prices of about 2:15 PM, the rule, new lines in `outputs/forward_log/afternoon.csv`.
2. Commit these files only, push, notify. All of it should be done by 2:40 PM.
3. Then, without hurry: hourly prices saved, the scorecard and the one over all five logs written.
The evening log (`scripts/daily_log.py`) is not touched. Protocol: `logs/daily_log.txt`, lines that begin with "Afternoon"."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import daily_log as dl  # noqa: E402

FILES = ("outputs/forward_log/afternoon.csv", "outputs/forward_log/afternoon.md", "reports/forward/afternoon_scorecard.md", "reports/forward/afternoon_results.csv", "reports/forward/all_logs.md", "data/manifests/ingest_log.jsonl", "runs/registry.csv")  # fmt: skip
LATEST = dt.time(18, 0)  # a run made up for later in the evening would only write a late line


def main() -> int:
    dl.note("Afternoon start")
    failed = 0
    if dt.datetime.now().time() > LATEST:
        dl.note("Afternoon: too late today, counted as missed")
        return 0
    dl.keep_awake()
    try:
        if not dl.wait_for_network(3):
            raise RuntimeError("no internet connection")
        from esw.afternoon import live

        r = live.run()
        if not r["lines"]:
            dl.note(f"Afternoon {r['day']}: {r['say']}")
            return 0
        problems = r["problems"] + ([p] if (p := dl.save(r["day"], dl.ROOT, "Afternoon signal", FILES, "afternoon_live")) else [])  # fmt: skip
        dl.tell(
            "Afternoon signal" if not problems and r["in_time"] else "Afternoon signal: please check",
            r["say"][:350] + (" Problem: " + "; ".join(problems) + "." if problems else ""),
        )
        failed = dl.CHECK if dl.CLOUD and (problems or not r["in_time"]) else 0
    except Exception as e:  # noqa: BLE001 - nobody watches this run: every failure must reach the notification
        dl.tell("Afternoon signal FAILED", f"{type(e).__name__}: {e}")
        return 1
    try:
        from esw.afternoon import score
        from esw.config import get_settings
        from esw.ingest import yf_hours
        from esw.monitors.live import live_settings

        s = get_settings()
        yf_hours.download(s, live_settings(s), "", ("1h",), start=str(dt.date.today() - dt.timedelta(days=9)))
        score.write(s)
        dl.call([sys.executable.replace("pythonw", "python"), "-W", "ignore", "-m", "esw.brief.together"], dl.ROOT, 300)  # fmt: skip
        if p := dl.save(r["day"], dl.ROOT, "Afternoon scorecard", FILES, "afternoon_live"):
            dl.note(f"Afternoon scorecard: {p}")
    except Exception as e:  # noqa: BLE001 - the signal is written and saved
        dl.note(f"Afternoon scorecard failed: {type(e).__name__}: {e}")
    return failed


if __name__ == "__main__":
    sys.exit(main())
