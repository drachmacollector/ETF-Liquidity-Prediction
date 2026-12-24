# Runbook: brief, dashboard, live log

## Every day

Nothing. The Windows task **ESW afternoon** (2:32 PM) writes the afternoon signal. The Windows task **ESW forward log** (11:30 PM and 7:15 AM) downloads the data, writes the log, commits it, and then makes the brief, the dashboard tables and the scorecard. A notification says what happened. Details: [`DAILY_LOG.md`](DAILY_LOG.md), protocol `logs/daily_log.txt`.

| To see | Open |
|---|---|
| The brief, one page | `outputs/briefs/brief_IN_<day>.html` (prints on one A4 page), or on the phone `outputs/forward_log/brief.md` on GitHub |
| Reasons, points, record, past case | `outputs/briefs/sheet_IN_<day>.html` |
| The signals as a table | `outputs/signals/signals_IN_<day>.csv` |
| The afternoon signal of 2:32 PM | `outputs/forward_log/afternoon.md`, or the dashboard page "Now" ([`AFTERNOON.md`](AFTERNOON.md)) |
| **All five live logs in one place** | `reports/forward/all_logs.md`; single ones beside it (`scorecard.md` and others) |
| The dashboard | Double-click `scripts\start_dashboard.bat`; it opens http://localhost:8501. Close its window to stop it |

## By hand

All commands start with `.venv\Scripts\python.exe -m esw`. Do not run the first two while a Windows task runs (about 5 minutes from 2:32 PM, 11:30 PM and 7:15 AM).

| Command | What it does | Time |
|---|---|---|
| `daily` | Download, log, tables, brief, scorecard | 4 min |
| `daily --no-update` | The same without download and log | 20 s |
| `brief --day 2025-10-08` | Brief, sheet and table of any evening since 2024, only from what was known then | 5 s |
| `brief --since 2026-10-30` | The second price chain starts on that day instead of the end of last year | 5 s |
| `report forward` | Scorecard of the evening log | 5 s |
| `desk --base` | Rebuild the research part too; needed after `value build` (then it also happens by itself) | 30 s |
| `value chain GOLDETF 2026-01-29 2026-10-30` | Price chain of any fund and dates in the terminal | 5 s |

One more, without `esw`: `.venv\Scripts\python.exe -m esw.brief.together` makes the scorecard over all five logs and the split of the US oil and gas ETFs up to yesterday (10 s). Both daily tasks do it by themselves as their last step.

**On a new computer** the pages "Now", "Contra trade", "Units needed", "US oil and gas ETFs" and the reading of HIGH need the tables of P23 to P26 in `data/derived/`: copy the folder `data/`. To make them again from the raw files see section "Tables of P23 to P26" below.

## How to read the brief

1. **Headline:** quiet, or what is unusual.
2. **Mirae's two funds:** how dear against their own usual level, what should be gone in 1, 3 and 5 trading days, and the risk that a gap of 2% lasts.
3. **Market alarm:** calm, PRESSURE or ALARM for gold and silver, with the three measures behind it.
4. **What to do:** who can do what. "Candidate" means: check it yourself.
5. **Why the price moved:** the points of each link add up to the ETF's return.
6. **What the afternoon said, and what became of it** (since 24 December 2026): the signal of 2:32 PM, the same funds at the close, and NSE's live fund value against tonight's NAV.
7. **Record:** how such signals did, up to that evening.

## When something is wrong

| Sign | Cause | What to do |
|---|---|---|
| "Problem: source failed" in the notification | One website did not answer | Nothing; the next run tries again. If it stays: `logs/daily_log.txt` |
| "no line yet for metal_or_future" | The MCX file came late | Nothing; the next run fills it |
| "the brief was not made" | Error after the log was saved | Run `daily --no-update` and read the error |
| The brief shows an older evening | Fewer than half of the funds have a NAV yet | Wait for the next run |
| "price of <day>" beside a future | No MCX price for the evening | Nothing |
| The dashboard shows an error after a change of the code | It still runs the old code | Close its window and start it again. New data need no restart |
| The dashboard says the tables are missing | `data/desk/` is empty | `desk --base` |

## Tables of P23 to P26

In this order; each writes its own folder in `data/derived/`. The raw downloads must be there.

| Folder | Commands (`.venv\Scripts\python.exe -m ...`) |
|---|---|
| `afternoon` | `esw.afternoon.run`, `esw.afternoon.value_now`, `esw.afternoon.report` |
| `contra` | `esw.contra.run choice`, `esw.contra.run second`, `esw.contra.run units`, `esw.contra.check`, `esw.contra.report` |
| `oilgas` | `esw.oilgas.run learn`, `esw.oilgas.run exam`, `esw.oilgas.report` |
| `screen` | first `esw value build` and `esw desk --base`; then `esw.screen.run`, `esw.screen.report` |

## Once a year

- **December:** NSE publishes the holidays of the next year. Add them to `reference/calendar_holidays_in.csv` (I-025). Without them every weekday counts as a trading day until the price files say otherwise.
- **January:** the cards are fitted on all years before the new one, by themselves. The rules do not change.
- **Before the Budget:** when the government announces the date, set `status` to `announced` in `reference/coming_dates_in.csv` and add the source. After it: if the import duty changed, add a row to `reference/duty_india.csv` the same evening, otherwise the price chain is wrong from that day on.

## What must not be changed without a decision

Cards, limits and rules are frozen (D-063, D-067, D-072, D-073, D-075), and so are the rule files `config/afternoon_rule.md`, `contra_rule.md`, `oilgas_rule.md` and `screen_rule.md` (D-086, D-089, D-093, D-095). The research tables end on 16 November 2026 and stay as they are; everything after that comes from the live store.
