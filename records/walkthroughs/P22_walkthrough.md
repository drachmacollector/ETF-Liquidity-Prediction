# P22 Walkthrough: Final Checks, Summary, Report

| Field | Value |
|---|---|
| Phase | P22 |
| Period | 2026-12-23 |
| Author | Claude Code (helpers: two independent AI reviewers) |

## 1. What was completed

| Task | In short |
|---|---|
| T22.1 from scratch | Clean copy, new environment: all data tables, both exams and the value study come out the same |
| T22.2 trace and consistency | One list of figures, each with file and place; the build refuses typed numbers. Specification compared with the code (section 15) |
| T22.3 deliverables | Two-page summary, final report with 16 claims and their limits, model card, data card, user guide, project state. **No deck and no speaker notes** (D-078) |
| T22.4 requirements | Every row has a final state |
| T22.5 readiness | Checklist written; signed off on 25 December 2026, tag `v3.0-research-complete` |

## 2. Surprises

- **The figures held, the sentences did not.** 22 statements of the first draft said more than their number. The worst was a hit rate of 20% in silver that is 38% in two storms and 2% in the rest.
- **One figure was wrong in every review so far:** the buyers were Rs 3,190 crore behind metal, not 3,950. Earlier reviewers had used our own "metal per unit" (I-037).
- **21 January 2026:** the premium of 5.4% was gone the next evening (price -7.0%, NAV -1.9%). But the buyer of the fund we named gained only Rs 90, because the test buys at the next close (F81).
- A finished deck was removed on the user's word: the presentation is weeks to months away.

## 3. Decisions

D-078 (no deck now, user), D-079 (how summary and report are made), D-080 (requirements, claims review), D-081 (corrections after the figures review).

## 4. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Check 20 figures by hand and type the rest | Rejected: the build now checks every number |
| Leave the old-NAV days out of "another gold ETF" | Would raise the result to Rs 1,240, but the live log runs with the rule: shown beside it instead (I-035) |
| Repair the breakdown card for gold | No unseen years left to test it on: listed as future work |
| Publish the report as a web page | Not done: the user sends files (D-077) |

## 5. Requirements delivered

R03, R11 (without the deck), R17; final state of all others in the requirement table.

## 6. How to reproduce

`python -m esw value build`, `python -m esw desk --base`, `python -m esw daily --no-update`, `python -m esw report final`. From nothing: `records/PROJECT_STATE.md`, "To go on".

## 7. Where the project stands

Built, checked, running. Next, in this order: sign-off by the user, live evenings, the move of the daily run when the user says so (MI-16), the deck when the user asks for it. The list of what could come later is in `records/PROJECT_STATE.md`.
