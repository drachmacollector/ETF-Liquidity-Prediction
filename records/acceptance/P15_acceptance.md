# P15 Acceptance Report — Features v2 and First Evidence

| Field | Value |
|---|---|
| Phase | P15 |
| Prepared / verified | Claude Code, 2026-12-22 |
| Overall result | **PASS** |

## 1. Tests

Same run as P13 (`P13_acceptance.md` §1).

## 2. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-15.1 | Macro signals registered and tested | PASS | 11 signals, filled on more than 85% of days since 2010 |
| AC-15.2 | Basis signals, linked to every core fund with a futures market | PASS | 10 signals; filled on more than 80% of days for every linked US fund |
| AC-15.3 | Positioning and Indian drivers; festival, wedding and Budget dates with sources | PASS | `reports/data/india_calendar_sources.md`; positions appear on their Friday release, not on the Tuesday they describe |
| AC-15.4 | Leak, import, rebuild and registry tests | PASS | See below |
| AC-15.5 | Evidence report on development data | PASS (first version) | `reports/features/feature_evidence.md`; refreshed in P17 |

## 3. A leak found and fixed

The new test changes everything published after a decision time and rebuilds the tables. It showed that oil and gas rows used spot prices up to ten days before the US energy agency publishes them. The rows now carry the real publication time of their inputs. No earlier result used these signals.

## 4. Shared signals filled on less than 80% of days (AC-10.4)

`f11_mispr_z`, `f11_carry_spr`, `f11_carry_spr_z`, `f11_slope`, `f11_backw_run`, `f13_cot_mm_net_z`, `f13_cot_mm_net_chg`: empty by design for shares, bonds and commodities without a futures market in our data. For the funds they are meant for, coverage is above 80% (test `test_ac_15_2_basis_reaches_every_mapped_fund`).

## 5. Checklist

| Check | Result |
|---|---|
| Two features by hand | MCX gold carry spread as a test; volatility signal compared with its series in the unit tests |
| CFTC features use the release time | Test on May 2018 |
