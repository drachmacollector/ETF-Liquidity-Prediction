"""Laptop against cloud, day by day (P28, step 6): the live logs of branch main and of branch cloud-test, from GitHub.

python scripts/cloud_compare.py 2026-12-28      first day to compare"""

from __future__ import annotations

import csv
import io
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOGS = {  # file, column with the day, column with the time of writing, columns that name a line
    "monitors": ("asof_date", "logged_at_utc", ("market", "monitor", "id")),
    "afternoon": ("date", "written_at", ("metal", "kind", "fund")),
    "contra_paper": ("date", "written_at", ("metal",)),
    "oilgas": ("date", "written_at", ("fund",)),
    "screen": ("date", "written_at", ("fund",)),
}
OTHER = {"logged_at_utc", "written_at", "code", "git_commit", "revision", "running", "in_time", "backfilled", "data_through", "decision_time_utc"}  # fmt: skip


def git(*a: str) -> str:
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit(r.stderr)
    return r.stdout


def lines(branch: str, name: str, since: str) -> dict:
    """First line of every name: the first one counts, later ones are corrections."""
    day, _, key = LOGS[name]
    out: dict = {}
    for r in csv.DictReader(io.StringIO(git("show", f"origin/{branch}:outputs/forward_log/{name}.csv"))):
        if r[day] >= since:
            out.setdefault((r[day], *(r[k] for k in key)), r)
    return out


def main(since: str) -> int:
    git("fetch", "-q", "origin", "main", "cloud-test")
    bad = 0
    for name, (_, when, _) in LOGS.items():
        a, b = lines("main", name, since), lines("cloud-test", name, since)
        print(f"\n{name}: laptop {len(a)}, cloud {len(b)}")
        for k in sorted(a.keys() | b.keys()):
            x, y = a.get(k), b.get(k)
            if x is None or y is None:
                bad += 1
                print("  ONLY", "cloud " if x is None else "laptop", " ".join(k))
                continue
            d = {c: (x[c], y[c]) for c in x if x[c] != y[c] and c not in OTHER}
            bad += bool(d)
            print(
                "  same     " if not d else "  DIFFERENT",
                " ".join(k),
                "| written",
                x[when],
                "/",
                y[when],
                d or "",
            )
    print(f"\n{bad} lines differ or are missing on one side")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
