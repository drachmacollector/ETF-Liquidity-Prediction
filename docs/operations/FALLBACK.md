# Going back to the state of 23 December 2026

The state before phase P23 (D-083). Asked for by the user: "in case that goes bad then we can always revert back to here".

| What | Where |
|---|---|
| Code, rules, records, reports | Git tag `fallback-2026-12-23` (also on GitHub) |
| Tables, test years, live days, runs | Folder `D:\Code\Mirae\ESW_fallback_2026-12-23` on the user's laptop, about 1.8 GB, checked file by file (`checksums.txt`) |
| Downloaded raw files | Not copied: `data/raw` is never changed, only added to |

**To look at it without touching anything:** `git worktree add ../ESW_old fallback-2026-12-23`.

**To go back for good** (not between 11:30 PM and 11:45 PM or 7:15 AM and 7:30 AM, when the Windows task runs):

1. Commit what is there, so that nothing is lost.
2. `git revert` the commits of P23 from newest to oldest, or `git restore --source fallback-2026-12-23 -- src app config reference scripts tests`. Records stay: they tell what was tried.
3. Copy the folders `data` and `runs` from the fallback folder over the ones in the project, **except `data/live` and `data/desk`**: these hold the live days since then. Afterwards `python -m esw desk --base` and `python -m esw daily`.

**Rule for P23:** new things are built beside the old ones. The three live signals and their log are not changed.
