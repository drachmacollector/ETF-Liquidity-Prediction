# P27 Walkthrough — Put Together, Checked, Closed

| Field | Value |
|---|---|
| Phase | P27 |
| Status | IMPLEMENTED. VERIFIED only on the user's yes to "is the project finished?" |
| Period | 2026-12-24, 4:15 PM to about 5:00 PM |
| Author | Claude Code (helpers: two independent reviewers) |

## 1. What was completed

| What | Where |
|---|---|
| Figures of P23 to P26 in one place | `esw.brief.added` |
| First page "Now" | `esw.brief.now`, `app/views/now.py` |
| Contra trade, Units needed, US oil and gas ETFs | `app/views/contra.py`, `units.py`, `oilgas.py` |
| Split of the US funds up to yesterday | `esw.oilgas.now`, `data/desk/oilgas_split.parquet` |
| How to read HIGH, with counts and price | `app/views/risk.py` |
| Block of the evening brief | `esw.brief.afternoon_note` |
| One scorecard over all logs | `esw.brief.logs`, `reports/forward/all_logs.md`; last step of both daily runs `esw.brief.together` |
| Report and summary with P23 to P26 | `reports/final/`, sections 6.7 to 6.11, claims C17 to C22 |
| Requirement table, user guide, runbook | `docs/stakeholder/`, `docs/operations/` |

## 2. Results

F122 to F124. In one sentence: the figures hold in a clean copy and with other people's code; two of our sentences did not, and are repaired.

## 3. Surprises

- **"31 of 31" was 29.** The mark counted from half a percent, our sentence said one percent.
- **One block was enough, but nobody would have wanted it:** on 28 of 31 such days GOLDETF traded less than one block in the whole day.
- **A scorecard must be tried on bad days.** On its first day everything was clean, and three ways to hide a missing answer went unseen until a reviewer made up logs.
- **The 7:15 AM run of 24 December came at 11:58 AM**, so the line on metal or future was late (I-054).

## 4. Decisions and deviations from the plan

D-097, D-098. "Corrected chances" of T27.1 are not on the dashboard, because no correction passed (D-096); the reading of HIGH stands there instead. The brief got one more print size.

## 5. Better alternatives considered

- **A calculator for the contra trade:** dropped, it would invite use of a trade that does not pay.
- **The log table on the first page:** the reviewer asked for the record instead; one line about the logs is left, the table moved to Track record.
- **Units needed today, live:** possible, but a new calculation. Not built; no search in this phase.

## 6. Requirements delivered

R03, R04, R08, R09, R10, R17, R18, P06 and B01 brought up to date; R13, R16 and B04 now carry a stricter state.

## 7. Open

- The user's answer: is the project finished? Only on a yes: MI-12, P22 and P27 to VERIFIED and the tag `v3.0-research-complete`.
- P23 stays IMPLEMENTED until five afternoons in a row were in time (1 so far, 31 December 2026 at the earliest).
- First lines of the paper log, the oil and gas log and the corrected chances are due tonight and tomorrow morning.
