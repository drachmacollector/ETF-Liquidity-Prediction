# Moving the daily run from the laptop to GitHub

**Status: planned, not done.** The user decided on 23 December 2026 (D-077): first finish the project (P22), then move. Until then the Windows task on the laptop does the run ([DAILY_LOG.md](DAILY_LOG.md)). Nothing in this guide is switched on, and no data have been uploaded.

**Why move:** the laptop must be awake at 11:30 PM or 7:15 AM. A sleeping one may miss the run (I-030), and an evening written after 8:00 AM of the next trading day is no evidence any more. GitHub can run the same script on its own computers, with the laptop off.

## 1. What is already known

| Point | State |
|---|---|
| GitHub project private | **Done** by the user on 23 December 2026. Checked: private, no copies (forks) by others, the public link answers "not found", upload from the laptop still works |
| Which files the run needs | **Measured** on 23 December 2026 in a separate copy on the laptop: about 0.46 GB of the 4 GB. A run with only these files gave the same brief, signal sheet, signal table, scorecard and log, byte for byte |
| Does the code run on Linux? | Unit tests passed on Linux on 18 December 2026 (`reports/review/2026-12-18_repo_review.md`). The daily run itself: **not tested** |
| Do NSE, AMFI, IBJA, RBI, Tiingo, Yahoo and the US issuers answer a computer of GitHub? | **Not tested. This decides whether the move works at all**, so it comes first |
| Cost | Expected to be free, see section 5 |

## 2. What the user does

1. Say "start the cloud move" in a chat, once P22 is done. This is also the yes to uploading the data of section 3 to the private project.
2. Add one key. On GitHub: project page, **Settings**, **Secrets and variables**, **Actions**, tab **Secrets**, **New repository secret**. Name `TIINGO_API_KEY`, value: the key from the file `.env` on the laptop. **Add secret**. Never paste the key into a chat.
3. After the week of comparison (step 5 below) say yes to switching off the laptop's task.

**Keep the project private.** Some prices in the data are free for research only (IBJA, republished MCX files). Whoever is added under **Collaborators** can download them too, so do not add anyone from Mirae without thinking of that; send files instead.

## 3. The files

| Part | Folders | Size | Changes? |
|---|---|---|---|
| Fixed store | `data/staged`, `data/held_out/in_all`, `data/derived/explain`, `data/derived/value`, `data/manual_drop/{in_spot,us_iss_globalx,us_iss_uscf}`, `data/raw/_probes/us_iss_ishares/product_screener.json`, `runs/20261223-092953_lockbox_in_all/explain`, `data/desk/base*` | about 362 MB | Only after `esw value build`, `esw desk --base` or a new MCX export |
| Daily files | `data/raw/live/{in_bhav,in_amfi_report,in_tbill_rbi}` | 28 MB | Grows every day. Missing files are downloaded again |
| Made new by every run | `data/live`, `data/desk` | 57 MB | Yes |

Not needed: the rest of `data/raw` (2.3 GB), `data/held_out/us` and the rehearsal copies, `data/curated`, the other runs, `.env`.

GitHub does not take such files in the project itself (they are in `.gitignore`, and that stays). They go into a **release** of the private project: one packed file, less than 2 GB allowed per file.

## 4. Steps for the chat that does it

1. **Test the sources first.** A workflow that is started by hand only, with a read-only token: check out the project, install, fetch the store, run `python -m esw monitors --refresh`, print the result line. It must say `'failed': {}`. Nothing is committed. If a source refuses, stop and decide: another way to that source, or a small rented server in India, or stay with the laptop.
2. Upload the fixed store: pack the folders of section 3, `gh release create store store.tar.gz --notes "..."`. Check the packed file for `.env` and for raw stakeholder material before the upload.
3. Changes in `scripts/daily_log.py`:
   - It decides by the clock of the computer whether it is morning (5:00 to 8:00 AM). GitHub's clock shows UTC, so the workflow must set `TZ: Asia/Kolkata`.
   - Windows notifications do not exist there (the script survives that, it only notes it). Write the message into the job summary instead, and let the job **fail** also on "please check", so that GitHub sends its mail.
   - The commit needs a name and a mail address (`git config`), and the job `permissions: contents: write`.
4. Add the workflow (draft below) with the schedule, but let it write to a branch `cloud-test`, not to `main`.
5. **Compare for five trading days:** laptop and cloud both run. Same lines in the log, same brief, in time? Only one of them may write to `main`.
6. Switch: the cloud writes to `main`; on the laptop `Disable-ScheduledTask 'ESW forward log'`. Never let both write to `main`: the log only grows, and two writers collide.
7. **Dashboard on the laptop.** It reads `data/desk`, which would then be made in the cloud. Let every run put `data/live` and `data/desk` into a second release `live` (replaced each time), and add a line to `scripts/start_dashboard.bat` that fetches it. Do not run `esw daily` on the laptop after the switch.
8. Update DAILY_LOG.md, PHONE_CHECK.md, RUNBOOK.md, STATUS.md, close I-030.

Draft, **not tested** and not in `.github/workflows/`, so that it cannot start by accident:

```yaml
name: daily-log
on:
  workflow_dispatch:
  schedule:                     # UTC. India is 5:30 ahead and has no summer time
    - cron: "7 18 * * 1-5"      # 11:37 PM, Monday to Friday
    - cron: "40 1 * * 1-6"      # 7:10 AM, Monday to Saturday
permissions:
  contents: write
concurrency: daily-log          # never two at a time
jobs:
  run:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    env:
      TZ: Asia/Kolkata
      TIINGO_API_KEY: ${{ secrets.TIINGO_API_KEY }}
      GH_TOKEN: ${{ github.token }}
    steps:
      - uses: actions/checkout@v4          # look up the newest version
        with: { ref: main }
      - run: pip install uv && uv sync --frozen --python 3.11
      - run: gh release download store --pattern store.tar.gz --output - | tar xz
      - run: |
          git config user.name "daily-log"
          git config user.email "daily-log@users.noreply.github.com"
      - run: .venv/bin/python scripts/daily_log.py
```

Not known yet and to be looked at in step 1: whether 8 GB of memory are enough (the laptop has 16), how long a run takes there, and whether a start without `data/raw/live` works.

## 5. GitHub's rules for a private project on the free plan (read on 23 December 2026)

| Rule | Value | For us |
|---|---|---|
| Free computing per month | 12 US dollars; a standard Linux computer costs 0.006 dollars a minute, so about 2,000 minutes | About 48 runs a month. At 10 minutes each: 480 minutes, about 3 dollars of the 12 |
| When it is used up | Without a payment method the runs stop, no bill | Do not add a card |
| Computer | 2 processors, 8 GB memory, 14 GB disk | Disk is enough; memory to be tested |
| Start time | Can be late when GitHub is busy, above all at the full hour | Hence 11:37 PM and 7:10 AM. 8:00 AM is the limit for evidence |
| Schedule | Runs only from the main branch | |
| Switched off after 60 quiet days | GitHub names this for public projects only | The daily commit counts as activity anyway |
| File in a release | Under 2 GB each, no limit in all | 0.4 GB |

Sources: [cost](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [computers](https://docs.github.com/en/actions/reference/runners/github-hosted-runners), [releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases), [secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), [private and public](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility).

## 6. Way back

Disable the workflow (GitHub, **Actions**, `daily-log`, "Disable workflow"), then on the laptop `git pull` and `Enable-ScheduledTask 'ESW forward log'`. The laptop keeps its complete data store; nothing there is deleted by the move.
