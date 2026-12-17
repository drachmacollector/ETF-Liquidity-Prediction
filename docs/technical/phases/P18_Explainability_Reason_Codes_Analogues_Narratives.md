# P18: Explainability — Reason Codes, Mechanism Tags, Analogues, Waterfall Narratives; MI-11 Request

| Field | Value |
|---|---|
| Phase ID | P18 |
| Depends on | P17; P03 catalogue reviewed (MI-08) |
| Unlocks | P19 (after MI-11), P21 |
| Estimated effort | 3–4 days |
| Manual interventions | **MI-11** requested at the end (sign-off of Parts A v2, B and this appendix; authorisation to open both lockboxes) |
| Canonical references | System Specification v2.0 §4.14, §4.21, §8.5, §10; archived P13 (SHAP tag rule, analogue finder) |
| Requirements served | R05, R12, R14 (explanations), P08 |

## 1. Purpose

Make every output explain itself in a sentence a product, sales or risk reader understands: which signals pushed the probability (scorecard points; SHAP where the challenger is used), which part of the mechanism is strained (tag), the closest past incident, and where in the price chain today's gap sits (waterfall narrative). Validate tags and analogues on development incidents, then freeze the rules and request MI-11.

## 2. Scope

**In scope:** `esw.explain` (reason codes, tags, analogues, narratives, templates), development validation, appendix freeze, MI-11 request.

**Out of scope:** lockbox evaluation.

## 3. Prerequisites

- [ ] P17 VERIFIED; Part B hash recorded. [ ] MI-08 DONE.

## 4. Implementation specification

### T18.1 Reason codes

Scorecard: the three features contributing the most points, rendered from `src/esw/explain/templates.yaml` with values (e.g. "Futures are 2.1 standard deviations cheaper than fair value", "Domestic silver is 640 bps above import parity", "Premium has been above its normal band for 4 days"). Challenger: TreeSHAP top features, same templates. A test scans templates for banned words (§4.21).

### T18.2 Mechanism tags and analogues

Tag rule as the archived P13 T13.2, extended to families `BAS`, `MAC`, `POS` (§4.14), using points (scorecard) or SHAP (challenger) by family. Analogue finder as archived P13 T13.4 over pre-onset signatures of catalogued incidents known before t, now including commodity/basis incidents added in MI-08 (point-in-time constraint unchanged).

### T18.3 Waterfall narratives

From P13: "Today the ETF costs X% more than the global price: Y from the rupee and duty, Z from the domestic premium, W from futures vs spot, V from the ETF's own premium; the domestic premium is the part that moved this week." Templates, no free text generation.

### T18.4 Development validation

Tag agreement with catalogue primary families (development incidents), analogue agreement (leave-one-out), and a qualitative review of five development cases (e.g. UNG 2009, taper 2013, 2013 India gold Layer 1, 2016 WTI contango, a 2008 bond case). Report `reports/explain/explain_dev_report_v2.md`.

### T18.5 Freeze and MI-11

Appendix "Explainability rules" in `config/pre_registration.md` (template hash, tag rule, analogue library construction) → hash `D-P18-PREREG-EXPL`; `records/acceptance/MI-11_lockbox_request.md` summarising Parts A v2, B, the appendix, the contamination statement and both lockboxes; P19 set to `BLOCKED_ON_USER`.

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/explain/{reasons,tags,analogues,narratives}.py`, `templates.yaml` | Code |
| `reports/explain/explain_dev_report_v2.md` | Validation |
| Updated `config/pre_registration.md` + hash; `records/acceptance/MI-11_lockbox_request.md` | Freeze and request |
| Tests: tag rule, template rendering, banned words, analogue point-in-time; acceptance test | Passing |

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-18.1 | Reason codes for every development prediction (scorecard and challenger) |
| AC-18.2 | Tags and analogues produced; point-in-time analogue test passes |
| AC-18.3 | Waterfall narratives render for every Indian gold/silver ETF-day with a complete waterfall |
| AC-18.4 | Development validation report with agreement rates, baselines and the qualitative review |
| AC-18.5 | Appendix frozen and hashed; MI-11 requested; P19 BLOCKED_ON_USER |

## 8. Verification checklist

- [ ] Read ten random reason sets aloud: understandable without technical knowledge?
- [ ] Confirm catalogue labels used are those approved in MI-08.

## 9. Risks

| Item | Handling |
|---|---|
| One family dominates tags | Report; do not change frozen rules |
| Few development incidents | Low power stated; lockbox is the real test |

## 10. Walkthrough requirements

Tag distribution; agreement results; examples; hashes; MI-11 request date; **better alternatives considered**.

## 11. Handoff

After MI-11, P19 runs the frozen pipeline on both lockboxes; P21 can build outputs on development data meanwhile.
