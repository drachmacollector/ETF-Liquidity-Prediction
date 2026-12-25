# Moving the daily run from the laptop to GitHub

**Status: planned, not done. Plan checked and brought up to date on 25 December 2026.** The project is finished (D-100); the move starts when the user says "start the cloud move". Until then the Windows tasks on the laptop do the runs ([DAILY_LOG.md](DAILY_LOG.md), [AFTERNOON.md](AFTERNOON.md)). Nothing in this guide is switched on, and no data have been uploaded.

**Everything must be free (user, 25 December 2026, D-101).** No rented server, no paid plan, no payment card. If the free way does not work, the runs stay on the laptop.

**Why move:** the laptop is switched off at night and when the user travels (I-054). An evening written after 8:00 AM of the next trading day is no evidence any more, a missed afternoon is never filled in.

**What moves:** all three runs, together. The 2:32 PM run needs the prices and NAVs that the evening and morning runs fetched, so it cannot stay behind alone.

| Run | What it does | Must be done by |
|---|---|---|
| 11:30 PM, Monday to Friday | Fetch the day's prices, evening log, brief, corrected chances, scorecards | 8:00 AM of the next trading day |
| 7:15 AM, Monday to Saturday | US funds, late NAVs, MCX's file: metal or future, paper log, oil and gas log | 8:00 AM (metal or future), 3:30 PM (paper log), next US opening (oil and gas) |
| 2:32 PM, Monday to Friday | Afternoon signal | 2:45 PM |

**What stays on the laptop:** the dashboard, all research data and tests, and the full data store (about 4 GB).

## 1. What is already known

| Point | State |
|---|---|
| GitHub project private | **Done** by the user on 23 December 2026. Checked: private, no copies (forks) by others, the public link answers "not found", upload from the laptop still works |
| Which files the run needs | **Measured** on 23 December 2026 in a separate copy on the laptop: about 0.46 GB of the 4 GB. A run with only these files gave the same brief, signal sheet, signal table, scorecard and log, byte for byte |
| The runs added since (P23 to P27): afternoon, paper log, oil and gas log, corrected chances, scorecard over all logs | **Not in that measurement.** Section 3 names the extra folders; measure again before the upload |
| Is it free? | **Yes**, read again at GitHub on 25 December 2026, see section 5 |
| Does GitHub's own timer start on time? | **No.** Two public projects that fetch NSE files this way were started about 4 to 9 hours late on every trading day from 16 to 24 December 2026 (planned 12:30, 14:30 and 17:30 UTC, started between 17:50 and 23:44 UTC; one evening only the next morning). An outside timer is needed for all three runs, see section 4, step 5 |
| Does NSE answer GitHub's computers? | **The archive with the day files: yes**, seen in the public run logs of the same two projects, last on 24 December 2026 (files of 24 December fetched). NSE's normal website: one of them reports that it gets no session there. We need that website only for NSE's live fund value in the afternoon, and the signal works without it |
| Does the code run on Linux? | Unit tests passed on Linux on 18 December 2026 (`reports/review/2026-12-18_repo_review.md`). The daily run itself: **not tested** |
| Do AMFI, IBJA, RBI, Samco (MCX), Tiingo, Yahoo and the US issuers answer a computer of GitHub? | **Not tested. This decides whether the move works at all**, so it comes first |
| Cost | Nothing, as long as no payment card is on file, see section 5 |

## 2. What the user does

