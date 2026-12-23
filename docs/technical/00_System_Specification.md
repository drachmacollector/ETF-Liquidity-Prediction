# ETF Arbitrage-Stress Early Warning System
## Technical Document 00: System Specification (canonical definitions, architecture, data contracts, conventions)

| Field | Value |
|---|---|
| Document ID | TS-00 |
| Version | 2.1 (22 Dec 2026, D-047); 2.0 (17 Dec 2026: revised direction, D-027–D-034: §2, §4.14, §4.15–§4.23, §5, §6, §7, §8–§10, §12, §13). Earlier: 1.2 (D-010), 1.1 (D-005, D-008) |
| As-of | 17 December 2026 |
| Status | Active. **Canonical**: where a phase document and this document disagree on a definition, this document wins until a logged decision changes it. |
| Read with | [Research Document](../research/ETF_Stress_Research_Document.md) (why), [phase documents](phases/) (what to build, in order), [process](../process/Documentation_Logging_and_Phase_Gates.md) (how progress is recorded and verified) |

---

## 1. Purpose and precedence

This document fixes everything that more than one phase depends on: the system's architecture, the exact mathematical definitions of premium, dislocation, episode and target, the parameters and their defaults, the data model and point-in-time rules, the repository layout, the tooling and the coding conventions.

**Precedence (highest first):**

1. A logged decision in [`records/DECISIONS.md`](../../records/DECISIONS.md) that explicitly amends a section of this document.
2. The frozen pre-registration (`config/pre_registration.md`; Part A v1 written in P11 and superseded by D-031; Part A v2 written in P16) for anything it covers, once frozen.
3. This document.
4. The phase documents.
5. The Research Document (for facts and rationale, not for build rules).

An executing agent that finds a contradiction must not silently pick one: it records an issue in `records/ISSUES.md`, applies the higher-precedence rule, and notes it in the phase walkthrough.

---

## 2. System overview

### 2.1 Pipeline (v2.0)

```
 SOURCES                              STORAGE                           ANALYTICS                                  OUTPUTS
 US ETF prices, NAV, shares ─┐
 India bhavcopy, AMFI NAV   ─┤                                    ┌─► Pricing (P08): premium, band, z, Layer 1, locks
 MCX/IBJA spot              ─┤   raw → staged → curated (PIT)     ├─► Waterfall + fair NAV (P13, §4.15)            ─┐ deterministic
 MCX/COMEX/NYMEX futures    ─┼─► (known_at on every row)  ────────┼─► Basis, fair value, implied rate (P13, §4.16) ─┤ monitors
 Rates (T-bill, MIBOR, SOFR)─┤                                    │                                                 │
 Macro, FX, vol, CFTC COT   ─┤                                    ├─► Labels/targets (P09, P14; isolated):          │
 Events, capacity, duty,    ─┘                                    │     breakdown h1/h3/h5, reversion, Layer-1,     │
 costs, contract specs (reference tables)                         │     basis, trade outcomes                       │
                                                                  └─► Features (P10, P15; PIT only)                 │
                                                                            │                                       │
                                        Evaluation + trading backtest harness, baselines, pre-registration (P11, P16)
                                                                            ▼
                                        Models (P17): scorecard primary, GBM challenger, per target × horizon
                                                                            ▼
                                        Explanations (P18): reason codes, tags, analogues, waterfall narratives
                                                                            ▼
                                        Lockbox US 2020+ / India 2024+ (P19) → trading P&L and business value (P20)
                                                                            ▼
                                        Daily brief, signal sheet, dashboard, forward log (P21) → final report and deck (P22)
```

### 2.2 Components and their single responsibility

| Component | Python package path | Responsibility | Phase |
|---|---|---|---|
| Config | `esw.config` | Load `config/settings.yaml` + `.env`; typed settings object | P00 |
| Logging and run tracking | `esw.runlog` | Logger setup, run folders, registry, manifests | P00 |
| Reference data | `esw.reference` | Load/validate hand-built tables in `reference/` | P02, P03 |
| Ingestion | `esw.ingest.{us_prices, us_issuers, india_bhav, india_amfi, india_spot, market}` | Download → raw file + manifest → parse → staged Parquet | P04–P06 |
| Curation | `esw.curate` | Clean, reconcile, calendar-align, point-in-time stamping, quality checks | P07 |
| Pricing | `esw.pricing` | Premium, Layer 1, total gap, empirical band, lock classification, timing diagnostics | P08 |
| Labels | `esw.labels` | Dislocation days, episodes, targets, secondary labels. **Must not be imported by `esw.features`.** | P09 |
| Features | `esw.features` | Stress-signal features, point-in-time | P10 |
| Evaluation | `esw.evaluation` | Splits, metrics, bootstrap, baselines, event-level scoring | P11 |
| Models | `esw.models` | Training, tuning, calibration, prediction (scorecard and challenger) | P17 |
| Explain | `esw.explain` | Reason codes, SHAP, family aggregation, root-cause tags, analogue finder | P18 |
| Reporting | `esw.reporting` | Figures, tables, replays, business-value metrics, report assets | P19, P20, P22 |
| Brief and app | `esw.brief`, `app/streamlit_app.py` | Daily brief, signal sheet, dashboard | P21 |
| CLI | `esw.cli` | `python -m esw <command>` entry point for every stage | P00 onwards |
| Waterfall (v2.0) | `esw.waterfall` | Gap waterfall levels, period attribution, fair-NAV roll-forward (§4.15) | P13 |
| Basis (v2.0) | `esw.basis` | Near/next contract selection, fair value, mispricing, implied rate, term slope (§4.16) | P13 |
| Trading (v2.0) | `esw.trading` | Trade definitions, cost model, trade-outcome labels, backtests, capacity (§4.19) | P14, P16, P20 |
| Signals (v2.0) | `esw.signals` | Signal states and track records (§4.21) | P17, P21 |

---

## 3. Repository layout

The code lives in this repository, next to the documentation. Paths are relative to the repository root.

```
Mirae/
├─ CLAUDE.md                        # operating instructions for Claude Code sessions (auto-loaded)
├─ README.md                        # human entry point
├─ pyproject.toml                   # package + tool config (created in P00)
├─ .env.example                     # names of secrets, no values (P00)
├─ .gitignore
├─ config/
│  ├─ settings.yaml                 # paths, parameters (defaults from §4.13), source settings
│  ├─ pre_registration.md           # Part A v2 in P16, frozen before P19 (MI-11)
│  └─ model_configs/                # one YAML per model variant
├─ reference/                       # hand-built, versioned CSV tables (tracked in git)
│  ├─ instruments_us.csv  instruments_in.csv  symbol_history.csv
│  ├─ incidents.csv  operational_events.csv  capacity_us.csv
│  ├─ corporate_actions_manual.csv  duty_india.csv  band_regimes_india.csv
│  ├─ nav_clock.csv  series_catalogue.csv  source_registry.csv
│  └─ README.md                     # column dictionary for every table
├─ src/esw/                         # the package (see §2.2)
├─ app/streamlit_app.py
├─ tests/
│  ├─ unit/  integration/  acceptance/   # acceptance/test_pXX_acceptance.py per phase
│  └─ fixtures/                     # small golden files (tracked)
├─ data/                            # gitignored except manifests
│  ├─ raw/<source>/<yyyy>/...       # immutable downloads
│  ├─ manual_drop/<source>/         # files the user downloads by hand (MI guides)
│  ├─ staged/<source>/*.parquet     # parsed, source-shaped
│  ├─ curated/*.parquet             # validated, canonical (§6)
│  ├─ derived/{pricing,labels,features}/*.parquet
│  └─ manifests/                    # TRACKED: ingest_log.jsonl, file manifests, coverage reports
├─ runs/                            # one folder per experiment; registry.csv TRACKED; heavy files gitignored
├─ models/production/               # production model files (gitignored; hashes recorded in run folders)
├─ outputs/                         # predictions, briefs, forward log (gitignored except outputs/samples/)
├─ reports/                         # figures and final report (tracked)
├─ logs/                            # runtime logs (gitignored)
├─ docs/                            # this documentation set (docs/operations/ is added in P21–P22)
├─ records/                         # status, logs, walkthroughs, acceptance reports (tracked)
└─ archive/                         # superseded documents
```

**Naming conventions.** Files: `snake_case`. Instrument identifier: `instrument_id` = `"{market}:{primary_key}"`, where `market ∈ {US, IN}` and `primary_key` is the ISIN for India and the US ticker at inception for the US (US ISINs are used as attributes; US tickers rarely change for this universe, and changes go to `symbol_history.csv`). Example: `US:GLD`, `IN:INF769K01KG6`.

---

## 4. Canonical definitions

All quantities are per instrument `i` and trading day `t` on the instrument's **listing market calendar**. Basis points (bps) are used for gaps: 1 bp = 0.01%.

### 4.1 Calendars and decision time

- `cal(m)`: the trading calendar of market `m`. US: NYSE calendar (`exchange_calendars` code `XNYS`), cross-checked against days with price data. India: NSE trading days **derived from bhavcopy file presence**, cross-checked against NSE holiday lists; special sessions (e.g., Sunday 1 Feb 2026, Muhurat sessions) are trading days with `session_type = special`.
- `t+k`: the k-th trading day after `t` on `cal(m)`.
- **Decision time** `τ(t)`: the moment the forecast for the window `[t+1, t+H]` is made. US: **08:00 America/New_York on t+1**. India: **08:00 Asia/Kolkata on t+1**. Every input used by a feature for day `t` must have `known_at ≤ τ(t)`.

