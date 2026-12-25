"""Trial of the afternoon signal (P28): asks again for the prices of a past afternoon, with the clock set to 2:32 PM of that day, and
compares the lines with the real log. Works only outside branch main; nothing is committed."""

from __future__ import annotations

import datetime as dt
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

import pandas as pd

from esw.afternoon import live
from esw.config import get_settings

SAME = ["metal", "kind", "fund", "dearer_pct", "other", "less_dear_pct", "price", "price_other", "price_at", "price_source", "mirae_fund", "mirae_dearer_pct", "mirae_price", "funds", "text"]  # fmt: skip

s, day = get_settings(), sys.argv[1]
if subprocess.run(["git", "branch", "--show-current"], cwd=s.root, capture_output=True, text=True).stdout.strip() == "main":  # fmt: skip
    raise SystemExit("not on branch main")
log = live.read_log(s)
real = log[log["date"].eq(day)]
log[~log["date"].eq(day)].to_csv(live.log_file(s), index=False)
t = time.monotonic()
r = live.run(dt.datetime.combine(dt.date.fromisoformat(day), dt.time(14, 32), ZoneInfo("Asia/Kolkata")))
print(f"{time.monotonic() - t:.0f} seconds, {r}")
new = live.read_log(s)
new = new[new["date"].eq(day)]
a, b = (x[SAME].sort_values(["metal", "kind"]).reset_index(drop=True) for x in (real, new))
print(b.T.to_string())
print("same as the real log:", a.equals(b))
if not a.equals(b) and a.shape == b.shape:
    print(a.compare(b).T.to_string())
sys.exit(int(pd.isna(a.equals(b)) or not a.equals(b)))