1. Look at GitHub, **Settings** (of the account), **Billing and licensing**, **Payment information**: no card should be there. Without a card GitHub cannot bill anything; it stops the runs when the free amount is used up.
2. Say "start the cloud move" in a new chat. This is also the yes to uploading the data of section 3 to the private project.
3. After the test of the sources (section 4, step 1) add one key. On GitHub: project page, **Settings**, **Secrets and variables**, **Actions**, tab **Secrets**, **New repository secret**. Name `TIINGO_API_KEY`, value: the key from the file `.env` on the laptop. **Add secret**. Never paste the key into a chat.
4. Make a free account at [cron-job.org](https://cron-job.org) (the outside timer) and a GitHub token that can do one thing only: start the runs of this one project ("fine-grained token", this repository only, permission **Actions: write**, with an end date). It goes into cron-job.org, never into a chat. The chat that does the move gives the exact clicks.
5. After the week of comparison say yes to switching off the laptop's tasks.

**Keep the project private.** Some prices in the data are free for research only (IBJA, republished MCX files). Whoever is added under **Collaborators** can download them too, so do not add anyone from Mirae without thinking of that; send files instead.

## 3. The files

| Part | Folders | Size | Changes? |
|---|---|---|---|
| Fixed store | `data/staged`, `data/held_out/in_all`, `data/derived/explain`, `data/derived/value`, `data/manual_drop/{in_spot,us_iss_globalx,us_iss_uscf}`, `data/raw/_probes/us_iss_ishares/product_screener.json`, `runs/20261223-092953_lockbox_in_all/explain`, `data/desk/base*` | about 362 MB | Only after `esw value build`, `esw desk --base` or a new MCX export |
| Daily files | `data/raw/live/{in_bhav,in_amfi_report,in_tbill_rbi}` | 28 MB | Grows every day. Missing files are downloaded again |
| Made new by every run | `data/live`, `data/desk` | 57 MB | Yes |

**Added since the measurement (P23 to P27), about 66 MB, still to be checked by a trial run with only these files:** `data/raw/in_yf_intraday` (13 MB), `data/raw/mkt_yf` (30 MB, probably only `oilgas_live`), `data/derived/afternoon`, `contra`, `oilgas`, `screen` (23 MB together).

**What must be carried from one run to the next.** A computer of GitHub starts empty every time. Yahoo gives 5-minute prices only for the last 60 days, so our own collection must not be lost. After every run these go back into the release `live`: `data/live`, `data/desk`, `data/raw/in_yf_intraday`, `data/raw/mkt_yf/oilgas_live` and the daily files of the table. Upload the new file first, delete the old one afterwards. The logs themselves are in the project (Git) and are safe.

Not needed: the rest of `data/raw` (2.3 GB), `data/held_out/us` and the rehearsal copies, `data/curated`, the other runs, `.env`.

GitHub does not take such files in the project itself (they are in `.gitignore`, and that stays). They go into a **release** of the private project: one packed file, less than 2 GB allowed per file.

## 4. Steps for the chat that does it

1. **Test the sources first.** A workflow that is started by hand only, with a read-only token: check out the project, install, fetch the store, run `python -m esw monitors --refresh`, print the result line. It must say `'failed': {}`. Nothing is committed. Do the same with `scripts/afternoon_log.py` in a trial that writes nothing. If a source refuses, stop and decide: another free way to that source, or stay with the laptop. (A free server at Oracle exists, also in India, but it asks for a payment card at sign-up, may be switched off when idle, and its free size was halved in 2026. Only if the user wants it.)
2. Upload the fixed store: pack the folders of section 3, `gh release create store store.tar.gz --notes "..."`. Check the packed file for `.env` and for raw stakeholder material before the upload.
3. Changes in `scripts/daily_log.py`:
   - It decides by the clock of the computer whether it is morning (5:00 to 8:00 AM). GitHub's clock shows UTC, so the workflow must set `TZ: Asia/Kolkata`.
   - Windows notifications do not exist there (the script survives that, it only notes it). Write the message into the job summary instead, and let the job **fail** also on "please check", so that GitHub sends its mail.
   - The commit must carry **the user's name** (D-099, I-058), otherwise GitHub lists a second contributor: `git config` as in the draft, and `permissions: contents: write`.
   - The same three points for `scripts/afternoon_log.py`.
4. Add the workflow (draft below), but let it write to a branch `cloud-test`, not to `main`.
5. **The timer.** Do not use GitHub's `schedule` (hours late, section 1). cron-job.org sends a request to GitHub at 11:30 PM, 7:05 AM and 2:32 PM India time (`POST /repos/<owner>/<project>/actions/workflows/daily-log.yml/dispatches`, with the branch and the name of the run). It is free and has no limit on the number of jobs, but promises no exact second. Measure for a week how many minutes pass until the run has begun. The afternoon has 13 minutes in all, installing included; if that is too tight, the afternoon run may start a few minutes earlier only if its rule allows it (prices of 2:15 PM), otherwise it counts as missed.
6. **Compare for five trading days:** laptop and cloud both run. Same lines in the log, same brief, in time? Only one of them may write to `main`.
7. Switch: the cloud writes to `main`; on the laptop `Disable-ScheduledTask 'ESW forward log'` and `Disable-ScheduledTask 'ESW afternoon'`. Never let both write to `main`: the log only grows, and two writers collide.
8. **Dashboard on the laptop.** It reads `data/desk`, which would then be made in the cloud. Let every run put `data/live` and `data/desk` into a second release `live` (replaced each time), and add a line to `scripts/start_dashboard.bat` that fetches it. Do not run `esw daily` on the laptop after the switch.
9. Update DAILY_LOG.md, AFTERNOON.md, PHONE_CHECK.md, RUNBOOK.md, STATUS.md, close I-030 and I-054.

Draft, **not tested** and not in `.github/workflows/`, so that it cannot start by accident:

```yaml
name: daily-log
on:
  workflow_dispatch:            # started by cron-job.org, not by GitHub's own timer
    inputs:
      run: { type: choice, options: [daily, afternoon], default: daily }
permissions:
  contents: write
concurrency: daily-log          # never two at a time
jobs:
  run:
    runs-on: ubuntu-latest
    timeout-minutes: 30         # a run that hangs cannot eat the free amount
    env:
      TZ: Asia/Kolkata
      TIINGO_API_KEY: ${{ secrets.TIINGO_API_KEY }}
      GH_TOKEN: ${{ github.token }}
    steps:
      - uses: actions/checkout@v4          # look up the newest version
        with: { ref: main }
      - run: pip install uv && uv sync --frozen --python 3.11
      - run: gh release download store --pattern store.tar.gz --output - | tar xz
      - run: gh release download live --pattern live.tar.gz --output - | tar xz
      - run: |
          git config user.name "Nakul"
          git config user.email "173299798+drachmacollector@users.noreply.github.com"
      - run: .venv/bin/python scripts/${{ inputs.run == 'afternoon' && 'afternoon_log.py' || 'daily_log.py' }}
      # then: pack the folders of section 3 and put them back into the release `live`
```

Not known yet and to be looked at in step 1: whether 8 GB of memory are enough (the laptop has 16), how long a run takes there, and whether a start without `data/raw/live` works.

## 5. What it costs: nothing (GitHub's rules, read again on 25 December 2026)

| Rule | Value | For us |
|---|---|---|
| Free computing per month, private project, free plan | 12 US dollars' worth; a standard Linux computer uses 0.006 dollars a minute, so about 2,000 minutes | About 48 evening and morning runs and 22 afternoons a month. The laptop needs 7 to 8 minutes for a long run. Even at 17 and 8 minutes in the cloud: about 1,000 minutes, 6 of the 12 dollars. **An estimate**, to be measured in the test |
| When it is used up | Without a payment card on file the runs are blocked until the next month, no bill | Never add a card. With a card, set the budget for Actions to 0 with "stop usage" |
| Files in a release | Under 2 GB each, no limit in all, none on downloads | About 0.5 GB |
| Other storage ("artifacts") | 500 MB free | Not used |
| Computer | 2 processors, 8 GB memory, 14 GB disk | Disk is enough; memory to be tested (the laptop has 16) |
| Outside timer, cron-job.org | Free, paid by donations, up to once a minute | 3 jobs |
| What Actions are for | GitHub's terms: for work that belongs to the software project in the repository | A short run of the project's own program three times a day; light use |

Sources: [cost](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [price per minute](https://docs.github.com/en/billing/reference/actions-runner-pricing), [schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [computers](https://docs.github.com/en/actions/reference/runners/github-hosted-runners), [releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases), [terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features), [secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), [timer](https://cron-job.org/en/faq/), [Oracle's free server](https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm). Start times and NSE downloads seen in the public runs of [project-oracle-denarius](https://github.com/AtulShince27/project-oracle-denarius/actions) and [market-radar](https://github.com/131010/market-radar/actions).

## 6. Way back

Disable the workflow (GitHub, **Actions**, `daily-log`, "Disable workflow"), switch off the jobs at cron-job.org, then on the laptop `git pull`, `Enable-ScheduledTask 'ESW forward log'` and `Enable-ScheduledTask 'ESW afternoon'`. The laptop keeps its complete data store; nothing there is deleted by the move.
