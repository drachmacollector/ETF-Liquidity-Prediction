# P22: Final Validation, Technical Report, Two-Page Summary and Senior-Management Deck

| Field | Value |
|---|---|
| Phase ID | P22 |
| Depends on | P19, P20, P21 |
| Unlocks | Project closure (or the next research cycle) |
| Estimated effort | 4–6 days |
| Manual interventions | **MI-12** Part C (final review and sign-off) |
| Canonical references | All documents; archived P17 (reproducibility, traceability, consistency audits reused); [Requirements traceability](../../stakeholder/Requirements_Traceability.md) |
| Requirements served | R03, R11, R17, B04; audits every requirement |

> **Scope changed on 23 December 2026 by the user (D-078).** No management deck, no speaker notes, no presentation material now: the second presentation is weeks to months away and the project may still change. The deck is postponed, not dropped; it is made when the user asks. AC-22.3 is judged on the two-page summary and the report. How summary and report are made: D-079. The trading backtests named below were replaced by the value study of P20 (D-068, D-070).

## 1. Purpose

Prove the project is complete, correct, reproducible and honestly reported, and package it for its audiences: the Mirae ETF product, sales and risk teams (two-page summary), Mirae senior management (a short deck with the action statement and the evidence), technical reviewers (full report), and future maintainers (project state).

## 2. Scope

**In scope:** clean-environment rebuild and reproduction of headline numbers; full tests and static checks; traceability of every number; documentation-vs-code audit; **requirements audit** (every R/P/B row DELIVERED, CHANGED with a decision, or NOT DELIVERED with a reason); threats to validity; final deliverables; readiness checklist; release tag.

**Out of scope:** new analyses (future work).

## 3. Prerequisites

- [ ] P19, P20, P21 VERIFIED.

## 4. Implementation specification

### T22.1 Reproducibility and tests

As archived P17 T17.1–T17.2: fresh clone and environment; raw-file checksums; `esw rebuild --all`; `--reproduce` modes of the lockbox and trading runs; identical curated/derived hashes and headline metrics; `pytest -q`, `ruff check`, `ruff format --check`; coverage report.

### T22.2 Traceability and consistency

Every number, table and figure in the report, summary and deck traces to a run ID and script (`reports/final/traceability.csv`; 20-number audit). Settings equal the specification and pre-registration; feature dictionary equals the registry; every decision reflected in the documents.

### T22.3 Final deliverables (R11, B04)

| Deliverable | Audience | Content |
|---|---|---|
| `reports/final/Technical_Report.md` (+ PDF) | Technical reviewers | Problem; price chain; data; definitions; methods; baselines; results (US and India lockboxes; trading); explanations; where it works; robustness; limitations; future work; appendices |
| `reports/final/Summary_2page.md` (+ PDF) | Mirae ETF product, sales, risk | The problem in their words; what was built; the action statement ("when the system flagged X, a holder/buyer/desk earned or saved Y on average, out of sample, after costs"); Oct 2025 and Feb 2026 replays; what a desk sees each morning; limitations; what internal data would add |
| `reports/final/Management_Deck` (HTML/PDF, ~10 slides) | Mirae senior management | One problem, one number, one picture per slide; evidence with intervals; risks; next steps |
| `reports/final/{model_card,data_card}.md` | Anyone using models or data | Intended use, limits, data terms |
| `docs/operations/USER_GUIDE.md` | Non-technical users | Reading the brief, signals, waterfall and dashboard |
| `records/PROJECT_STATE.md` | Future maintainers | State, how to resume, backlog |

### T22.4 Requirements audit

Update `docs/stakeholder/Requirements_Traceability.md` §4 with the status of every row and evidence links.

### T22.5 Readiness checklist and release

`records/acceptance/P22_readiness_checklist.md` (reproducibility, tests, traceability, consistency, hypotheses, negative results stated as prominently as positive, operations, language, data terms, secrets scan, records, user sign-off); tag `v2.0-research-complete` per D-003.

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-22.1 | Clean rebuild reproduces hashes and headline metrics |
| AC-22.2 | Technical report complete; traceability file covers every table and figure; 20-number audit passes |
| AC-22.3 | Two-page summary and management deck complete; every claim backed by the report |
| AC-22.4 | Requirements audit complete: every row has a final status with evidence |
| AC-22.5 | Readiness checklist complete; MI-12 sign-off recorded |

## 8. Verification checklist

- [ ] Read the summary and deck as the Head of ETF Products would: is the action statement clear and supported?
- [ ] Re-run `esw daily` for the latest date.
- [ ] Confirm STATUS shows every phase VERIFIED.

## 9. Risks

| Item | Handling |
|---|---|
| Reproduction differs | Find and fix non-determinism; document |
| Pressure to present only positives | Negative results in the summary and deck with equal prominence |

## 10. Walkthrough requirements

The final walkthrough summarises the whole project, verdicts, deliverables, how to resume and the prioritised future-work list.
