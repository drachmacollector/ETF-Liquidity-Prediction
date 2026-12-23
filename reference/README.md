# Reference tables

Hand-checked, version-controlled tables that every other phase joins against (System Specification §3, §6.3; P02). Every row has a source. Load them with `esw.reference.load("<table>")`, which converts types and validates with the pandera schemas in `src/esw/reference/schemas.py`. Run `python -m esw reference validate` after any edit; it also runs the cross-table checks and writes `reports/data/reference_validation.md`.

Conventions: UTF-8 CSV; dates `YYYY-MM-DD`; empty cell = missing; booleans `true`/`false`; flags `y`/`n` (`unknown` where stated). Open-ended periods have an empty end date.

The first versions were assembled in P02 by `src/esw/reference/bootstrap_*.py` from logged raw files (see each module's docstring). After that, **these CSVs are the source of truth**: edit them by hand, with a source, and log corrections in `records/DECISIONS.md`.

## instruments_us.csv — one row per US candidate (System Specification §5.2)

| Column | Meaning |
|---|---|
| `instrument_id` | `US:<ticker>` (primary key) |
| `market` | `US` |
| `ticker` | Current ticker |
| `isin` | ISIN (iShares screener, or `US` + CUSIP + check digit) |
| `cusip` | Current CUSIP (iShares screener or SEC Official List of Section 13(f) Securities; quarter in `notes`). CUSIPs change on reverse splits |
| `cik` | SEC registrant CIK (SEC ticker files); used for EDGAR filings in P03/P04 |
| `name`, `issuer` | Fund name and sponsor |
| `group` | §5.1 group code |
| `subgroup` | `gold`, `silver`, `pgm`, `crude`, `natgas`, `broad_commodity`, `agri`, `ig_corp`, `hy_corp`, `muni`, `em_debt`, `loans`, `treasury`, `single_country_em`, `single_country_dm`, `regional`, `large_cap_us` |
| `underlying` | What the fund holds or tracks |
| `legal_form` | `open_end`, `uit`, `grantor_trust`, `commodity_pool`, `etn` |
| `rule_6c11` | Whether SEC Rule 6c-11 applies: `y`, `n`, `unknown` (P01 notes §1: registered open-end funds only) |
| `listing_date` | First trading day (Tiingo `startDate`), cross-checked with issuer inception |
| `delisting_date` | Last price date for delisted funds (Tiingo `endDate`); see `notes` for halts |
| `currency` | `USD` |
| `nav_source_id`, `px_source_id`, `shares_source_id` | Source IDs from `reference/source_registry.csv` |
| `include` | In the modelling universe (`true`/`false`) |
| `exclude_reason` | Required when `include = false` |
| `notes` | Free text: data status, MI-04 receipts, identifier sources |
| `source_url` | Issuer page or SEC EDGAR registrant page |
| `verified_by`, `verified_on` | Who checked the row and when |

## instruments_in.csv — one row per Indian ETF in scope (System Specification §5.3)

| Column | Meaning |
|---|---|
| `instrument_id` | `IN:<current ISIN>` (primary key) |
| `market` | `IN` |
| `isin` | Current ISIN (unique). Earlier ISINs of the same fund are in `notes` and `symbol_history.isin` |
| `amfi_scheme_code` | AMFI scheme code in the current `NAVAll.txt` (one per ISIN; conflicts are excluded as `mapping_conflict`) |
| `name`, `issuer` | AMFI scheme name; AMC |
| `is_mirae` | `true` for Mirae Asset schemes |
| `group` | `IN_GOLD`, `IN_SILVER`, `IN_INTL`, `IN_DEBT`, `IN_CTRL` (classified by name, D-007) |
| `subgroup`, `underlying`, `benchmark_name` | Descriptive, derived from the scheme name (benchmark blank where not obvious) |
| `nse_symbol_current` | NSE symbol in the 2026-11-16 bhavcopy |
| `bse_code` | BSE scrip code in the 2026-11-16 BSE bhavcopy |
| `listing_date` | First NSE bhavcopy appearance of the fund's lineage (monthly samples from 2007, exact day by bisection). Lower bound if listed before Feb 2007. P05 confirms with the full bhavcopy history |
| `inception_date` | First AMFI/mfapi NAV date (a proxy for inception; SID date in `notes` where read) |
| `creation_unit_units` | Units per creation unit (blank until read from the SID) |
| `include`, `exclude_reason` | As for the US table. Reasons: `liquid_overnight`, `too_short`, `not_listed_on_nse`, `mapping_conflict`, `delisted_or_merged` |
| `notes`, `source_url`, `verified_by`, `verified_on` | As above |

## symbol_history.csv — exchange symbols over time

| Column | Meaning |
|---|---|
| `instrument_id` | Instrument key |
| `exchange` | `NSE`, `BSE`, `NYSEARCA`, `NASDAQ`, `CBOE`, … |
| `symbol` | Ticker / NSE symbol / BSE scrip code |
| `isin` | ISIN the symbol traded under in this period (lets P05 map old bhavcopy rows) |
| `valid_from`, `valid_to` | First and last day (inclusive). Empty `valid_to` = current. Empty `valid_from` = not dated (BSE codes, US rows before the listing date is known) |
| `source_url` | Evidence |

Primary key: (`instrument_id`, `exchange`, `valid_from`).

## nav_clock.csv — when and how each NAV is struck

| Column | Meaning |
|---|---|
| `instrument_id`, `effective_from`, `effective_to` | Period (primary key `instrument_id, effective_from`); periods are contiguous and cover the listing period |
| `nav_basis` | `us_close_16et`, `lbma_pm`, `lbma_silver_noon`, `futures_settle`, `foreign_close`, `evaluated_bond`, `in_import_parity`, `in_domestic_spot`, `in_close` (§6.3) |
| `valuation_time_local`, `valuation_tz` | Clock time and IANA time zone of the valuation input (blank where there is no single time, e.g. EEM) |
| `source_url`, `notes` | Evidence; `[K]` marks well-known facts not yet checked against the prospectus (OQ-06) |

## corporate_actions_manual.csv — splits and unit changes (seed; P07 detects the rest)

| Column | Meaning |
|---|---|
| `instrument_id`, `ex_date`, `type` | `split`, `reverse_split`, `consolidation`, `unit_split`, `bonus` |
| `ratio` | New shares per old share (2-for-1 split = 2; 1-for-8 reverse split = 0.125) |
| `applies_to` | Which **raw** series shows the jump: `price`, `nav` or `both`. iShares NAV files are already split-adjusted, so their splits apply to `price` only |
| `verified` | `y` when two independent sources agree on date and ratio |
| `source_url`, `notes` | Evidence |

## duty_india.csv — import duty on gold and silver (Layer 1)

`metal, effective_from, effective_to, bcd_pct, aidc_pct, sws_pct, other_pct, total_pct, specific_inr, verified, source_url, notes`. Periods are contiguous from 2007-01-01. Before 17 Jan 2012 the duty was a rupee amount: `specific_inr` per 10 g (gold) or per kg (silver), cess included, and `total_pct` is blank. **Layer 1 is computed only for `verified = y` periods** (System Specification §4.4). Unverified rows carry an MI-09 item id (`MI-09 D<n>`) in `notes`. Customs changes announced in a Budget are taken as in force on the day after the Budget speech.

## band_regimes_india.csv — Indian ETF price-band rules (lock classification)

`market, exchange, group, effective_from, effective_to, base_rule (t2_nav|t1_nav|t1_vwap30), band_init_pct, flex_step_pct, flex_max (number of flexes allowed; blank = no cap), cooling_off_note, verified, source_url, notes`. Groups: `gold_silver`, `equity_debt`, `overnight`, `liquid`, `international`. Unverified rows carry `MI-09 B<n>`; lock class is `unknown` for them.

## cost_schedule.csv — dated trading costs (System Specification §4.19.2, P12 T12.7)

Read by `esw.trading.costs.CostModel`, whose docstring is the contract for `item`, `instrument_type`, `unit` and `side`. Key: (`market`, `item`, `instrument_type`, `side`, `effective_from`); an exact `instrument_type` takes precedence over `all`.

| Column | Meaning |
|---|---|
| `market` | `IN` or `US` |
| `item` | `brokerage`, `exchange_txn`, `sebi_fee`, `ipft` (NSE investor protection fund), `stamp_duty`, `stt`, `ctt`, `gst` (service tax before 1 Jul 2017), `margin_rate`, `commission`, `sec_fee`, `futures_fee`, `borrow_fee` (kept for reference; the model uses `US_BORROW_BPS`) |
| `instrument_type` | `etf_commodity` (gold, silver), `etf_equity`, `etf_debt`, `commodity_future`, `all` |
| `effective_from`, `effective_to` | First and last day in force, both inclusive; empty = still in force |
| `value`, `unit` | `bps`, `pct` (1 = 1%), `frac`, `per_lakh` and `per_crore` (rupees per ₹1 lakh / ₹1 crore), `per_contract` (currency per contract) |
| `side` | `buy`, `sell` or `both` (charged on each side); empty for `gst` and `margin_rate` |
| `known_at` | Announcement date; empty when not known. Never filled with `effective_from` as a guess |
| `verified` | `y` only when the primary source was opened and states the rate and its period. A broker-hosted copy of an exchange circular counts; press, broker pages and assumptions do not |
| `source_url`, `notes` | Evidence. Unverified rows carry their MI-09 item (`MI-09 C<n>`); assumptions are labelled `ASSUMPTION` or `APPROXIMATION` |

Conventions and known limits: exchange charges are the first-slab (highest) rate. `margin_rate` is the gold contract minimum plus the 1% extreme loss margin; silver margins are higher. Not included because the cost model has no unit for them: depository charges (NSDL ₹4 and CDSL ₹3.50 per debit since Oct 2024, below 0.01 bps on ₹1 crore) and the FINRA trading activity fee (per share, $0.000195 in 2026 and zero from Oct to Dec 2026).

## contract_spec.csv — futures contract terms (P12 T12.4)

`exchange, symbol, effective_from, effective_to, underlying (gold|silver|wti|natgas), unit, lot_size (in unit), quote_unit (currency / quantity the price refers to), purity (fineness), expiry_rule, delivery_rule, known_at, verified, source_url, notes`. Key: (`exchange`, `symbol`, `effective_from`). Contract value = price × lot size ÷ quoted quantity, both in the same unit. MCX terms change by contract month; `effective_from` is then the first day of the first affected month.

## expiry_calendar.csv — last trading day of each contract (P12 T12.4)

`exchange, symbol, contract_month (YYYY-MM), expiry_date, delivery_start, delivery_end, verified, source_url, notes`. **Generated**: do not edit by hand, run `python -m esw.reference.expiry` (rules and sources in its docstring; `--check` compares without writing). Covers NYMEX CL and NG, COMEX GC and SI for 2005–2027 and MCX GOLD and SILVER for 2007–2027. `delivery_start` to `delivery_end` is the delivery month for US contracts and the tender period plus the pay-in day for MCX. MCX rows are `verified = n` unless the date is printed in a circular that was read: the rule uses NSE/BSE holidays as a proxy for the MCX calendar, and `notes` marks the doubtful dates (5th on a holiday or a Saturday session). For GC and SI, `notes` separates the liquid (`main`) months from the serial ones.

## settlement_method.csv — how trades and contracts settle (P12 T12.4)

`exchange, segment, effective_from, effective_to, method, known_at, verified, source_url, notes`. Key: (`exchange`, `segment`, `effective_from`). `segment` is `cash_etf`, `cash_equity_t0_optional`, an MCX/COMEX/NYMEX symbol, or `all_deliverable`. Methods: `cash_t2`, `cash_t1`, `cash_t0_optional`; `both_option` (delivery only if both sides agree, otherwise cash at the due date rate); `compulsory_delivery`, with `_staggered_5d` or `_staggered_3d` when the length of the tender period is known; `due_date_rate_3day_average` (final settlement price rule); `physical_delivery` (US).

## series_catalogue.csv — market, underlying and FX series (§6.4)

`series_id, description, source_id, source_code, unit, frequency, publication_lag_days, tz, start_expected, notes`.

## calendar_overrides_in.csv — corrections to the preliminary India calendar

`date, is_trading (y|n), session_type, reason, apply (y|n), verified (y|n), source_url`. Used by `esw reference build-calendars` on top of the `exchange_calendars` XBOM sessions. A row is applied only when `apply = y`; NSE bhavcopy presence is the evidence. P05/P07 replace the India calendar with the bhavcopy-derived one.

## calendar_xath_sessions.csv — Athens trading days

One column `date`: days with Athens General Index (`GD.AT`, yfinance) data, used for the `XATH` calendar (Athens is not in `exchange_calendars`). The 29 Jun – 31 Jul 2015 closure appears as non-trading days.

## source_registry.csv — data sources and fallbacks (P01)

Built in P01; see `reports/data/source_probe_report.md`.

## calendar_holidays_in.csv — NSE trading holidays after the library's last year (I-025)

Weekday holidays from the exchange's yearly circular. Used for Indian days after 31 December 2026, which `exchange_calendars` does not know. **Add the new list every December**, when NSE publishes it; without it such days count as Monday to Friday, and past days are corrected from the daily price files.

| Column | Meaning |
|---|---|
| `date`, `name` | The holiday |
| `source_url`, `second_source` | NSE circular and BSE notice |
| `notes` | Muhurat trading and similar |

## calendar_events_in.csv — Indian gold-buying days and Union Budgets (P15 T15.4)

`event (akshaya_tritiya|dhanteras|union_budget), date, known_at, known_basis (almanac|custom|announced|assumed), verified, source_url, second_source, notes`. Festival dates come from almanacs, known years ahead, and are stamped 1 January of their year. Budget dates on the customary day (last working day of February to 2016, 1 February from 2018) are stamped 1 January too; the others carry the day they were announced (`announced`) or 14 days before the speech (`assumed`). Where the festival spans two days, the day on which the exchanges and the gold trade marked it is stored. Sources and doubts: `reports/data/india_calendar_sources.md`.

## wedding_season_in.csv — Hindu wedding season (P15 T15.4)

`start, end, season, start_rule, end_rule, known_at, source_url`. Computed from the positions of the sun and moon; an approximation of North Indian practice, not a list of wedding dates.
