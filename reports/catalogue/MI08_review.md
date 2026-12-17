# MI-08 Incident Catalogue Review

Reviewed: 2026-12-17. Decision record: D-035.

## Disagreements and mechanism families

- `INC-US-2022-RUSSIA`: primary family **STL**. The Moscow closure made underlying holdings unpriceable; creations were also suspended, but that is a contributing mechanism. Keep `M1;M3;M8` as mechanism tags and keep the event out of validation because the funds have no usable NAV series.
- `INC-IN-2020-COVID`: primary family **MKT**. The COVID market-wide shock is the main incident context; ETF liquidity withdrawal is contributing (`M5`). Keep both mechanism tags and retain the R evidence grade. The candidate incident and the measured episode labels are distinct records.

## Dates, near-misses, and analogues

- Keep existing incident windows unless evidence already captured in the catalogue says otherwise. `INC-US-2021-SLV` remains a near-miss: the disclosed demand/availability concern did not become a persistent underlying dislocation. The US March 2020 EFP is a persistent basis incident, and October 2025 India silver is a persistent Layer-1 incident; neither is a catalogue near-miss even though the US ETF premium target did not persist. This separates incident reality from the outcome of one particular target.
- Keep the three analogue anchors in `reports/labels/anchor_refinements.csv`: `INC-US-2009-UNG` 2009-08-06, `INC-IN-2013-GOLD` 2013-08-21, and `INC-IN-2026-INTL` 2026-04-15. These are the trading day before each linked, data-detected episode. Their separation from the approximate documented incident onsets is meaningful and is retained as a limitation; it does not rewrite the documented onset dates.
- No date edits to operational events. Their `known_at` fields represent the first recorded public/issuer knowledge timestamp rather than the event's effective date, as documented in each row. Events with month precision remain excluded from point-in-time features.

## P14 catalogue additions

The examples in P14 T14.7 are reviewed with these proposed primary families and windows:

| Incident | Primary family | Dates | Near-miss? | Catalogue action |
|---|---|---|---|---|
| March 2020 COMEX-London EFP | BAS | 2020-03-23 to 2020-04-30 | No; persistent basis dislocation | Existing `INC-US-2020-GOLD-EFP`; `near_miss` is `n` for the broader incident catalogue (changed from `y` in this review). |
| April 2020 negative WTI / extreme contango | BAS | 2020-04-20 to 2020-04-28 (approximate stress window) | No | Added as `INC-US-2020-WTI-NEGATIVE`; retain USO creation suspension as a separate overlapping incident. |
| 2013 Indian gold domestic premium | UND | 2013-07-22 to 2014-11-28 | No | Existing `INC-IN-2013-GOLD`. |
| October 2025 Indian silver premium / MCX basis | UND | 2025-10-09 to 2025-10-17 | No | Existing `INC-IN-2025-SILVER`. |
| January-February 2026 metals crash | MKT | US: 2026-01-29 to 2026-02-06; India: 2026-02-01 to 2026-02-06 | No | Existing `INC-US-2026-METALS` and `INC-IN-2026-CRASH`. |

`MAC` and `POS` are valid additional primary families when the evidence identifies a macro shock or positioning/flow unwind as the main cause; none of these five examples warrants changing its primary family to MAC or POS on the currently captured record. POS may be retained as a contributing explanation for the 2026 crash when the source evidence supports it. The negative-WTI row is now in the catalogue; P14 can use it as a basis replay alongside USO. The reference validator now accepts BAS, MAC, and POS as v2 primary families. Do not duplicate the four already catalogued cases.

## Review summary

All 25 incident rows were reviewed for family, date plausibility, and near-miss status. The two disputed primary families are resolved above. P14's named analogues already exist. No instrument/date deletion was warranted. Source grades and validation inclusion flags were not promoted based on this review.

## Follow-up check (17 Dec 2026, D-036)

This review was performed by an AI assistant (GPT-6 Luna) at the user's delegation and re-checked by Claude, which agrees with every call above. Changes made in the follow-up:

- `review_status` = `ai_reviewed_user_delegated` for all rows (the labels were not reviewed by a person); `reviewed_by` records the reviewers.
- `near_miss` keeps its original meaning (no persistent ETF price–NAV dislocation followed); a new `incident_layer` column says where the incident sits (ETF, BASIS, LAYER1, UNDERLYING). `INC-US-2020-GOLD-EFP` is therefore a BASIS incident with `near_miss = y` (the ETF gap did not persist, P09), consistent with `INC-US-2025-SILVER` (UNDERLYING, `near_miss = y`).
- `INC-US-2020-WTI-NEGATIVE`: instruments US:USO, US:USL, US:DBO; mechanisms M4;M8.
