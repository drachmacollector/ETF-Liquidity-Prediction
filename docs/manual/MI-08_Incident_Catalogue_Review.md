# MI-08 — Incident Catalogue Review and Sign-off

| Field | Value |
|---|---|
| Needed by phase | P03; **entry condition of P14** (v2.0 plan; formerly of P12, D-016) |
| Required or optional | Required |
| Estimated user time | 45–90 minutes |

## Why this needs you

The incident catalogue's mechanism labels are the ground truth for testing the root-cause explainer. They must be set by people reading the evidence, **before** any model exists, and an independent human check makes them credible.

## Step-by-step

1. Open `reports/catalogue/catalogue_report.md` for the overview, then `reference/incidents.csv` (Excel is fine for reading; **do not save** from Excel — make edits in the agent session or in a text editor).
2. For each incident, check:
   - Is the **primary family** right? (`CRE` creation constraint, `STL` stale NAV, `UND` underlying squeeze/local premium, `LIQ` liquidity drain, `DEM` demand surge, `MKT` market-wide stress — definitions in Research Document §3.)
   - Are the dates plausible (onset, peak, end)?
   - Is it correctly marked as a **near-miss** where nothing persistent happened (e.g., SLV February 2021)?
3. Skim `reference/operational_events.csv`: do the `known_at` dates look like publication dates (not effective dates)?
4. Reply to the agent with either "Approved as is" or a list of changes in this form:
   ```
   INC-US-2013-TAPER: primary family STL → MKT (reason: …)
   INC-IN-2020-COVID: drop (reason: not a documented incident)
   ```

## What the agent does next

Applies your changes, records each as a decision ("Decided by: user"), recomputes agreement statistics (agent vs user) for the report, and marks MI-08 VERIFIED. After this, the labels are only changed through a logged decision, and never after P12 begins.

## v2.0 additions (17 Dec 2026)

Do this review once, together with the items below:

1. The two pass-1/pass-2 disagreements: INC-US-2022-RUSSIA (CRE vs STL) and INC-IN-2020-COVID (LIQ vs MKT).
2. The three analogue-anchor shifts larger than 20 trading days (INC-US-2009-UNG, INC-IN-2013-GOLD, INC-IN-2026-INTL; `reports/labels/label_card.md` §6).
3. **New commodity and basis incidents** the agent proposes in P14 (T14.7), for example: March 2020 COMEX–London gold dislocation (EFP), April 2020 negative WTI and extreme contango, 2013 Indian gold domestic premium, October 2025 Indian silver domestic premium and MCX basis, January–February 2026 metals crash. For each: primary mechanism family (now also `BAS`, `MAC`, `POS`), dates, near-miss or not.

Reply as before ("Approved as is" or a list of changes).

## Outcome (17 Dec 2026)

Done at the user's delegation by AI reviewers (GPT-6 Luna, re-checked by Claude): `reports/catalogue/MI08_review.md`, D-035, D-036. The user chose not to judge the labels personally; the rows are marked `ai_reviewed_user_delegated`.
