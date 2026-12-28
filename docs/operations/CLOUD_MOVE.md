# Moving the daily run from the laptop to GitHub

**Status on 25 December 2026: started, on trial (D-102).** The runs work on GitHub's computers when they are started by hand. They write to the branch `cloud-test`, not to `main`. The laptop still does the runs that count ([DAILY_LOG.md](DAILY_LOG.md), [AFTERNOON.md](AFTERNOON.md)). Key, token and timer are set since 27 December 2026. Open: five trading days side by side from 28 December, then the switch.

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
| Which files the run needs | **Tested** on 25 December 2026: the folders of section 3, packed about 0.4 GB. The evening of 24 December, replayed with only these files, gave the same signals and the same brief; what differed came from the later hour (MCX's file, late NAVs and two corrected contract prices at Yahoo had arrived) |
| Is it free? | **Yes**, read again at GitHub on 25 December 2026, see section 5 |
| Does GitHub's own timer start on time? | **No.** Two public projects that fetch NSE files this way were started about 4 to 9 hours late on every trading day from 16 to 24 December 2026 (planned 12:30, 14:30 and 17:30 UTC, started between 17:50 and 23:44 UTC; one evening only the next morning). An outside timer is needed for all three runs, see section 4, step 5 |
| Do the sources answer GitHub's computers? | **17 of 18 yes**, tested on 25 December 2026 with `scripts/cloud_probe.py`: NSE's day files, NSE's website with the live fund value, AMFI, IBJA, RBI, Samco (MCX), Yahoo, SPDR, iShares, USCF, Teucrium, the US central bank. Tiingo answers and asks for the key |
| Which one refuses? | **Invesco** (HTTP 406). It is left at that, no trick is used. The NAVs of three US funds are then missing: DBC, DBA, DBO. They never had a line of their own in the log; a trial without them gave the same lines (I-061) |
| Does the daily run work there? | **Yes.** Evening run 55 seconds, 1.5 of 8 GB memory; with installing and fetching the data 1.5 minutes. Afternoon signal of 24 December asked again: same lines as in the real log, 1 minute in all |
| Cost | Nothing, as long as no payment card is on file, see section 5 |

## 2. What the user does

**Step 1. No payment card.** GitHub, your picture, **Settings**, **Billing and licensing**, **Payment information**: no card should be there.

**Step 2. The key for US prices. DONE on 27 December 2026, tested: a cloud run went through without any problem.** GitHub, project page, **Settings**, **Secrets and variables**, **Actions**, **New repository secret**. Name: `TIINGO_API_KEY`. Secret: the text after `TIINGO_API_KEY=` in the file `.env` on the laptop. **Add secret**. Never paste it into a chat.

**Step 3. A token that can only start the runs.** GitHub, your picture, **Settings**, **Developer settings**, **Personal access tokens**, **Fine-grained tokens**, **Generate new token**.
- Name: `esw timer`. Expiration: the longest offered, at most one year. Note the date: after it the runs stop.
- Repository access: **Only select repositories**, `ETF-Liquidity-Prediction`.
- Permissions, Repositories: add **Actions**, set it to **Read and write**. Nothing else ("Metadata: read" is added by itself).
- **Generate token**, copy it. It is shown only once and goes into cron-job.org only, never into a chat.

**Step 4. The timer.** Make a free account at [cron-job.org](https://cron-job.org), then **Create cronjob** three times:

| Title | Days | Time | Request body |
|---|---|---|---|
| ESW evening | Monday to Friday | 11:30 PM (23:30) | `{"ref":"main","inputs":{"run":"daily"}}` |
| ESW morning | Monday to Saturday | 7:15 AM (7:15) | `{"ref":"main","inputs":{"run":"daily"}}` |
| ESW afternoon | Monday to Friday | 2:32 PM (14:32) | `{"ref":"main","inputs":{"run":"afternoon"}}` |

The same in all three:
- URL: `https://api.github.com/repos/drachmacollector/ETF-Liquidity-Prediction/actions/workflows/daily-log.yml/dispatches`
- Schedule: custom, with the days and time of the table. Time zone (under **Advanced**): **Asia/Kolkata**.
- **Advanced**, request method: **POST**. Request body: from the table.
- **Advanced**, headers, three lines: `Authorization` = `Bearer ` and then the token (one space between); `Accept` = `application/vnd.github+json`; `Content-Type` = `application/json`.
- Switch on the message for failed runs. **Test run** must answer 200 or 204. 401 means a wrong token, 404 a wrong address or a missing permission.

**Step 5.** Tell the chat "timer is set". It checks that the runs come and are complete.

**Step 6.** After five trading days side by side: say yes or no to switching off the laptop's tasks.

**The project is public since 29 December 2026 (D-104); what follows was written before.** Some prices in the data are free for research only (IBJA, republished MCX files). Whoever is added under **Collaborators** can download them too, so do not add anyone from Mirae without thinking of that; send files instead.

## 3. The files

| Part | Folders | Size | Changes? |
|---|---|---|---|
| Fixed store | `data/staged`, `data/held_out/in_all`, `data/derived/explain`, `data/derived/value`, `data/manual_drop/{in_spot,us_iss_globalx,us_iss_uscf}`, `data/raw/_probes/us_iss_ishares/product_screener.json`, `runs/20261223-092953_lockbox_in_all/explain`, `data/desk/base*` | about 362 MB | Only after `esw value build`, `esw desk --base` or a new MCX export |
| Daily files | `data/raw/live/{in_bhav,in_amfi_report,in_tbill_rbi}` | 28 MB | Grows every day. Missing files are downloaded again |
| Made new by every run | `data/live`, `data/desk` | 57 MB | Yes |

**Also in the fixed store since P23 to P27:** `data/derived/afternoon`, `contra`, `oilgas`, `screen`. **Also carried from run to run:** `data/raw/in_yf_intraday` and `data/raw/mkt_yf/oilgas_live`; the rest of `data/raw/mkt_yf` is not needed. `data/desk/base*` travels with `data/desk`. The list that counts is `PARTS` in `scripts/cloud_store.py`; the trial of 25 December 2026 ran with exactly these files.

**What must be carried from one run to the next.** A computer of GitHub starts empty every time. Yahoo gives 5-minute prices only for the last 60 days, so our own collection must not be lost. After every run these go back into the release `live`: `data/live`, `data/desk`, `data/raw/in_yf_intraday`, `data/raw/mkt_yf/oilgas_live` and the daily files of the table. Upload the new file first, delete the old one afterwards. The logs themselves are in the project (Git) and are safe.

Not needed: the rest of `data/raw` (2.3 GB), `data/held_out/us` and the rehearsal copies, `data/curated`, the other runs, `.env`.

GitHub does not take such files in the project itself (they are in `.gitignore`, and that stays). They go into a **release** of the private project: one packed file, less than 2 GB allowed per file.

## 4. Steps for the chat that does it

| Step | State |
|---|---|
| 1. Test the sources | **Done** 25 December 2026, `scripts/cloud_probe.py` |
| 2. Upload the data | **Done** 25 December 2026: releases `store` (fixed part) and `live` (made new by every run, the newest 4 files are kept). `scripts/cloud_store.py` packs, fetches and puts back; it refuses `.env` and stakeholder files |
| 3. Changes in the run scripts | **Done** on branch `cloud-test`: message in the summary of the run, a problem ends the run as failed (GitHub sends a mail), commits in the user's name, branch from `ESW_LOG_BRANCH`. On the laptop nothing changes |
| 4. Workflow | **Done**: `.github/workflows/daily-log.yml` on `main`, started by hand or by the timer only |
| 5. Key and timer | Key **done** (27 December 2026, a run by hand reported no problem). Token and timer **set by the user** (27 December 2026); a test from cron-job.org started a daily run at 10:32 PM, no problem. Not seen yet: the afternoon job, and whether all three come at their time |
| 6. Five trading days side by side | Due 28 December 2026 to 1 January 2027 (timer set on 27 December). `python scripts/cloud_compare.py 2026-12-28` (branch `cloud-test`) shows line by line what is the same and when each side wrote it |
| 7. The switch | Below |
| 8. Dashboard and guides | Below |

**What counts as passed (step 6):** every cloud line in time; the same signals as the laptop when both had the same data; a difference must have a known reason (one side ran at another hour, or DBC, DBA, DBO).

**The switch (step 7), only after the user's yes:**
1. Bring the scripts and the test of `cloud-test` to `main`, **not** its log files: `git checkout cloud-test -- scripts tests/unit/test_cloud.py`. The laptop's log is the real one.
2. In `daily-log.yml` set `ESW_LOG_BRANCH: main`.
3. On the laptop pack `live` once more and upload it, so that the cloud goes on from the laptop's last state.
4. `Disable-ScheduledTask 'ESW forward log'` and `Disable-ScheduledTask 'ESW afternoon'`. Never let both write to `main`: two writers collide.

**Dashboard (step 8).** It reads `data/desk` and `data/live`. After the switch add a line to `scripts/start_dashboard.bat` that does `git pull` and fetches the newest `live` file. No `esw daily` on the laptop any more. Then update DAILY_LOG.md, AFTERNOON.md, PHONE_CHECK.md, RUNBOOK.md and STATUS.md, and close I-030 and I-054.

**After a new exam, `esw value build`, `esw desk --base` or a new MCX export:** pack and upload `store` again (`python scripts/cloud_store.py pack store store-<UTC time>.tar.gz`, then `gh release upload store <file>`). The time in the name must be the real UTC time, because the newest name is taken.

## 5. What it costs: nothing (GitHub's rules, read again on 25 December 2026)

| Rule | Value | For us |
|---|---|---|
| Free computing per month, private project, free plan | 12 US dollars' worth; a standard Linux computer uses 0.006 dollars a minute, so about 2,000 minutes | About 70 runs a month. Measured: 1 to 1.7 minutes a run, counted as 2. About 140 minutes, less than 1 of the 12 dollars |
| When it is used up | Without a payment card on file the runs are blocked until the next month, no bill | Never add a card. With a card, set the budget for Actions to 0 with "stop usage" |
| Files in a release | Under 2 GB each, no limit in all, none on downloads | About 0.5 GB |
| Other storage ("artifacts") | 500 MB free | Not used |
| Computer | 2 processors, 8 GB memory, 14 GB disk | Enough: 1.5 GB memory used |
| Outside timer, cron-job.org | Free, paid by donations, up to once a minute | 3 jobs |
| What Actions are for | GitHub's terms: for work that belongs to the software project in the repository | A short run of the project's own program three times a day; light use |

Sources: [cost](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [price per minute](https://docs.github.com/en/billing/reference/actions-runner-pricing), [schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [computers](https://docs.github.com/en/actions/reference/runners/github-hosted-runners), [releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases), [terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features), [secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), [timer](https://cron-job.org/en/faq/), [Oracle's free server](https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm). Start times and NSE downloads seen in the public runs of [project-oracle-denarius](https://github.com/AtulShince27/project-oracle-denarius/actions) and [market-radar](https://github.com/131010/market-radar/actions).

## 6. Way back

Disable the workflow (GitHub, **Actions**, `daily-log`, "Disable workflow"), switch off the jobs at cron-job.org, then on the laptop `git pull`, `Enable-ScheduledTask 'ESW forward log'` and `Enable-ScheduledTask 'ESW afternoon'`. The laptop keeps its complete data store; nothing there is deleted by the move.
