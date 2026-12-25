"""Trial of the daily run with only the packed files (P28): take the lines of one evening out of the logs, run
`scripts/daily_log.py`, compare the new lines with the real ones. Works only outside branch main, so nothing is committed or pushed."""

from __future__ import annotations

import csv
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOGS = {  # file, column with the day, columns that name a line, columns that differ from run to run
    "monitors": ("asof_date", ("market", "monitor", "id")),
    "contra_paper": ("date", ("metal",)),
    "oilgas": ("date", ("fund",)),
    "screen": ("date", ("fund",)),
}
CHANGES = {"logged_at_utc", "written_at", "code", "run_id", "code_version", "git_commit", "data_stamp"}


def read(name: str) -> tuple[list[str], list[dict]]:
    with open(ROOT / "outputs/forward_log" / f"{name}.csv", encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames), list(r)


def main(day: str) -> int:
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True).stdout.strip()  # fmt: skip
    if branch == "main":
        raise SystemExit("not on branch main")
    real = {}
    for n, (col, _) in LOGS.items():
        head, rows = read(n)
        real[n] = [r for r in rows if r[col] == day]
        with open(ROOT / "outputs/forward_log" / f"{n}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, head, lineterminator="\n")
            w.writeheader()
            w.writerows(r for r in rows if r[col] != day)
    brief = ROOT / "outputs/forward_log/brief.md"
    old_brief = brief.read_text(encoding="utf-8")
    t = time.monotonic()
    sys.path.insert(0, str(ROOT / "scripts"))
    import daily_log

    code = daily_log.main()
    print(f"daily_log.main() = {code}, {time.monotonic() - t:.0f} seconds")
    print((ROOT / "logs/daily_log.txt").read_text(encoding="utf-8")[-3500:])
    bad = 0
    for n, (col, key) in LOGS.items():
        new = {tuple(r[k] for k in key): r for r in read(n)[1] if r[col] == day}
        old = {tuple(r[k] for k in key): r for r in real[n]}
        print(f"\n{n} {day}: {len(old)} real, {len(new)} in the trial")
        for k in sorted(old.keys() | new.keys()):
            a, b = old.get(k), new.get(k)
            if a is None or b is None:
                print("  only in", "the trial" if a is None else "the real log", k)
                bad += 1
                continue
            d = {c: (a[c], b[c]) for c in a if a[c] != b[c] and c not in CHANGES}
            print("  same" if not d else f"  DIFFERENT {d}", k)
            bad += bool(d)
    same = brief.read_text(encoding="utf-8") == old_brief
    print("\nbrief the same:", same)
    return int(bad > 0 or not same)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
