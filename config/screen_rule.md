# Risk screen and alarm, second version (P25)

Written on 24 December 2026, before any corrected chance, relearned card or alarm version was computed with true outcomes. Committed first; its hash stands in `records/DECISIONS.md` (D-095). Code: `src/esw/screen/`.

*Model estimate for internal research. Not investment advice.*

**This is a second look, not an exam.** The years 2024 to 2026 are used up. Seen before this rule was written: how often a breakdown followed each level, by metal, year and market state (F82 and the same table with PRESSURE and ALARM), the list of all breakdowns with the levels of the five evenings before them, and the dates of all HIGH evenings. The idea of using the market state comes from there. Not seen: any corrected chance, any relearned card, any version of the alarm.

**What can be proven.** Silver: 39 breakdowns of single funds since 2022, 31 of them in October 2025 and January 2026: two events. So no version can be called a better forecaster. Judged are honest chances and false alarms.

## Data

1. **Case** = one Indian gold or silver ETF on one evening with a known outcome, 1 January 2014 to 3 November 2026, the same cases as in the exam (F58, F82). "Said" = chance of the frozen card, each year fitted on the years before. "True" = a lasting breakdown of that fund begins within 5 trading days (Specification 4.7, unchanged).
2. **An outcome counts as known** 10 trading days after its evening (it needs 9).
3. **Market state** = the live alarm of that evening: calm, or tense (PRESSURE or ALARM).
4. **Storms** = October 2025; January and February 2026 (as in F82).
5. **Found in the data check:** 6 of the 8 gold breakdowns and 1 of the 16 silver ones that began in 2026 last three days only because 1 February 2026 (Sunday, Budget) is one of them. London was closed and the NAV was an old one (D-073); without that day they last two. The same holds for one silver breakdown of 31 December 2025, because of 1 January 2026. The outcome is not changed, because it is the project's definition. Every main figure is also shown without these breakdowns.
6. The limits of WATCH (5.6%) and HIGH (14.7%) and the choice of the card's signals used years up to 2023. The card therefore looked better in those years than it can later, and shares learned there are rather too high.

## Part B. The plain correction (T25.2)

1. **Corrected chance** = share of earlier cases with the same metal, the same level (NORMAL, WATCH, HIGH) and the same market state that were followed by a breakdown, only cases known that evening.
2. **Few cases:** the share is pulled towards the share of both metals together in that cell, and that one towards the share of the level as a whole. Weight: number of different months with cases, against 5. A storm of 160 fund-days counts as one or two months, not as 160 cases. (The plan said "towards the metal's average". Silver had too few cases of its own before October 2025: one HIGH case in 34 had come true. Known when this was decided.)
3. **Chosen on 2016 to 2023, by the program, before 2024 is computed:** with or without the market state; memory of all years, 5 years or 3 years. Six versions, smallest log error on the evenings at WATCH or HIGH.
4. **Corrected level:** the same limits, 5.6% and 14.7%, on the corrected chance.

## Part C. Relearning the card (T25.3)

Six stretches since 2024 (2024; January to September 2025; October 2025; November and December 2025; January and February 2026; March to November 2026). Each is left out in turn, with ten trading days on both sides; everything else, also later years, is learned from. Compared on the same cases: the frozen recipe learned again, the recipe with gold and silver apart, a plain table by size and age of the gap, and the plain correction with the same lessons.

**A relearned card replaces the plain correction only if** its squared error is smaller in gold, in silver and in each of the two storms, the whole 95% range of the difference over all cases is below 0 (months drawn again), and marks 2 and 3 are not worse. Otherwise the plain correction is taken.

## Part D. The alarm (T25.4)

Counted for 2014 to 2023 and 2024 to 2026: today's rule; ALARM only after two evenings; PRESSURE only after two evenings; both; only when gold and silver are both not calm. A version is shown beside today's rule only if in 2024 to 2026 it has at most half of the false alarms, not fewer breaks warned, not fewer right alarms, and in 2014 to 2023 not fewer breaks warned. The alarm of the live log keeps its rule in any case.

## Marks

Main version: known on the day, 2024 to 2026. The same marks are shown for the left-out stretches.

| Mark | Met if |
|---|---|
| 1. Honest chances | on evenings at HIGH of the frozen card the corrected chance is within 5 points of what followed, in each of four cells: gold calm, gold tense, silver calm, silver tense |
| 2. Half the false alarms | outside the two storms at most half as many false HIGH evenings as today, and at most half as many false warnings (one fund, evenings with at most five trading days between them) |
| 3. No warning lost | of the breakdowns that began in the two storms, not fewer had a HIGH evening in the five trading days before than today. Every fund that loses its warning is named |

**Shown beside it, any of which can make it worse:** by storm and calm dates; events; pull of 2 and 10 months; the five versions not chosen; three market states; HIGH from 10% and 20%; without breakdowns that rest on the old NAV; 2016 to 2023, where the correction may cost warnings.

**What we expect.** Mark 1 fails: in silver storms the true share was far above anything known before, and in gold the tense share of 2014 to 2023 (about 19%) was far above that of 2024 to 2026. Mark 2 is likely in silver, open in gold. Mark 3 may lose one or two warnings that came in the PRESSURE stage. No relearned card beats the correction. No version of the alarm passes.

**What follows.** The corrected chance is shown beside the frozen one, and logged from the first evening after the review, if on the left-out stretches its squared error is smaller than the frozen card's in gold and in silver and it is nearer to the truth on HIGH evenings on average over the four cells. Whether mark 2 and 3 are met decides if a corrected level is shown too, or only the chance. The frozen card, its levels and all logs stay as they are.

## Runs

`python -m esw.screen.run`, once. If a fault is repaired later, both states are told.