### 4.2 Prices and NAV

- `P(i,t)`: official closing price, **unadjusted** for dividends; adjusted only for splits/consolidations so that it is on the same unit basis as `NAV(i,t)` (§6.5). US: primary-listing official close. India: NSE close (assumed last-30-minute VWAP, OQ-02); BSE fallback only where NSE is missing and flagged.
- `NAV(i,t)`: official NAV per unit for date `t` as published by the issuer (US) or AMFI (India), on the same split basis.
- `O, H, L, V, TV, N`: open, high, low, volume (units), traded value (currency), number of trades (India only).
- `SO(i,t)`: shares/units outstanding (US issuers; India unavailable).

### 4.3 Premium (Layer 2)

```
prem(i,t) = 10,000 × ( P(i,t) / NAV(i,t) − 1 )        [bps; positive = premium]
```

Rows with missing `P` or `NAV`, zero/negative values, or `lock_class ∈ {confirmed_locked}` (§4.11) are kept but flagged; they are excluded from label construction as described in §4.6.

### 4.4 Layer 1 and total gap (commodity ETFs; India primarily)

```
parity(t)   = G(t) × FX(t) × (1 + duty(t))                 # import parity in local currency per unit of metal
LP(t)       = 10,000 × ( D(t) / parity(t) − 1 )            # Layer 1, bps
LP_NAV(i,t) = NP(i,t)                   if NAV basis(i,t) = import_parity     (India gold/silver before 2026-04-01; NP = notional
                                                                                delivery premium, estimated in P08 from NAV vs parity)
            = LP(t)                     if NAV basis(i,t) = domestic_spot      (India gold/silver from 2026-04-01)
TG(i,t)     = 10,000 × ( (1 + prem/1e4) × (1 + LP_NAV/1e4) − 1 )   # total investor gap vs global parity, bps
```

`G`: global metal price (USD per unit; source per §6.4); `FX`: USD/INR; `duty`: total effective import duty from `reference/duty_india.csv` (per-unit duties before 17 Jan 2012 are added in rupees, D-047); `D`: domestic spot at the ETF close (D-047). `LP` is computed only for dates where all inputs exist and the duty row is `verified = true`; otherwise it is null with a reason code. The NAV basis per instrument and date comes from `reference/nav_clock.csv`.

### 4.5 Robust baseline and scale

For each instrument, using only **eligible history** (rows with valid `prem`, not `confirmed_locked`, not inside a frozen episode window as defined in §4.6):

```
b(i,t)  = median of prem over the last BASE_WIN eligible days strictly before t     (requires ≥ BASE_MIN obs)
s(i,t)  = max( SCALE_FLOOR_BPS , 1.4826 × MAD of prem over the last SCALE_WIN eligible days strictly before t )
                                                                                    (requires ≥ SCALE_MIN obs)
dev(i,t) = prem(i,t) − b(i,t)          z(i,t) = dev(i,t) / s(i,t)
```

The baseline and scale use data strictly before `t`, so `z(i,t)` is a legitimate feature at decision time `τ(t)` (the label module computes the same quantities independently).

### 4.6 Dislocation day, episode, structural absorption

```
thr(i,t) = max( ABS_FLOOR_BPS , K_MULT × s(i,t) )
DD(i,t)  = 1  if |dev(i,t)| ≥ thr(i,t)  and the row is valid and not confirmed_locked
         = 0  otherwise
```

- **Episode:** a maximal run of `DD = 1` days in which any gap of `DD = 0` days is at most `GAP_BRIDGE` long, containing at least `PERSIST_MIN` days with `DD = 1`, all with the same sign of `dev`. A sign flip ends the run.
- **Onset** `on(e)`: first `DD = 1` day of episode `e`. **End** `end(e)`: last `DD = 1` day. **Direction**: `PREMIUM` or `DISCOUNT`. **Peak**: max `|dev|` within the episode.
- **Baseline freeze:** from an episode's onset, `b` and `s` are frozen at their values on `on(e)` (computed from pre-onset data) for up to `FREEZE_MAX` trading days. If the episode is still running after `FREEZE_MAX` days, the episode is marked `structural = true`, the freeze is released and the baseline resumes rolling over all valid rows (the persistent level is absorbed as the new normal). An absorbed episode ends when `DD` returns to 0 under the rolling baseline.
- `in_episode(i,t) = 1` for `on(e) ≤ t ≤ end(e)` for any episode `e` (known only in hindsight; used only by labels and evaluation).
- **Timing-suspect flag** (robustness, not used for training): see §4.10.

### 4.7 Primary target

```
eligible(i,t) = 1  if  s(i,t) is defined (≥ SCALE_MIN obs)
                   and t is not inside any episode (on(e) ≤ t ≤ end(e))
                   and t is not within COOLDOWN trading days after any episode end
                   and P(i,t), NAV(i,t) valid
y(i,t)        = 1  if eligible and some episode has onset in [t+1, t+H]   (H = HORIZON)
              = 0  if eligible and no onset in [t+1, t+H] and the window [t+1, t+H+PERSIST_MIN+GAP_BRIDGE] is fully observed
              = null otherwise (not used for training or evaluation)
```

Horizon variants `y_h1`, `y_h3` (H = 1, 3) are produced for sensitivity reporting only. The model is trained on `y` (H = 5).

**Label lookahead and embargo.** A label at `t` can depend on data up to `t + H + PERSIST_MIN + GAP_BRIDGE`. The embargo between training and test periods is therefore `EMBARGO = H + PERSIST_MIN + GAP_BRIDGE + 1 = 10` trading days (§9).

### 4.8 Secondary labels (evaluation only)

| Label | Definition | Market |
|---|---|---|
| `sec_trigger` | First day on which `|prem| > SEC_ABS_BPS` has held for more than `SEC_RUN − 1` consecutive trading days (i.e., the 8th consecutive day) | US and India |
| `sebi_trigger` | First day on which `prem < −SEBI_ABS_BPS` has held for `SEBI_RUN` consecutive trading days | India (also computed for the US as an analogue) |
| `noquote_trigger` | Third consecutive day with no trades (bhavcopy volume = 0 or missing while listed) | India |
| `op_event` | Effective date of an operational event (creation suspension, subscription halt for FoFs or ETFs, trading halt, capacity exhaustion) from `reference/operational_events.csv` | Both |

For each, the evaluation reports whether a WATCH/HIGH alert was issued in the `LEAD_WINDOW` trading days before the trigger and the lead time.

### 4.9 Empirical no-arbitrage band

Per instrument and day, from eligible calm history (rows with `in_episode = 0` known up to `t−1`, last `SCALE_WIN` days):

```
band_lo(i,t), band_hi(i,t) = 2.5th and 97.5th percentiles of prem
band_width(i,t)            = band_hi − band_lo
excess(i,t)                = prem − band_hi  if prem > band_hi ;  prem − band_lo  if prem < band_lo ;  0 otherwise
```

The bottom-up arbitrage cost (spread estimate + documented creation fee) is computed in P08 only as a cross-check.

### 4.10 Timing diagnostics

- `ret_px(i,t) = P(i,t)/P(i,t−1) − 1`; `ret_nav(i,t) = NAV(i,t)/NAV(i,t−1) − 1`; `div(i,t) = ret_px − ret_nav` (bps).
- **Forward-NAV gap** (label module only, uses future data): `fprem(i,t) = 10,000 × (P(i,t)/NAV(i,t+1) − 1)`.
- An episode is `timing_suspect = true` if, for at least half of its `DD` days, `|fprem − b| < thr` (the dislocation disappears when compared with the next NAV). Timing-suspect episodes stay in the primary label (pre-registered) and are reported separately; the sensitivity analysis also re-runs evaluation with them removed.

### 4.11 Lock classification (India)

`lock_class(i,t) ∈ {confirmed_locked, near_band, unconstrained, unknown}`, computed in P08 from `reference/band_regimes_india.csv`:

