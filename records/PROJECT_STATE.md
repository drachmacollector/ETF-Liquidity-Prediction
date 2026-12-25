# Project state: for whoever goes on with it

*Written at the end of P22, brought up to date on 25 December 2026, when the user called the project finished. What is true today stands in [STATUS.md](STATUS.md); this page explains the whole.*

## In five lines

- The system measures every evening how dear each Indian gold and silver ETF is, forecasts how much of that goes, warns of market-wide stress, and explains the price. Mirae's GOLDETF and SILVERAG come first. Since 24 December 2026 it also speaks at 2:32 PM, while one can still act, and explains why US oil and gas ETFs do not follow the price in the news.
- What works, with sources and limits: [final report](../reports/final/Technical_Report.md). What did not work is in its section 8.
- It runs by itself on the user's laptop (Windows tasks, 11:30 PM, 7:15 AM and 2:32 PM).
- The research years are used up. Only the five live logs can prove anything new: `reports/forward/all_logs.md`.
- The second presentation to Mirae is weeks to months away. No deck is made before the user asks (D-078).

## Where things are

| You need | Look at |
|---|---|
| Rules that must not change without a decision | `config/pre_registration*.md`, D-063, D-067, D-072, D-073, D-075, D-076 |
| Signals of the live system | `src/esw/value/` (premium call, alarm, rupees, chain, other fund), `src/esw/monitors/` (log) |
| Brief, dashboard tables, scorecard | `src/esw/brief/`, dashboard `app/` |
| What P23 to P26 found, for pages and report | `src/esw/brief/added.py`; code `src/esw/afternoon/`, `contra/`, `oilgas/`, `screen/`; tests `reports/<same name>/` |
| First page "Now", block of the brief, scorecard over all logs | `src/esw/brief/now.py`, `afternoon_note.py`, `logs.py`; last step of the daily runs `together.py` |
| Forecast cards | `src/esw/models/`, settings `config/model_configs/` |
| Summary and report | `src/esw/final/`, result `reports/final/` |
| Research data to 16 November 2026 | `data/curated`, `data/derived`; test years `data/held_out/` |
| Newest days | `data/live`, `data/desk` |
| Every downloaded file with its checksum | `data/manifests/ingest_log.jsonl` |
| All runs | `runs/registry.csv`; not to be quoted: [ISSUES.md](ISSUES.md) I-014, I-022, D-076 |

Data are not on GitHub. They exist only on the user's laptop. **A backup of the folder `data/` (about 4 GB) on another disk is worth having.**

## To go on

1. `CLAUDE.md`, then [STATUS.md](STATUS.md), the last entries of [PROGRESS_LOG.md](PROGRESS_LOG.md), [HANDOFF.md](HANDOFF.md).
2. New computer: clone the project, `uv sync --frozen --python 3.11 --extra dev`, copy `data/` and `.env`. Tested with a clean copy in P22 (`acceptance/P22_acceptance.md`).
3. Rebuild everything: `esw rebuild`, `esw build pricing`, `chain`, `labels`, `targets`, `features`, `esw value build`, `esw desk --base`. The research tables come out exactly the same.
   Tables of P23 to P26: commands in the [runbook](../docs/operations/RUNBOOK.md).
4. After any change of a figure: `esw report final`, then read what changed in `reports/final/traceability.csv`.

## Dates to remember

| When | What |
|---|---|
| Every day | Nothing by hand. Look at the scorecard now and then: `reports/forward/all_logs.md` |
| January 2027 | The cards are fitted again on data to the end of 2026, by themselves |
| 28 January to 4 February 2027 | Optional: MCX screenshots (MI-15) |
| 1 February 2027, expected | Union Budget. The same evening: did the import duty change? If yes, one row in `reference/duty_india.csv` |
| December 2027 | Add NSE's holidays of 2028 to `reference/calendar_holidays_in.csv` |

## What could come next, most useful first

P23 to P27 of the plan `docs/technical/phases/P23_to_P28_Better_Results_Plan.md` are built; P28 (cloud) waits for the user's word.

1. **Let the live logs grow** and judge them at 20 calls in 5 events, 5 alarms, 10 episodes; corrected chances at 5 tense spells or 20 warnings in a calm market. Not before.
2. **Move the daily run to GitHub's computers** (MI-16, `docs/operations/CLOUD_MOVE.md`), when the user says so. The laptop is off at night and when the user travels; that is the weakest point today (I-030, I-054).
3. **Deck for the second presentation**, when the user asks.
4. **Mirae's own data**: units created and redeemed, market makers' quotes. Does pressure show earlier? Possible only after the second presentation.
5. **What a contract change and a metal trade cost a fund** (MI-15, a broker, a dealer). It decides whether the gold signal is worth 1% a year or nothing.
6. **Data licences** before any use beyond research.
7. **The chances of the risk screen.** P25 tried and could not make them honest from the past. The trial log decides.

Not worth another try without new data: trades of the ETF against the future (tested twice, P19 and P24), pairs of oil or gas funds, trading every gap, naming the cause of a gap, fitting the alarm on more signals.
