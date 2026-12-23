# P21: Daily Brief, Signal Sheet, Dashboard and Forward Log

| Field | Value |
|---|---|
| Phase ID | P21 |
| Depends on | P18 (build with development outputs); evidence views need P19 and P20 |
| Unlocks | P22 |
| Estimated effort | 5–7 days |
| Manual interventions | **MI-12** Part A (wording and signal-vocabulary review; branding) and optional hosting |
| Canonical references | System Specification v2.0 §4.20–§4.21, §10; archived P16 (pipeline, monitors, tests reused) |
| Requirements served | R05, R10, R11, R18, P08, B01, B03 |

> **As built (D-075, 23 December 2026):** India only, Mirae's two funds on top; no US brief, no separate `forward_log.csv`, no replay page (every page can be shown for any evening since 2024). Results: [acceptance](../../../records/acceptance/P21_acceptance.md), [walkthrough](../../../records/walkthroughs/P21_walkthrough.md).

## 1. Purpose

Deliver the system as Mirae's teams would use it each morning: a daily pipeline that scores every core ETF, a brief and a signal sheet, and a dashboard with a Mirae gold/silver page, a US commodity page, the pitched risk screen, the gap-waterfall explainer, the basis monitor and the signals with their track records; plus a forward log that proves, with commit timestamps, that signals preceded outcomes.

## 2. Scope

**In scope:** production models (frozen configurations, all data to `DATA_CUTOFF`); `esw daily`; brief and signal-sheet templates; dashboard; forward log of model signals; runbook; tests.

**Out of scope:** intraday data, automated order routing, client-facing distribution (needs Mirae compliance review).

## 3. Prerequisites

- [ ] P18 VERIFIED (P19, P20 VERIFIED before evidence views are final).

## 4. Implementation specification

### T21.1 Daily pipeline

`esw daily --market US|IN|all --asof YYYY-MM-DD`: refresh recent raw data (adapters P04–P06, P12), rebuild incrementally, compute pricing, waterfall, basis, features, predictions per target and horizon, explanations, signals, monitors; write `outputs/predictions/`, `outputs/signals/`, briefs; data-freshness banner when inputs are missing. Historical mode renders from stored point-in-time predictions (P19).

### T21.2 Brief and signal sheet (R10)

`brief_<market>_<asof>.{html,md}`: header and disclaimer; summary strip; **Mirae box** (every Mirae ETF: level, premium, waterfall, signal); signals table (state, ETF, expected net bps with interval, horizon, track record, reasons, risks); breakdown watchlist (per-horizon probabilities and levels); waterfall panel (India gold/silver); basis panel (MCX, COMEX, NYMEX); regulatory monitors; structural-premium monitor (Indian international ETFs); data notes. `signals_<market>_<asof>.csv` for desks.

### T21.3 Dashboard (R11, R18, P08)

Views: Watchlist; **ETF risk screen** (pitch slide 14: probability gauge per horizon, 60-day premium vs band, top reasons, closest incident; plus waterfall, basis and signal); Waterfall explorer; Basis monitor (term structure, carry spread vs T-bill); Signals and track record (development and lockbox records labelled); Opportunity heat map (same-metal Indian ETFs and FoF route); Incident replay; Model evidence (verdicts, H-WHERE, business value); **Mirae page** (gold, silver, international ETFs vs peers); **US commodity page** (for Mirae's global business). Plotly; colour-blind-safe; projector-readable; disclaimer on every view.

### T21.4 Forward log (B01)

Daily model signals and probabilities appended to `outputs/forward_log/forward_log.csv` and committed (continuing the P13 monitor log); `esw report forward` scorecard once ≥ 20 trading days of outcomes exist; no claims beyond the days available.

### T21.5 Language and compliance

Banned-word scan (§4.21) over templates and rendered outputs; signals always shown with track record, horizon and risks; "internal research" disclaimer; MI-12 wording review.

### T21.6 Distributor explainer (R05, B03)

An interactive page that walks a non-specialist through the price chain for a chosen date and window ("global gold fell X%, Indian gold ETF Y%: here is why"), using the waterfall attribution, readable without the rest of the dashboard.

### T21.7 Runbook

`docs/operations/RUNBOOK.md`: running the pipeline, reading the brief and signal sheet, source failures, regenerating historical briefs, updating production models (frozen configuration only).

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/brief/`, templates; `app/streamlit_app.py` (+ `app/components/`) | Brief and dashboard |
| `outputs/samples/` (tracked): briefs and signal sheets for US 2020-04-20, India 2025-10-08, India 2026-01-30 and the latest date | Samples |
| `outputs/forward_log/forward_log.csv` | Forward log |
| `docs/operations/RUNBOOK.md` | Runbook |
| Tests: snapshot, banned words, Streamlit smoke (all views), offline daily-pipeline integration, timing | Passing |

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-21.1 | `esw daily --market all --asof <latest>` runs end to end in < 15 minutes (or the bottleneck is documented) |
| AC-21.2 | Brief and signal sheet render with signals, track records, reasons, waterfall and basis panels |
| AC-21.3 | Dashboard views load (smoke test), incl. risk screen, Mirae page and US commodity page |
| AC-21.4 | Forward log of model signals running and committed; forward scorecard command works |
| AC-21.5 | Banned-word scan passes; disclaimer on every brief, sheet and view; MI-12 Part A done or declined |
| AC-21.6 | Distributor explainer works for any date and window with a complete waterfall |

## 8. Verification checklist

- [ ] Open the India 2025-10-08 brief: only information available that morning (compare with the replay).
- [ ] Click through every dashboard view.
- [ ] Read one signal card aloud as the Head of ETF Products would: is the action and its risk clear?

## 9. Risks

| Item | Handling |
|---|---|
| Source failures on the day | Brief renders with banners |
| Signals read as client advice | Internal-only labelling; compliance review before any external use |

## 10. Walkthrough requirements

Model IDs and hashes; pipeline timing; screenshots (`reports/figures/dashboard/`); MI-12 feedback; **better alternatives considered**.

## 11. Handoff

P22 includes the samples, dashboard and forward-log evidence in the final report and deck.