- Determine the band reference price and band percentages in force for that instrument, exchange and date. If the regime row is missing or unverified: `unknown`.
- `confirmed_locked`: close within 0.25% of the band limit **and** (high = low = close, or the exchange's circuit indicator if available).
- `near_band`: close within 1% of the band limit, not confirmed.
- `unconstrained`: otherwise.

US rows are `unconstrained` (no daily bands). Headline metrics exclude `confirmed_locked` rows; `near_band` and `unknown` are included and reported separately.

### 4.12 Risk levels (output mapping)

> v2.0: probabilities and thresholds are per horizon (§4.20); signal states are in §4.21.

| Level | Rule |
|---|---|
| `INSUFFICIENT_DATA` | Instrument not eligible for scoring (history too short, missing data) |
| `ACTIVE` | Instrument currently has `DD = 1` for at least `PERSIST_MIN` of the last `PERSIST_MIN + GAP_BRIDGE` days (a real-time, backward-looking version of "in episode"; no future data) |
| `HIGH` | `p ≥ THR_HIGH` |
| `WATCH` | `THR_WATCH ≤ p < THR_HIGH` |
| `NORMAL` | otherwise |

`p` is the calibrated probability from the production model. `THR_WATCH` and `THR_HIGH` (per horizon from v2.0, §4.20) are chosen in P17 on development-period out-of-fold predictions to satisfy the alert budget (§4.13), recorded in the pre-registration, and never changed after the lockbox is opened.

Independently of the level, every output also shows the **absolute premium** with a descriptive band: `|prem| < 100 bps` "close to NAV", `100–300` "noticeable", `300–1,000` "large", `> 1,000` "extreme" (descriptive only; not a model output).

### 4.13 Parameters and defaults

These defaults go into `config/settings.yaml` in P00. Values marked **frozen at P11** cannot change after the pre-registration is signed (MI-11 requires sign-off). From v2.0 they are re-frozen, together with §4.23, in Part A v2 (P16).

| Parameter | Default | Meaning | Frozen at P11 |
|---|---|---|---|
| `ABS_FLOOR_BPS` | 200 | Absolute floor of the dislocation threshold | Yes |
| `K_MULT` | 3.0 | Multiple of robust scale | Yes |
| `PERSIST_MIN` | 3 | Minimum `DD` days in an episode | Yes |
| `GAP_BRIDGE` | 1 | Max consecutive non-DD days bridged inside an episode | Yes |
| `HORIZON` | 5 | Primary forecast horizon (trading days) | Yes |
| `BASE_WIN`, `BASE_MIN` | 60, 40 | Baseline window and minimum observations | Yes |
| `SCALE_WIN`, `SCALE_MIN` | 250, 120 | Scale window and minimum observations | Yes |
| `SCALE_FLOOR_BPS` | 5 | Floor on robust scale (avoids division by ~0) | Yes |
| `FREEZE_MAX` | 60 | Max baseline-freeze length before structural absorption | Yes |
| `COOLDOWN` | 5 | Days after an episode end that are ineligible | Yes |
| `EMBARGO` | 10 | Trading-day embargo between train and test | Yes |
| `SEC_ABS_BPS`, `SEC_RUN` | 200, 8 | SEC-style secondary label | Yes |
| `SEBI_ABS_BPS`, `SEBI_RUN` | 100, 7 | SEBI-style secondary label | Yes |
| `LEAD_WINDOW` | 5 | Window for counting an alert as a warning of a trigger/onset | Yes |
| `DEV_END` | 2019-12-31 | Last date of the development period (US); India: `INDIA_DEV_END` (§4.23) | Yes |
| `LOCKBOX_START` | 2020-01-01 | First date of the US lockbox | Yes |
| `DATA_CUTOFF` | set in P07 (latest complete date) | Last date in the frozen evaluation dataset | Yes |
| `ALERT_BUDGET_HIGH` | ≤ 1 HIGH alert per eligible ETF-quarter outside episodes (dev OOF) | Constraint for `THR_HIGH` | Yes |
| `ALERT_BUDGET_WATCH` | ≤ 1 WATCH-or-higher alert per eligible ETF-month outside episodes | Constraint for `THR_WATCH` | Yes |
| `THR_WATCH`, `THR_HIGH` | set in P17 (per horizon) | Probability thresholds | Yes (set before lockbox) |
| `SEED` | 20261117 | Global random seed | No |
| `BOOT_BLOCK` | calendar month | Block for bootstrap resampling | Yes |
| `BOOT_N` | 2,000 | Bootstrap replicates | Yes |

**Sensitivity grid (P19):** `ABS_FLOOR_BPS ∈ {100, 200, 300}`, `K_MULT ∈ {2.5, 3, 4}`, `PERSIST_MIN ∈ {2, 3, 5}`, `HORIZON ∈ {1, 3, 5}`.

### 4.14 Mechanism families and root-cause tags

| Family code | Tag shown to users | Feature families (P10) |
|---|---|---|
| `GAP` | "Gap building" | F1 gap state & persistence |
| `CRE` | `CREATION_CONSTRAINT` | F2 creation/flow, F3 capacity |
| `STL` | `STALE_NAV` | F5 NAV staleness & timing |
| `UND` | `UNDERLYING_SQUEEZE` | F6 underlying stress, F6b Layer 1 |
| `LIQ` | `LIQUIDITY_DRAIN` | F4 liquidity |
| `DEM` | `DEMAND_SURGE` | F7 demand pressure |
| `MKT` | `MARKET_WIDE_STRESS` | F8 market-wide |
| `CAL` | (context only, never the headline tag) | F9 calendar |
| `CTX` | (never a tag) | F10 static/context |

The rule for choosing the tag from SHAP values (or scorecard points) is defined in P18.


**v2.0 families** (P15): `BAS` basis and carry (F11: mispricing z, carry spread, slope, backwardation run, MCX–COMEX gap, days to expiry) → tag `UNDERLYING_SQUEEZE` (backwardation) or `FUNDING_STRAIN` (carry spread); `MAC` macro (F12: real yields, breakevens, policy and funding rates, dollar, GVZ/OVX, gold/silver and copper/gold ratios) → tag `MACRO_DRIVEN`; `POS` positioning and flows (F13: CFTC managed-money net position and its change, ETF flow aggregates) → tag `DEMAND_SURGE`. Tags remain descriptive; the tag rule is defined in P18.

### 4.15 Gap waterfall and fair NAV (v2.0)

**4.15.1 Links (India gold/silver ETF i, day t).** All in local currency per quote unit unless stated; bps are relative to the previous link.

| Link | Symbol | Definition / source |
|---|---|---|
| Global price | `G(t)` | Previous US close of the COMEX front future (as in §4.4); gold alternative: GLD NAV-implied LBMA price |
| FX | `FX(t)` | Previous USD/INR (yfinance London close; FRED DEXINUS as cross-check) |
| Duty | `duty(t)` | `reference/duty_india.csv`, verified rows only |
| Import parity | `parity(t)` | §4.4 |
| Domestic spot (MCX) | `D(t)` | MCX polled spot interpolated to 15:15 IST; IBJA at MCX's level where MCX is frozen or missing (D-047) |
| Street spot (IBJA) | `D_s(t)` | IBJA PM rate where available |
| Near future (MCX) | `F1(t)` | Settlement of the near MCX contract (§4.16) |
| NAV | `NAV(i,t)` | AMFI |
| ETF close | `P(i,t)` | NSE |

Waterfall terms (bps): `wf_parity_to_spot = LP(t)` (§4.4); `wf_street_vs_mcx = 1e4·(D_s/D − 1)`; `wf_spot_to_future = 1e4·(F1/D − 1)`; `wf_spot_to_nav(i,t) = 1e4·(NAV/(k(i,t)·D) − 1)` where `k(i,t)` is metal per unit (below); `wf_nav_to_price = prem(i,t)` (§4.3); total `wf_total(i,t) = 1e4·(P/(k·parity) − 1)`. The terms multiply (as gross returns) to the total; the residual must be < 1 bp when all links exist.

`k(i,t)` (grams per unit) is estimated as the median of `NAV/D` over the 20 days before t within a period whose NAV basis is domestic spot (from 2026-04-01), carried backwards by the fund's expense accrual; before a scheme has such a period, `k` comes from the scheme document if available, else `wf_spot_to_nav` and `wf_total` are null with reason `k_unknown` (OQ-10 extended).

**4.15.2 Period attribution.** For a window [t0, t1] the log change of the ETF price is attributed to `G`, `FX`, `duty`, `LP`, `NAV-basis term`, `prem` (and to `basis` for futures-referenced views); the residual is reported. This answers "global fell X%, India fell Y%: why" (R05).

**4.15.3 Fair-NAV roll-forward (all funds with a same-day proxy).** `fnav(i,t) = NAV(i,t) × (1 + β·m(i,t))`, where `m` is the proxy's return from the NAV strike time to the ETF close, observable by `τ(t)`: gold and silver funds (US and India pre-2026): COMEX front future vs the NAV-implied benchmark; US futures funds: front-month close vs settlement; US international funds: none in free data (flagged). `β = 1` for direct proxies. Adjusted premium `prem_adj = 1e4·(P/fnav − 1)`. The labels keep `prem` (§4.6); `prem_adj` is a feature and a robustness label variant; the P13 report states how much it reduces timing-suspect episodes.

### 4.16 Spot–futures basis (v2.0)

For underlying u (MCX gold, MCX silver, COMEX gold, COMEX silver, NYMEX WTI, NYMEX natural gas), contract c with expiry `T_c`, on day t:

```
d          = calendar days from t to T_c
basis_pct  = 100 × (F_c − S) / S
F*         = S × (1 + (r − y) × d/365)                         # r: funding (India: 91-day T-bill; US: 3-month T-bill), y: carry adjustment (0 unless a lease/storage series exists)
mispr_bps  = 1e4 × (F_c − F*) / S
impl_rate  = (F_c / S − 1) × 365 / d
carry_spr  = impl_rate − r                                      # > 0 futures rich; < 0 futures cheap (scarcity)
slope      = (F_c2 / F_c1 − 1) × 365 / (T_c2 − T_c1)            # term slope, where two contracts exist
backw      = 1 if F_c1 < S (or F_c2 < F_c1); backw_run = consecutive backwardation days
gap_IN_US  = mispr_med5(MCX) − mispr_med5(COMEX)                 # Indian-specific basis component, bps of price (D-047)
```

- **Near contract:** the nearest contract with more than `ROLL_DAYS` trading days to expiry; days within `EXPIRY_EXCL_DAYS` of expiry and delivery periods are flagged and excluded from targets.
- **Spot:** MCX polled spot (India); EIA daily spot (WTI Cushing, Henry Hub); US gold spot: GLD NAV-implied LBMA PM; US silver spot proxy: SLV NAV ÷ ounces per share if obtainable (OQ-35), else null.
- **Clock:** MCX settles in the late evening, NSE closes at 15:30 IST; basis uses settlement prices and the 15:30 spot poll, and the mismatch is recorded (`clock_gap_h`).
- Baseline and scale for basis z-scores use `esw.pricing.band.baseline_scale` on `mispr_bps`.

### 4.17 Premium targets (v2.0)

**4.17.1 Elevated state.** `E(i,t) = 1` if the row is scorable (§4.12), `|z(i,t)| ≥ ELEV_Z`, `excess(i,t) ≠ 0` (outside the empirical band, §4.9) and `|dev(i,t)| ≥ ELEV_MIN_BPS`.

**4.17.2 Reversion `rev_h` (h ∈ HORIZONS).** For `E(i,t) = 1`, with `dev` measured against the baseline `b(i,t)` frozen at t:
`rev_h = 1` if for some k in [1, h], `sign(dev_t) × (prem(t+k) − b(i,t)) ≤ (1 − REV_FRAC) × |dev_t|` on a valid row; `0` if all rows t+1…t+h are valid and none qualifies; null otherwise. Variant `rev_full_h`: back inside the band. These are the headline targets for "is today's premium sustainable?".

**4.17.3 Premium change `dprem_h`.** `prem(t+h) − prem(t)` (bps) on scorable rows; modelled as quantiles (10/50/90) and conditionally on `E`.

**4.17.4 Breakdown onset.** As §4.6–§4.7 with separate targets for H = 1, 3, 5 (`y_h1`, `y_h3`, `y` = `y_h5`), each modelled and calibrated (pitch P01). **Composite variant** `y_comp_h`: 1 if a price onset occurs in [t+1, t+h] **or** an operational event of a constraint type (§4.8 `op_event`) for the instrument becomes effective in that window (pitch P02); reported beside `y_h`, never replacing it.

### 4.18 Layer-1 and basis targets (v2.0)

- `lp_rev_h`, `dlp_h`: the §4.17 rules applied to `lp_bps_med5` with its own baseline and scale (India gold/silver; verified duty periods only).
- `bas_rev_h`, `dmispr_h`: the §4.17 rules applied to `mispr_bps` of each underlying's near contract.
- Layer-1 and basis **episodes** use `esw.labels.episodes.label_instrument` with the §4.13 label parameters (deterministic monitors; §4.20).

All v2 targets look ahead at most `max(HORIZONS) = 5` trading days, so `EMBARGO = 10` remains sufficient.

### 4.19 Contra trades, costs and trade-outcome labels (v2.0)

**4.19.1 Trades.** Notional ₹1 crore (India) or $1 million (US), value-matched legs, fractional sizes in the headline and lot-rounded sizes in the capacity analysis. Decision at `τ(t)`; entry at the close of t+1 (`ENTRY_LAG = 1`; sensitivity: open of t+1); exit at the first close on which the target condition is met, or at `HOLD_MAX` days.

| ID | Condition at t | Legs | P&L driver |
|---|---|---|---|
| T-RICH | `E = 1`, premium | −ETF, +near future (India: for holders, i.e. a switch) | premium convergence − Δbasis − costs |
| T-CHEAP | `E = 1`, discount | +ETF, −near future | discount convergence − Δbasis − costs |
| T-PEER | India: premium − (lowest premium among liquid same-metal peers) ≥ `PEER_GAP_BPS` | −rich ETF, +cheap peer ETF | peer-premium convergence − costs |
| T-CARRY | `|mispr| z ≥ ELEV_Z` | futures rich: +spot proxy (ETF at near-NAV or metal), −future; cheap: reverse (holders only) | mispricing convergence − costs |
| T-BUYER | `E = 1`, premium | buy later (after h days) or via FoF/futures instead of the ETF now | premium avoided; FoF: expense difference; respects FoF subscription halts (operational events) |

**4.19.2 Cost model** (`reference/cost_schedule.csv`, dated, `verified` flag): India: brokerage (assumed bps), exchange transaction charges, SEBI fee, stamp duty, GST on charges, STT where applicable to ETF units, CTT on commodity futures (sell side), half-spread (`f4_edge_spread21 / 2`, floored at `MIN_HALF_SPREAD_BPS`), margin funding at the funding rate, roll cost if the position crosses expiry. US: commission 0, half-spread, borrow fee `US_BORROW_BPS` p.a. on short ETF legs, futures fees, financing. Headline results are net of costs; gross and a 2× cost stress are also reported.

**4.19.2a What the test uses (D-040, D-048, D-052).** Order sizes Rs 1 lakh (measured cost) and Rs 10 lakh; exit one close after the target is seen (`EXIT_EXEC_LAG`), at most `HOLD_MAIN` days; the premium and its distance from normal must point to the same side; training rows whose trade reaches the test year are dropped. For decisions the result is split into the gain while the trade is open and the trading cost; `known_cost_bps` is that cost as it can be stated on day t.

**4.19.3 Capacity.** Maximum notional per trade = `CAP_FRAC` × median 20-day traded value of the thinner leg; P&L is reported per ₹1 crore and at capacity.

**4.19.4 Investor views.** Holder: T-RICH, T-PEER. Buyer: T-CHEAP, T-BUYER, and a daily **opportunity heat map** ranking same-metal Indian ETFs (and the FoF route) by expected cost to buy. Product/AMC: breakdown warning and FoF subscription context.

**4.19.5 Trade-outcome labels** `pnl_<trade>_h` (bps, net) computed in the label module for every row where the trade condition holds, for HOLD_MAX ∈ {h}; used for evaluation and for "expected net edge" models.

### 4.20 Multi-horizon outputs and levels (v2.0; supersedes the probability rule of §4.12)

- Breakdown: `p_brk_h1`, `p_brk_h3`, `p_brk_h5` (calibrated). Levels NORMAL / WATCH / HIGH use per-horizon thresholds chosen on development out-of-fold predictions to meet the alert budgets (§4.13); `ACTIVE` and `INSUFFICIENT_DATA` as in §4.12. The pitch's 15%/30% figures were illustrative (Pitch summary §3).
- Reversion: `p_rev_h1/h3/h5` and `exp_dprem_h` quantiles on elevated rows; basis and Layer-1 equivalents.
- Monotonicity check: `p_brk_h1 ≤ p_brk_h3 ≤ p_brk_h5` is enforced at output (cumulative maximum) and violations are counted in evaluation.

### 4.21 Signal states and language (v2.0; D-029)

| State | Display text (internal) | Rule |
|---|---|---|
| `PREMIUM_RICH` | "Premium rich: sell/hedge candidate" | `E = 1` (premium) and `p_rev_h ≥ THR_SIG_h` and expected net edge ≥ `EDGE_MIN_BPS` |
| `DISCOUNT_CHEAP` | "Discount cheap: buy candidate" | as above for discounts |
| `SWITCH_TO_PEER` | "Switch candidate: cheaper same-metal ETF available" | T-PEER condition and positive expected net edge |
| `BASIS_RICH` / `BASIS_CHEAP` | "Futures rich (cheap) vs fair value: carry candidate" | basis rules |
| `BREAKDOWN_WATCH` / `BREAKDOWN_HIGH` | "Risk of a persistent dislocation within h days" | §4.20 |
| `NO_SIGNAL` | — | otherwise |

Every signal is shown with: horizon, expected net bps and interval, historical hit rate and number of past signals of the same state and market (from out-of-sample records), main reasons, and the risks (basis risk, liquidity, price bands, FoF halts). Wording rules: directional verbs (buy, sell, hedge, switch) are allowed with "candidate"; banned everywhere: "guaranteed", "risk-free", "assured", "sure profit", return promises. Every output carries: **"Model estimate for internal research. Not investment advice."** Client-facing use requires Mirae compliance review.

### 4.22 Data splits (v2.0; D-028)

| Split | Rows | Use |
|---|---|---|
| US development | US dates ≤ `DEV_END` (2019-12-31) | Modelling choices; walk-forward folds 2010–2019 (tuning 2010–2016, confirmation 2017–2019) |
| India development | Indian dates ≤ `INDIA_DEV_END` (2023-12-31) | Modelling choices; walk-forward folds 2014–2023 (tuning 2014–2020, confirmation 2021–2023) |
| US lockbox | US dates ≥ `LOCKBOX_START` (2020-01-01) | Opened once after MI-11 |
| India lockbox | Indian dates ≥ `INDIA_LOCKBOX_START` (2024-01-01) | Opened once after MI-11 |

Cross-market rule: before MI-11, any model (including pooled US+India models) may train only on US rows ≤ 2019-12-31 and Indian rows ≤ 2023-12-31. Indian development folds for 2020–2023 therefore use US data only up to 2019. Prior exposure to Indian 2024+ data is disclosed (D-033).

### 4.23 v2.0 parameters (frozen at P16 with Part A v2 unless marked)

| Parameter | Default | Meaning |
|---|---|---|
| `HORIZONS` | [1, 3, 5] | Forecast horizons (trading days) |
| `ELEV_Z` | 2.0 | Elevated-state z threshold |
| `ELEV_MIN_BPS` | 30 | Minimum |dev| for the elevated state |
| `REV_FRAC` | 0.5 | Share of the excess that must close for `rev_h = 1` |
| `ROLL_DAYS` | 5 | Trading days before expiry at which the near contract rolls |
| `EXPIRY_EXCL_DAYS` | 2 | Days before expiry excluded from basis targets |
| `ENTRY_LAG` | 1 | Trade entry at the close of t + 1 |
| `HOLD_MAX` | [1, 3, 5] (sensitivity 10, 20) | Maximum holding period |
| `HOLD_MAIN` | 20 | Longest holding time of the main trade test (D-052) |
| `EXIT_EXEC_LAG` | 1 | Exit one close after the target is seen (D-040, D-052) |
| `PEER_GAP_BPS` | 50 | Minimum premium gap for T-PEER |
| `EDGE_MIN_BPS` | 0 | Minimum expected net edge for a signal |
| `CAP_FRAC` | 0.10 | Capacity as a share of median traded value |
| `MIN_HALF_SPREAD_BPS` | 2 (US), 5 (India) | Floor on half-spread cost |
| `US_BORROW_BPS` | 50 p.a. | Assumed borrow fee for short ETF legs |
| `INDIA_DEV_END` / `INDIA_LOCKBOX_START` | 2023-12-31 / 2024-01-01 | D-028 (frozen now) |
| `THR_SIG_h`, `THR_WATCH_h`, `THR_HIGH_h` | set in P17 | Signal and level thresholds per horizon |


---

## 5. Universe (v2.0: commodity-first, D-027)

### 5.1 Tiers and asset groups

| Tier | Groups | Role in v2.0 |
|---|---|---|
| **C — core** | `US_COMM_PHYS`, `US_COMM_FUT`, `IN_GOLD`, `IN_SILVER` | All modules: waterfall (India), basis, reversion, breakdown, trades, signals |
| **X — contrast** | `US_BOND`, `US_INTL` | Breakdown module (stale-NAV mechanisms) and the H-WHERE comparison |
| **K — control** | `US_CTRL`, `IN_CTRL` | False-alarm control for the breakdown module; H-WHERE comparison |
| **M — monitor** | `IN_INTL` (incl. Mirae FANG+, S&P 500 Top 50, Hang Seng TECH), `IN_DEBT` | Deterministic structural-premium monitor; H-WHERE comparison; not a model target |

**Underlyings for the basis module:** MCX gold and silver (all listed sizes; near and next contracts), COMEX gold and silver (front continuous + expiry calendar), NYMEX WTI and natural gas (EIA spot and contracts 1–4 to Apr 2024; front continuous after). NSE/BSE bullion derivatives are optional.

The original group definitions (v1.2) follow for reference.

| Group code | Description | Market | Role (v1.2) |
|---|---|---|---|
| `US_COMM_PHYS` | Physically backed precious-metal trusts | US | Core |
| `US_COMM_FUT` | Futures-based commodity funds | US | Core |
| `US_BOND` | Corporate, high-yield, municipal, EM, loan ETFs | US | Contrast (stale NAV) |
| `US_INTL` | Single-country and regional international equity ETFs | US | Contrast (closures, sanctions) |
| `US_CTRL` | Large domestic equity ETFs | US | Control |
| `IN_GOLD`, `IN_SILVER` | Indian gold and silver ETFs | India | Transfer test core |
| `IN_INTL` | Indian ETFs holding overseas securities | India | Transfer test (structural cap premiums) |
| `IN_DEBT` | Indian debt ETFs excluding overnight/liquid | India | Transfer test (optional) |
| `IN_CTRL` | Large Indian equity ETFs | India | Control |

### 5.2 Candidate US universe (final list decided in P01–P02 from data availability)

| Group | Candidates (ticker, issuer) |
|---|---|
| `US_COMM_PHYS` | GLD (SPDR), IAU (iShares), SLV (iShares), SIVR, PPLT, PALL (abrdn), GLDM (SPDR, short history) |
| `US_COMM_FUT` | USO, UNG, BNO, UGA, USL, UNL, CPER, USCI (USCF); DBC, DBA, DBO (Invesco); GSG (iShares); CORN, WEAT, SOYB (Teucrium) |
| `US_BOND` | LQD, HYG, MUB, EMB, AGG, TLT (iShares); JNK (SPDR); BKLN (Invesco); BND (Vanguard) |
| `US_INTL` | EWJ, EWH, EWZ, EWW, FXI, EEM, INDA, TUR, ERUS (iShares); EGPT, RSX (VanEck); GREK (Global X); ASHR (Xtrackers) |
| `US_CTRL` | SPY, DIA (SPDR UITs), IVV, IWM (iShares), QQQ (Invesco), VOO (Vanguard) |

**Inclusion rule:** an ETF is included if (a) daily NAV and unadjusted price can be obtained for at least 500 trading days, (b) identifiers reconcile, and (c) splits reconcile (P07). Shares outstanding is desirable, not required (missing-aware). Excluded candidates are listed with reasons in `reference/instruments_us.csv`.

**v2.0 additions:** SIVR, PPLT, PALL (abrdn) and CORN, WEAT, SOYB (Teucrium) are re-attempted in P12 because they are now core-tier (pitch P04). Mirae Asset's US arm (Global X) has few physically backed commodity ETFs; the US commodity module is framed for Mirae's global business generally (R18).


### 5.3 Candidate Indian universe

All listed gold ETFs and silver ETFs with ≥ 250 trading days of price and NAV; international ETFs (including Mirae `MAFANG`, S&P 500 Top 50, Hang Seng TECH; Motilal `MON100`; Nippon Hang Seng BeES; others found in the AMFI scheme master); controls (e.g., `NIFTYBEES`, `SETFNIF50`, `BANKBEES`, `JUNIORBEES`, a Sensex ETF); optional debt ETFs (Bharat Bond series, gilt ETFs). Overnight and liquid ETFs are excluded. Instruments are keyed by ISIN; Mirae products carry `issuer = Mirae Asset` and are highlighted in outputs.

---

## 6. Data architecture and contracts

### 6.1 Layers

| Layer | Location | Mutability | Format | Created by |
|---|---|---|---|---|
| Raw | `data/raw/<source>/…` | **Immutable** (never edited or overwritten; re-downloads create new files) | As downloaded | Ingestion |
| Manual drop | `data/manual_drop/<source>/…` | Written only by the user | As downloaded | User (MI guides) |
| Staged | `data/staged/<source>/*.parquet` | Rebuildable | Parquet, source-shaped, typed | Parsers |
| Curated | `data/curated/*.parquet` | Rebuildable from raw + reference | Parquet, canonical schemas below | P07 |
| Derived | `data/derived/{pricing,labels,features}/` | Rebuildable | Parquet | P08–P10 |
| Reference | `reference/*.csv` | Hand-edited, version-controlled, every row sourced | CSV (UTF-8) | P02, P03 |

**Rebuild rule:** deleting `data/staged`, `data/curated` and `data/derived` and running `python -m esw rebuild --all` must recreate them byte-for-byte equivalent (same row counts and content hashes), given the same raw and reference files (P07 and P22 acceptance).

### 6.2 Manifests and ingestion log

Every downloaded or dropped file gets one line in `data/manifests/ingest_log.jsonl`:

```json
{"ts_utc": "2026-11-20T10:31:02Z", "source": "us_issuer_ishares", "instrument_id": "US:SLV",
 "url": "https://…", "path": "data/raw/us_issuer_ishares/2026/SLV_20261120.xlsx",
 "sha256": "…", "bytes": 182733, "http_status": 200, "status": "ok|failed|skipped_cached|manual",
 "rows_parsed": 5000, "date_min": "2006-04-28", "date_max": "2026-11-19", "error": null, "run_id": "…"}
```

### 6.3 Curated table schemas

All tables carry `source` (string), `ingested_at` (UTC timestamp) and, where relevant, `known_at` (UTC timestamp; §7). Primary keys are unique (enforced by `pandera` schemas in `esw.curate.schemas`).

| Table | Primary key | Columns (beyond source/ingested_at) |
|---|---|---|
| `instrument` | `instrument_id` | `market, ticker, isin, name, issuer, group, subgroup, underlying, legal_form, nav_basis_default, listing_date, delisting_date, currency, is_mirae, rule_6c11, include, exclude_reason` |
| `symbol_history` | `instrument_id, exchange, valid_from` | `symbol, valid_to` |
| `calendar` | `market, date` | `is_trading, session_type ∈ {regular, special, half}` |
| `px_daily` | `instrument_id, date` | `open, high, low, close, volume, traded_value, n_trades, split_factor_applied, price_source, known_at` |
| `nav_daily` | `instrument_id, date` | `nav, shares_out, total_net_assets, nav_source, known_at, split_factor_applied` |
| `issuer_premium` (optional) | `instrument_id, date` | `issuer_prem_bps, issuer_mid_price` |
| `series_daily` | `series_id, date` | `value, unit, known_at` (all market/underlying/macro/FX series; catalogue in `reference/series_catalogue.csv`) |
| `corporate_action` | `instrument_id, ex_date, type` | `ratio, applies_to ∈ {price, nav, both}, verified, source_url` |
| `operational_event` | `event_id` | `instrument_id(s), type, effective_at, known_at, ended_at, ended_known_at, source_url, grade, notes` |
| `incident` | `incident_id` | `name, market, instruments, mechanisms, primary_family, approx_onset, peak_date, approx_end, magnitude_text, near_miss` (y = no persistent ETF price–NAV dislocation followed), `incident_layer` (ETF, BASIS, LAYER1, UNDERLYING; D-036), `grade, sources, review_status` |
| `capacity` | `instrument_id, as_of` | `metric, value, unit, known_at, source_url` |
| `duty` | `metal, effective_from` | `effective_to, bcd_pct, aidc_pct, other_pct, total_pct, verified, source_url` |
| `band_regime` | `market, exchange, group, effective_from` | `effective_to, base_rule, band_init_pct, flex_step_pct, flex_max, verified, source_url` |
| `nav_clock` | `instrument_id, effective_from` | `nav_basis ∈ {us_close_16et, lbma_pm, lbma_silver_noon, futures_settle, foreign_close, evaluated_bond, in_import_parity, in_domestic_spot, in_close}, effective_to, source` |
| `quality_flag` | `table, key, check_id` | `severity ∈ {info, warn, error}, detail, detected_at` |
| `futures_daily` (v2.0) | `contract_id, date` | `exchange, underlying, expiry, open, high, low, settle, close, volume, open_interest, known_at` |
| `contract_spec` (v2.0, reference) | `exchange, symbol, effective_from` | `underlying, unit, lot_size, quote_unit, purity, expiry_rule, delivery_rule, source_url, verified` |
| `expiry_calendar` (v2.0, reference) | `exchange, symbol, contract_month` | `expiry_date, delivery_start, delivery_end, source_url` |
| `spot_street` (v2.0) | `metal, date, session` | `price_inr, unit, purity, known_at` (IBJA) |
| `cost_schedule` (v2.0, reference) | `market, item, instrument_type, effective_from` | `effective_to, value, unit, side, verified, source_url` |
| `settlement_method` (v2.0, reference) | `exchange, segment, effective_from` | `method, effective_to, source_url, verified` |

### 6.4 Series catalogue (initial)

| `series_id` | Description | Source | Publication lag (trading days) |
|---|---|---|---|
| `gold_usd_fut` / `silver_usd_fut` | COMEX front-month continuous | yfinance/Stooq | 0 |
| `gold_usd_navimpl` | GLD NAV ÷ ounces per share (≈ LBMA PM) | Derived | 0 |
| `wti_c1..c4`, `hh_c1..c4` | NYMEX futures curve | EIA (to Apr 2024) + fallback | 1 |
| `vix` | CBOE VIX | FRED `VIXCLS` | 0 |
| `baa10y` | Baa – 10y Treasury spread | FRED `BAA10Y` | 1 |
| `ust10y` | 10y Treasury yield | FRED `DGS10` | 1 |
| `usd_broad` | Broad dollar index | FRED `DTWEXBGS` | 1 |
| `usdinr`, `usdrub`, `usdegp`, … | FX | FRED `DEXINUS` etc.; RBI/FBIL reference rate | 1 |
| `india_vix` | India VIX | NSE | 0 |
| `in_gold_spot`, `in_silver_spot` | Domestic spot | MCX/IBJA (P05) | 0 |
| `ust3m`, `sofr`, `fedfunds` (v2.0) | US 3-month T-bill, SOFR, effective fed funds | FRED `DTB3`, `SOFR`, `DFF` | 1 |
| `tips10y`, `breakeven10y` (v2.0) | 10y TIPS yield, 10y breakeven | FRED `DFII10`, `T10YIE` | 1 |
| `in_tbill91`, `in_mibor_on`, `in_repo` (v2.0) | India 91-day T-bill, overnight MIBOR, repo rate | RBI DBIE, FBIL (P12) | 1 |
| `wti_spot`, `hh_spot` (v2.0) | WTI Cushing and Henry Hub spot | EIA `RWTC`, `RNGWHHD` | 1 |
| `cot_<market>_mm_net` (v2.0, weekly) | CFTC managed-money net position (gold, silver, crude, gas) | CFTC | Tuesday data, known Friday 15:30 ET |

### 6.5 Split and unit consistency

`P` and `NAV` must be on the same unit basis for every row. P07 detects split dates from (a) `corporate_action` rows, (b) price ratio jumps ≈ integer or 1/integer with no matching NAV jump, (c) NAV jumps with no matching price jump. Any detected but unexplained jump becomes a `quality_flag` with severity `error` and blocks the instrument until reconciled (logged in the walkthrough).

---

## 7. Point-in-time rules

| Data | `known_at` rule |
|---|---|
| US close/OHLCV for date t | t 16:15 America/New_York |
| US NAV, shares outstanding for date t | t 20:00 America/New_York (conservative; issuers publish in the evening). If an issuer is known to publish next morning, `t+1 07:00` |
| India bhavcopy for date t | t 18:00 Asia/Kolkata |
| AMFI NAV for date t | The AMFI upload timestamp (IST) when available (AMFI API, from 2010); otherwise t 23:59 Asia/Kolkata. Uploads after midnight occur (P01 observed 02:00 IST), so never assume same-evening availability |
| AMFI monthly AUM | Actual publication date (if unknown: the 10th calendar day of the following month, 18:00 IST) |
| FRED and other series | date t + publication lag (series catalogue), 18:00 local of the source |
| Scheduled calendars (holidays, foreign closures announced in advance) | Treated as known at all times **only** for scheduled holidays in the official calendar; unscheduled closures use their event `known_at` |
| Operational events, capacity rows, corporate actions | Their `known_at` (announcement/publication time), never `effective_at` |
| Reference metadata (inception dates, groups) | Known at all times |
| MCX futures settlement and bhavcopy for date t (v2.0) | t+1 00:30 Asia/Kolkata (after the evening session closes), or the file's publication time if logged; always before τ(t) = 08:00 IST on t+1 |
| COMEX/NYMEX settlement, EIA spot for date t (v2.0) | t 18:00 America/New_York (EIA spot: publication lag from the series catalogue) |
| IBJA rates (v2.0) | AM session t 12:30 IST; PM session t 17:30 IST |
| Indian rates (v2.0) | T-bill auction cut-offs: auction day 19:00 IST; MIBOR and DBIE series: publication date 18:00 IST |
| CFTC Commitments of Traders (v2.0) | Release time (normally Friday 15:30 America/New_York) for the Tuesday report date |
| Cost schedule, contract specs, settlement-method rows (v2.0) | Their announcement date (`known_at`), never `effective_from` |

**Leakage controls (all mandatory):**

1. Feature code receives only data with `known_at ≤ τ(t)` through one accessor (`esw.features.pit.as_of(table, decision_time)`); direct reads of curated tables from feature code are a test failure.
2. `esw.features` must not import `esw.labels` (import-guard test).
3. **Future-injection test:** perturb every input row with `known_at > τ(t)` for a sample of `(i,t)`; features for those `(i,t)` must not change.
4. **Leaky-canary test:** a feature equal to the label must be caught by the evaluation harness's leakage detector (an implausibly high single-feature PR-AUC triggers an error).
5. Hyper-parameters and thresholds are chosen using development-period data only; the lockbox is opened once (MI-11).

---

## 8. Modelling architecture (v2.0; D-030, D-034; details in P16–P18)

### 8.1 Primary model: interpretable scorecard

For each target (§4.17–§4.19) and horizon: monotone binning of each candidate feature (at most 6 bins, at least 5% of rows per bin, missing as its own bin), weight of evidence per bin, L2-regularised logistic regression on the WoE-coded features (classification targets) or linear quantile regression on binned features (continuous targets), and a points scale (e.g. 20 points double the odds). Feature selection on development data only: information value ≥ 0.02, correlation pruning (|ρ| > 0.8 keeps the higher-IV feature), stability across development years. Pooled across instruments of a tier with market and asset-class indicators. Reason codes are the bins contributing most points.

### 8.2 Challenger and alternatives

LightGBM (binary or quantile objective; deterministic; tuning ranges as in the archived P12 plan) is the pre-registered challenger. Adoption rule: the challenger replaces the scorecard for a target only if, on development out-of-fold predictions, its paired improvement in the primary metric has a 95% month-block bootstrap lower bound above zero **and** its calibration is acceptable (slope in [0.7, 1.3]); otherwise both are reported and the scorecard is used. Other families (hazard models for time-to-reversion, hierarchical/Bayesian scorecards pooling US and India, quantile GBMs) may be proposed under D-034 with evidence and user approval before the pre-registration is frozen.

### 8.3 Baselines (every comparison)

| ID | Baseline | Targets |
|---|---|---|
| B0 | Climatology by asset class | Classification |
| B1 | "Alert when today's gap is already big": isotonic regression on `|z|` (pitch P06) | Classification |
| B2 | Persistence lookup (P11) | Classification |
| B3 | L2-logistic on 10 core features (P11) | Classification |
| B-RULE | Rule-based bucket score (Quant Analyst's suggestion, N2): four economic signals (gap size, gap persistence, basis/backwardation, volume surge), each bucketed with points fixed in P16 **before** outcomes are examined | Classification, signals |
| B-PERS / B-AR | Zero change / AR(1) mean reversion of `dev` | Continuous targets |
| B-ALWAYS | Trade every elevated day (no model) | Trades and signals |
| B-BIG | Trade gaps of 200 bps or more | Trades and signals |
| B-EDGE | Expected gain as a straight line in the size of the gap, fitted on past trades; trade if it exceeds the cost known on the signal day | Trades and signals |

### 8.4 Feature-evidence report (N3)

For every feature and target on development data: univariate AUC (or Spearman ρ), information value, monotone bin plot with event rates, stability by year, and month-block bootstrap intervals; plus family-level drop-one ablations. Written in P15, refreshed in P17.

### 8.5 Calibration, explanation, analogues

Calibration on the time-ordered calibration block (isotonic or sigmoid, chosen on development log loss). Explanations: scorecard points (primary), TreeSHAP (challenger), family aggregation and tags (§4.14), analogue finder over pre-onset signatures of catalogued incidents known before t (P18). Breakdown variants `full_us` and `core_transfer` are kept for the US→India zero-shot comparison and the value-of-data analysis (§9.6).

---

## 9. Evaluation protocol (v2.0; numeric gates in Part A v2, P16)

### 9.1 Splits

§4.22. Walk-forward annual folds within each development period; embargo and purge as §4.7/P11; calibration block = last 20% of training dates.

### 9.2 Metrics

| Target type | Primary | Secondary |
|---|---|---|
| Classification (breakdown, reversion, basis/Layer-1 reversion) | PR-AUC; Brier skill vs the best baseline | Log loss, ECE, calibration slope/intercept, ROC-AUC; event recall, lead time and false-alert chains (breakdown) |
| Continuous (premium, Layer-1, basis change) | Pinball loss skill vs B-PERS | Interval coverage (10–90%), MAE, direction accuracy |
| Trades and signals | **Mean net bps per signal** with CI; hit rate | Median, total P&L per ₹1 crore / $1 million, annualised Sharpe, max drawdown, turnover, exposure, capacity-limited P&L, gross vs net, 2× cost stress |

### 9.3 Uncertainty

Month-block bootstrap (`BOOT_N` 2,000, seed `SEED`), paired across models; counts beside every metric; headline results repeated excluding March 2020 (US) and excluding Oct 2025 and Feb 2026 (India).

### 9.4 Hypotheses (final wording and numbers in `config/pre_registration.md`, which takes precedence)

| ID | Hypothesis |
|---|---|
| H-REV | The primary reversion model beats B1 and B-RULE on `rev_5` PR-AUC (US lockbox; India lockbox) |
| H-DPREM | Premium-change quantiles beat persistence (pinball skill > 0) |
| H-BASIS | Basis-mispricing reversion is forecastable beyond B1 (MCX; COMEX/NYMEX) |
| H-L1 | Layer-1 reversion is forecastable beyond B1 (India) |
| H-BRK | The breakdown model beats the best baseline (PR-AUC, Brier skill; event recall at the alert budget), per horizon |
| H-TRADE | Signals earn a positive mean net return per signal after costs, 95% interval above zero, per market |
| H-WHERE | Skill over B1 on `rev_5` is higher for core-tier commodity ETFs (US commodity; India gold/silver) than for India monitor-tier and control ETFs |
| H-EXPL | Tags agree with the catalogue's primary mechanism above the majority-class rate |
| H-CARRY | Owning gold through the near MCX future with T-bills costs less than a gold ETF (`esw.trading.carry`, D-052) |
| H-CASE | Case studies (Oct 2025 India silver; Feb 2026 crash; Apr 2020 USO): descriptive, with the disclosure of D-033 |

### 9.5 Trading backtest protocol

Out-of-sample predictions only (walk-forward fold models). One open position per instrument and trade type; entries, exits and costs per §4.19; P&L per signal in bps of notional; no reinvestment in the headline; signal thresholds frozen in Part B.

### 9.6 Value of data

`full_us` vs `core_transfer` breakdown models on the US lockbox quantify what creation (units outstanding) data add; the result is presented as the value of Mirae's internal creation/redemption and market-maker data.

---

## 10. Outputs (v2.0)

### 10.1 `outputs/predictions/predictions_<market>_<asof>.parquet` (and `predictions_all.parquet`)

The v1.2 columns below, plus: `p_brk_h1`, `p_brk_h3`, `p_brk_h5`; `elevated`, `p_rev_h1/h3/h5`, `exp_dprem_h5_q10/q50/q90`; `prem_adj_bps`; waterfall columns (`wf_*`, §4.15); basis columns for the mapped underlying (`basis_pct`, `mispr_bps`, `impl_rate`, `carry_spr`, `backw_run`, `p_bas_rev_h5`); `signal_state`, `signal_text`, `exp_net_bps`, `signal_track_record` (JSON: n, hit rate, mean net bps and interval); `peer_rank` (India same-metal heat map).

| Column | Type | Meaning |
|---|---|---|
| `instrument_id`, `ticker`, `isin`, `name`, `issuer`, `group`, `is_mirae` | str/bool | Identity |
| `asof_date` | date | `t` |
| `decision_time` | timestamp | `τ(t)` |
| `window_start`, `window_end` | date | `t+1`, `t+H` |
| `prem_bps`, `dev_bps`, `z`, `band_lo_bps`, `band_hi_bps` | float | Current state |
| `lp_bps`, `tg_bps` | float | Layer 1 and total gap (null where not applicable) |
| `p_onset` | float | Calibrated probability (null if not eligible); v2.0: equals `p_brk_h5` |
| `risk_level` | str | §4.20 |
| `abs_level_text` | str | Descriptive absolute-premium band |
| `root_cause_tag`, `root_cause_share`, `secondary_tag` | str/float/str | P18 |
| `top_reasons` | JSON str | Up to 3 templated reason strings with values |
| `analogue_incident_id`, `analogue_name`, `analogue_distance` | str/str/float | P18 |
| `sec_counter`, `sebi_counter`, `noquote_counter`, `band_distance_pct` | int/int/int/float | Deterministic monitors |
| `lock_class`, `flags` | str/JSON | Data-quality and regime flags |
| `model_id`, `run_id`, `data_cutoff` | str | Provenance |

### 10.2 Daily brief and signal sheet

`outputs/briefs/brief_<market>_<asof>.{html,md}` and `outputs/signals/signals_<market>_<asof>.csv`, rendered from templates (P21): Mirae box, signals with track records, waterfall, basis panel, breakdown watchlist, regulatory monitors, data notes, disclaimer. **As built (D-075):** India only; one page with Mirae's two funds on top, reasons and points in `sheet_IN_<day>.html`; tables behind it in `data/desk/` (`esw desk`).

### 10.3 Dashboard

`streamlit run app/streamlit_app.py`: Watchlist; ETF risk screen (pitch slide 14 + waterfall + basis + signal); Waterfall explorer (period attribution; distributor-education view, B03); Basis monitor (term structure, carry spread); Signals and track record; Opportunity heat map (India same-metal); Incident replay; Model evidence; Mirae page; US commodity page. **As built (D-075):** ten pages; every page of an evening can be shown for any evening since 2024, which replaces the incident replay.

### 10.4 Audiences

Mirae product, sales and risk teams (India gold/silver first); Mirae's global business (US commodity module); senior management (deck, P22). All internal.

### 10.5 Forward log

Deterministic monitors are logged daily from P13 (`outputs/forward_log/monitors.csv`), model signals in the same file since 23 December 2026 (D-072), judged by `esw report forward` (D-075), committed to git so timestamps prove predictions preceded outcomes.

---

## 11. Tooling and environment

| Concern | Choice | Notes |
|---|---|---|
| OS | Windows 11 (user's machine); code must be OS-neutral | Use `pathlib`; no shell-specific scripts in the pipeline |
| Python | **3.11** (installed at `C:\Users\Nakul\AppData\Local\Programs\Python\Python311`) | Decision D-002: use the installed version rather than require a new install. 3.12 also acceptable if already present. |
| Environment | `uv` if available (`pip install uv`), else `python -m venv .venv` + `pip` | Lockfile: `uv.lock` or `requirements-lock.txt` |
| Core libraries | pandas ≥ 2.2, numpy, pyarrow, duckdb, scipy, scikit-learn, lightgbm, shap, pandera, pydantic ≥ 2, pyyaml, python-dotenv, requests, tenacity, openpyxl, exchange_calendars, bidask, matplotlib, plotly, jinja2, streamlit, typer | Pin exact versions in the lockfile in P00 |
| Optional | yfinance (fallback prices), statsmodels | |
| Dev tools | pytest, pytest-cov, ruff (lint + format) | |
| CLI | `python -m esw <command>` (Typer) | No Makefile (Windows) |

**Secrets:** API keys live only in `.env` (gitignored). `.env.example` lists the names: `TIINGO_API_KEY`, `FRED_API_KEY` (optional), `ESW_USER_AGENT` (a generic client string, e.g., `esw-research-bot/0.1`; do not put personal email addresses in it).

**Polite data access:** identify with `ESW_USER_AGENT` by default; at most 1 request per second per host (configurable); exponential back-off with jitter on 429/5xx (max 5 retries); cache raw files and never re-download an existing complete file unless `--refresh`. **Automation first (D-010):** where a site serves its public files only to browsers, the client may use a browser-like user agent and headers, keep session cookies, and use page-issued tokens (`PoliteSession(browser=True)`); rate limits still apply. SEC EDGAR always uses the declared project user agent. Manual downloads are the last resort.

---

## 12. Coding, testing and run conventions

1. **Determinism.** All randomness seeded from `SEED`; LightGBM `deterministic=true`, `num_threads` fixed in config.
2. **Configuration.** No magic numbers in code: parameters come from `config/settings.yaml` (validated by a Pydantic model). Every run writes the resolved config to its run folder.
3. **Type hints and docstrings** on public functions; ruff clean (`ruff check`, `ruff format --check`).
4. **Tests.** `tests/unit` for functions; `tests/integration` for stage outputs on fixtures; `tests/acceptance/test_pXX_acceptance.py` encodes each phase's objective acceptance criteria and runs on the real data where feasible. `pytest -q` must pass before any phase is marked complete.
5. **Runs.** Every model training/evaluation invocation creates `runs/<YYYYMMDD-HHMMSS>_<slug>/` with `config.yaml`, `git_commit.txt`, `data_fingerprint.json` (hashes of input Parquet files), `metrics.json`, `predictions.parquet` (gitignored), `plots/`, `README.md` (auto-generated summary + agent notes), and appends one row to `runs/registry.csv` (`run_id, phase, purpose, model_id, data_cutoff, key metrics, status, notes`).
6. **Logging.** `logging` with format `%(asctime)s %(levelname)s %(name)s run=%(run_id)s | %(message)s`, to console and `logs/<date>_<command>.log`.
7. **Errors.** Fail loudly on schema violations; never silently impute. Missing values are explicit nulls plus `*_missing` indicator features.
8. **Notebooks** are allowed only for exploration in `notebooks/` and never as the source of a reported number. Every reported number comes from a script and a run folder.
9. **Language of outputs (v2.0, D-029).** Directional signal wording follows §4.21; banned everywhere: "guaranteed", "risk-free", "assured", "sure profit", return promises. Every brief, view and signal sheet carries "Model estimate for internal research. Not investment advice." A banned-word test runs over templates and rendered outputs.
10. **Better alternatives (D-034).** Each phase walkthrough has a "Better alternatives considered" section; a proposal to change the planned method needs evidence, a short plan, and user approval, and is logged.

---

## 13. Phase map and dependencies (v2.0)

P00–P11 are VERIFIED (v1.2 plan) and reused. The old P12–P17 documents are archived in `archive/v2_breakdown_only_phases/` (D-031).

| Phase | Title | Depends on |
|---|---|---|
| P00–P11 | Foundation (environment, sources, reference data, catalogue, acquisition, PIT store, pricing, labels, features, harness) | — (VERIFIED) |
| P12 | Pivot data probes and acquisition (futures, IBJA, rates, macro, COT, cost and contract reference tables, abrdn/Teucrium retry) | P11 |
| P13 | Commodity pricing layer v2: gap waterfall, basis, fair-NAV roll-forward, monitors and forward log | P12 |
| P14 | Targets v2: reversion, premium change, Layer-1, basis, multi-horizon breakdown, composite, trade outcomes | P13; MI-08 |
| P15 | Features v2: basis, macro, positioning, Layer-1 drivers; feature-evidence report | P13 |
| P16 | Evaluation and trading-backtest harness v2; baselines v2; pre-registration Part A v2 | P14, P15 |
| P17 | Models: scorecard primary, challenger, per target × horizon; thresholds; Part B | P16 |
| P18 | Explainability, reason codes, tags, analogues, narratives; appendix; MI-11 request | P17 |
| P19 | Lockbox evaluation (US 2020+, India 2024+), replays, "where it works" | P18 + MI-11 |
| P20 | Trading-signal backtest and business value | P19 |
| P21 | Daily brief, signal sheet, dashboard, forward log | P18 (evidence views: P19, P20) |
| P22 | Final validation, report, summary, management deck | P19–P21 |

```
P11 → P12 → P13 ─┬→ P14 ─┐
                 └→ P15 ─┴→ P16 → P17 → P18 ─[MI-11]→ P19 → P20 ─┐
                                          └────────→ P21 ─────────┴→ P22
```

**Gate rule.** A phase may start only when every phase it depends on is `VERIFIED` in `records/STATUS.md` with its acceptance report and walkthrough. Proposals under D-034 may change a later phase's content through a logged decision.

---

## 14. Global Definition of Done (applies to every phase)

A phase is `VERIFIED` only when **all** of these hold:

1. Every deliverable in the phase document exists at the stated path.
2. `pytest -q` passes (all unit, integration and the phase's acceptance tests); `ruff check` is clean.
3. Every acceptance criterion in the phase document is evaluated and recorded as PASS, or as WAIVED with a logged decision and the user's approval where the phase document says approval is needed.
4. The phase's acceptance report (`records/acceptance/PXX_acceptance.md`) and walkthrough (`records/walkthroughs/PXX_walkthrough.md`) are written from the templates.
5. `records/STATUS.md`, `records/PROGRESS_LOG.md`, and, as applicable, `records/DECISIONS.md`, `records/ISSUES.md`, `records/OPEN_QUESTIONS.md` and `records/MANUAL_ACTIONS.md` are updated.
6. Any manual intervention the phase required is recorded as `DONE` and verified.
7. Work is committed under the commit policy recorded in P00 (decision D-003).

---

## Change log

| Version | Date | Change | Decision |
|---|---|---|---|
| 1.0 | 2026-11-17 | First edition | D-000 |
| 1.1 | 2026-11-17 | §4.4: `LP_NAV` before 2026-04-01 is a notional delivery premium, not 0. §7: AMFI NAV `known_at` uses the upload timestamp | D-005, D-008 |
| 1.2 | 2026-11-17 | §11: automation-first access; browser-like clients allowed for public files | D-010 |
| 2.1 | 2026-12-22 | §4.4, §4.15, §4.16: spot at the ETF close with street fallback, per-unit duty, COMEX basis in bps | D-047 |
| 2.2 | 2026-12-22 | §4.19, §4.23, §8.3, §9.4: exit one close later, 20-day main trade, known cost, B-BIG and B-EDGE, H-CARRY | D-052 |
| 2.0 | 2026-12-17 | Revised direction after the Mirae Asset review: commodity-first tiers (§5), gap waterfall and fair NAV (§4.15), basis (§4.16), reversion/Layer-1/basis/composite targets (§4.17–§4.18), trades and costs (§4.19), multi-horizon levels (§4.20), signal states and language (§4.21, §12), four-way splits (§4.22), v2 parameters (§4.23), new tables and PIT rules (§6–§7), scorecard-first modelling (§8), evaluation incl. trading metrics and H-WHERE (§9), outputs (§10), phase map P12–P22 (§13) | D-027–D-034 |

---

## 15. State at the end of P22: what the live system does, and where the build differs from this text

Added on 23 December 2026 after a comparison of documents and code (AC-22.2). Nothing was changed in the code; where the two differ, the code and the decision named here count.

### 15.1 Signals added after sections 4.17 to 4.21 were written

| Signal | Definition | Code | Decision |
|---|---|---|---|
| Premium call | Gold or silver ETF in the elevated state of section 4.17.1, at least 100 bps above its usual level, NAV renewed that day. Said: share of the gap from the frozen card plus the middle error of the last 200 cases with a known outcome, between nothing and all; a longer horizon never says less than a shorter one. Right: premium lower 5 trading days later | `esw.value.premium_call` | D-072, D-073 |
| Old NAV | London closed while the NAV was struck there (until 31 March 2026), or the NAV of most funds of the metal unchanged. Such days count in no call, no break and no rupee sum | `esw.value.metals.nav_not_renewed` | D-073 |
| Market alarm | PRESSURE: ETF trading (5-day average against the middle of the 60 days that ended 5 days before) and the price of metal in India against import cost (in units of its usual swing) both in the top tenth of all earlier evenings of both metals since 2010. ALARM: at least half of the funds at HIGH. Break: middle fund 200 bps or more off usual. Right: a break comes after the first evening, while the signal is on or within 10 trading days after its last evening | `esw.value.market_alarm` | D-072 |
| Another fund | Wanted fund at least 200 bps above usual and above NAV; other fund of the same metal at least 50 bps cheaper with trading costs; both trade Rs 1 crore a day; both bought at the next close, compared after 20 trading days. Days with an old NAV are **not** left out here (I-035) | `esw.value.overpaid.other_fund` | D-068, D-073 |
| Rupees | Money traded at the day's average price, from 50 bps off usual on, counted on the NAV of the units bought | `esw.value.overpaid.sums` | D-076 |
| Metal or future | Ten-day average of the MCX gold future against metal plus T-bill interest | `esw.trading.gold_switch` | D-055, pre-registration B2 |

### 15.2 Differences

| Section | Text says | Build |
|---|---|---|
| 4.5, 4.9 | Episode rows are left out of the usual range | All valid rows count (`esw.pricing.band`, header) |
| 4.12, 4.20 | Chances are calibrated on a later block | No extra calibration: it did not help on the development years (pre-registration B1) |
| 4.19.1 | Trades of Rs 1 crore | Rs 1 lakh and Rs 10 lakh (4.19.2a, D-052) |
| 4.21 | States such as PREMIUM_RICH, thresholds THR_SIG | Replaced by the signals of 15.1 (D-072, D-075); THR_SIG is not used |
| 9.6 | Value of internal data | Not measured (requirement B02) |
| 10.1 | `outputs/predictions/` | Desk tables `data/desk/` and the live log (D-075) |
| 10.4 | Management deck in P22 | Postponed by the user (D-078) |
| 4.14 | 131 features | 129 in the code and dictionary; two are marked OMITTED (no source) |
