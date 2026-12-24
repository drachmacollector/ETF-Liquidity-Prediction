# P25 Walkthrough — Risk Screen and Alarm, Second Version

| Field | Value |
|---|---|
| Phase | P25 |
| Status | VERIFIED |
| Period | 2026-12-24, 3:30 PM to about 4:00 PM |
| Author | Claude Code (helper: one independent reviewer) |

## 1. What was completed

| What | Where |
|---|---|
| All judged evenings with market state and storms | `esw.screen.cases` |
| Plain correction, known on the day | `esw.screen.correct` |
| Card learned again, stretch left out | `esw.screen.relearn` |
| Versions of the alarm | `esw.screen.alarm_versions` |
| Rule, run, page | `config/screen_rule.md`, `esw.screen.run`, `report`; `reports/screen/screen_tests.md` |
| Added after the result | `esw.screen.after` |
| Trial log | `esw.screen.live`, `docs/operations/SCREEN_LOG.md` |
| One sentence on the risk page | `esw.screen.record`, `app/views/risk.py` |

## 2. Results

F116 to F121. In one sentence: the chances cannot be made honest from the past, but HIGH deserves attention only while the whole market of that metal is tense.

## 3. Surprises

- **The old years chose the wrong version**, by a hair: they are nearly all gold, and gold did not need the market state.
- **A perfect average that was luck:** said 29%, true 29% in tense silver, and wrong by 9 points or more in every single spell.
- **One Sunday made six gold breakdowns:** 1 February 2026, an old NAV.
- **The reviewer found the most useful answer** in our own table; we had not tried the plainest rule.

## 4. Decisions and deviations from the plan

D-095, D-096. Few cases are pulled towards both metals, not towards the metal's own average. The dashboard shows a count and not a corrected chance, because no correction passed. A trial log runs although the letter of the rule did not allow it; it says so itself.

## 5. Better alternatives considered

- Showing the version with calm and tense apart as "corrected chance": it gains nothing known on the day in silver.
- Changing the levels of the frozen card: its record would end.
- More versions: two events cannot tell them apart.

## 6. Requirements delivered

G2 and G6: an honest record beside every level. The pitched screen (slide 14, P05, P08) with its limits. Not delivered: a better chance.

## 7. How to check it yourself

Open `reports/screen/screen_tests.md`. Again from the start: `python -m esw.screen.run` (half a minute), `python -m esw.screen.report`. On the dashboard: page "Risk screen", evening 14 October 2025, then 23 December 2026.

## 8. For P27

Put the reading "HIGH only counts in a tense market" where a reader sees it first, always with its price. Correct F74 and F82 wherever they are told without the old NAV. Add the trial log to the common scorecard.
