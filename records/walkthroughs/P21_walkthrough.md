# P21 Walkthrough — Daily Brief, Dashboard, Scorecard

| Field | Value |
|---|---|
| Phase | P21 |
| Period | 2026-12-23 |
| Author | Claude Code (helpers: two independent reviewers) |

## 1. What was completed

| Task | In short |
|---|---|
| T21.1 daily pipeline | `esw daily`; the Windows task does the same after the evening log. Log first, then the brief, so a failing brief cannot harm the log |
| T21.2 brief and signals | One page (HTML, text), signal sheet with points, reasons, record, past case and risk, table for desks (CSV); any evening since 2024 |
| T21.3 dashboard | Ten pages: Mirae's funds, all funds, risk screen (slide 14), metal or future, price chain, market alarm, money, track record, US background, limits |
| T21.4 live log | `esw report forward`: only lines written in time count; late lines apart; missing evenings listed |
| T21.5 language | Scan over every brief, sheet, table and page; disclaimer everywhere; "candidate" beside every buy or switch |
| T21.6 explainer | Page "Why did the price move?" for any fund and dates, can be saved as one web page |
| T21.7 runbook | `docs/operations/RUNBOOK.md`; `scripts/start_dashboard.bat` |

## 2. How it is built

One set of tables (`data/desk/`, `esw desk`, 15 seconds) joins the research store (to 16 November 2026) and the live store. Brief, dashboard and scorecard read them and compute no signal of their own. Exam figures come from `esw.value.report.facts` and the stored exam tables.

## 3. Surprises

- **The live log would have stopped on 1 January 2027**, because the trading calendar ended with the year. The gold signal had already been missing since 14 December (I-025).
- **The T-bill yield was three months old** (5.39% instead of 6.11%). With the right one the gold signal of 22 December is "no change", not "metal" (I-028).
- **A changed alarm stage would not have been logged** if its number stayed the same (I-027). All three were fixed before the first live evening.
- **The pitched risk screen is real now:** SILVERAG stood at HIGH with 28% on 14 October 2025, two trading days before its lasting breakdown; on the evening between it was back at WATCH, 12% (F74). The slide's mock-up said 34%.
- For gold the breakdown chance is far too high: at HIGH it says about 22%, in the exam years 4% happened. In silver 20% happened. Now shown per metal.

## 4. Decisions

D-075 (how brief, dashboard and scorecard work, and what was changed against the plan), D-076 (rupees counted on the metal bought).

## 5. Independent reviews

Two reviewers, both before the phase was called done.

1. **Figures:** recomputed prices and premiums of 125 fund evenings, 1,468 alarm states, 1,176 outcomes, 180 purchases, 69,749 chances, without a difference. Nine must-fix points, among them rupees taken on the money spent instead of the metal bought, "Rs nan" for a missing NAV, holidays named before they were announced, one duty change that never happened. All fixed.
2. **Reading as Mirae would:** the first page did not show what the system can do; the evening of the crash talked about dear funds; every second choice on the risk screen was ignored; overseas funds had a green tick at +47%. All fixed, and the clicks are now tests.
3. **Figures, second look:** the nine points are right, no look-ahead found. Six new points, all fixed: the headline named the dearest fund among the busier ones without saying so (8 October 2025: GOLD360 stood at 10.1%, TATSILV at 5.9%); "12 alarms, 6 false" was written after "silver" but counts gold and silver; F74 left out the evening of 15 October; the gold page used the old T-bill yield for October and November 2026.

Accepted and not changed: "usual swings" in the reasons (the sentences are frozen; the word is explained on the last page); the duty table of 2018 to 2021 (I-029).

## 5a. After the phase was verified (same evening)

- The user accepted brief and dashboard (MI-12 part A).
- **Sleeping laptop:** the guide promised that a sleeping laptop is woken; that was never tested and is doubtful on this machine (I-030). Guide corrected; the run now keeps the laptop awake while it works.
- **Private project (D-077):** phone check rewritten, one sentence on the Track record page corrected (I-033). Upload from the laptop still works.
- **Run in the cloud:** measured which 0.46 GB of the 4 GB the run needs and proved it in a separate copy (F80). Plan with steps, costs and draft in `docs/operations/CLOUD_MOVE.md`; to be done after P22.
- All faults of this phase in one place: I-025 to I-033.

## 6. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| A separate US brief and signals (phase plan) | Left out: 99% of US gaps close by themselves; one background page |
| Incident replay as its own page | Replaced by "any evening since 2024" on every page, with "What happened next" beside it |
| Detecting a new import duty from prices | Not possible, wild days look the same (11 of 733 evenings); the system asks instead |
| Overnight moves of the world price as a sign of one-day breaks | No help: 55 silver nights of 5% or more since 2024, one break (F77) |
| Hosting the dashboard | Left to the user (MI-12, part B) |
| Daily run on GitHub's computers | Yes, but after P22 (D-077) |

## 7. Requirements delivered

R05 (interactive), R09 and B05, R10, R11, B01, B03, P01, P05, P08. R18 changed (D-075).

## 8. How to reproduce

`python -m esw value build`, `python -m esw daily --no-update`, `python -m esw brief --day 2025-10-08`, `scripts\start_dashboard.bat`.

## 9. Handoff

P22: deck, summary, final report, sign-off (MI-12). The prompt is in `records/HANDOFF.md`. First live evening: data of 23 December 2026, logged at 23:30 or 07:15.
