# P18 Walkthrough — Every Signal Explains Itself

| Field | Value |
|---|---|
| Phase | P18 |
| Status at time of writing | See `records/STATUS.md` |
| Period | 2026-12-23 |
| Author | Claude Code |

## 1. What was completed

| Task | State | In short |
|---|---|---|
| T18.1 Reasons | Done | Up to three per forecast, one per group of signals, from `templates.yaml` |
| T18.2 Cause tags, past cases | Done, rule changed | Rare evidence in place of card points (D-058); closest past day, trade, contract or incident |
| T18.3 Price-chain texts | Done | 45,004 Indian fund-days; the parts of the weekly move add up |
| T18.4 Check on development years | Done | `reports/explain/explain_dev_report_v2.md` |
| T18.5 Freeze and MI-11 | Draft | `config/pre_registration_appendix_draft.md`, `records/acceptance/MI-11_lockbox_request.md`; waiting for the user |

## 2. Findings

F40 to F44 in `records/FINDINGS.md`. Tags agree with 5 of 10 incidents (4 by always naming the same cause). No single cause stands out on 85% of Indian and 89% of US days; most often named otherwise: hard to trade.

## 3. Checks made

- The frozen cards were refitted for every year and give the stored forecasts exactly (limit 0.000001).
- Later data never change an earlier tag, record or past case (tests).
- Every text scanned for banned words; no advice words in reasons.
- Example texts in the report are the last signal of each kind, not hand-picked.
- An independent review recomputed records, cases and tags and found six errors, now fixed (I-014).

## 4. Decisions

D-058 and D-059 made; D-060 (H-SIMPLE) and D-061 (two parts) proposed.

## 5. Deviations and limits

| Item | Effect |
|---|---|
| Trees have stored contributions but no sentences | None: no output uses trees |
| 2009 and 2008 cases have no card forecast (test years start in 2010) | Reviewed by tag, incident and price chain only |
| China 2015 has no fund data | 10 of 11 incidents checked |
| Causes in the list were set by AI (D-036) | Weakens the check |

## 6. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Card points as causes (the plan) | 0 of 10 |
| Cause with the largest swing | 5 of 10, but always names a cause, also on calm days |
| Naming a second cause | 7 of 10 with the second counted; shown, but not the measure |
| Similar past days as the forecast | Ranks worse than the card |

## 7. Requirements delivered

R05, R12, R14 (explanations), P08.

## 8. How to reproduce

`esw explain dev` (about 7 minutes; `--reuse-points` about 2), `esw prereg-expl` (draft).

## 9. Handoff

After the user's answers: freeze with `esw prereg-expl --approval "..."`, record the hash, then MI-11. P19 waits for MI-11; P21 can start on development data.
