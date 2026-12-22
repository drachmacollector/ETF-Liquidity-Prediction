"""Pandera schemas for the hand-built reference tables (P02 T02.10).

Tables are stored as UTF-8 CSV in `reference/`. `esw.reference.loaders.load()` reads them as strings,
converts types with `TYPES`, and validates them with `SCHEMAS`. Row-level rules that pandera's
column checks cannot express (e.g., `source_url` required when `include` is true) are wide checks.
"""

from __future__ import annotations

import pandas as pd
import pandera.pandas as pa
from pandera.pandas import Check, Column, DataFrameSchema

US_GROUPS = ["US_COMM_PHYS", "US_COMM_FUT", "US_BOND", "US_INTL", "US_CTRL"]
IN_GROUPS = ["IN_GOLD", "IN_SILVER", "IN_INTL", "IN_DEBT", "IN_CTRL"]
LEGAL_FORMS = ["open_end", "uit", "grantor_trust", "commodity_pool", "etn"]
YNU = ["y", "n", "unknown"]
YN = ["y", "n"]
NAV_BASES = [
    "us_close_16et",
    "lbma_pm",
    "lbma_silver_noon",
    "futures_settle",
    "foreign_close",
    "evaluated_bond",
    "in_import_parity",
    "in_domestic_spot",
    "in_close",
]
EXCHANGES = ["NSE", "BSE", "NYSEARCA", "NYSE", "NASDAQ", "CBOE"]
CA_TYPES = ["split", "reverse_split", "consolidation", "unit_split", "bonus"]
APPLIES_TO = ["price", "nav", "both"]
BAND_GROUPS = ["gold_silver", "equity_debt", "overnight", "liquid", "international"]
BASE_RULES = ["t2_nav", "t1_nav", "t1_vwap30"]
SESSION_TYPES = ["regular", "special", "half"]
FUTURES_EXCHANGES = ["MCX", "COMEX", "NYMEX"]
UNDERLYINGS = ["gold", "silver", "wti", "natgas"]
# Cost vocabulary: the contract of `esw.trading.costs` (a unit test keeps the two in step)
COST_ITEMS = [
    "brokerage",
    "exchange_txn",
    "sebi_fee",
    "clearing_fee",
    "ipft",
    "stamp_duty",
    "stt",
    "ctt",
    "commission",
    "sec_fee",
    "futures_fee",
    "gst",
    "margin_rate",
    "borrow_fee",
    "funding_rate",
]
COST_ITEMS_WITHOUT_SIDE = ["gst", "margin_rate"]
COST_UNITS = ["bps", "pct", "frac", "per_lakh", "per_crore", "per_contract"]
COST_INSTRUMENT_TYPES = ["etf_commodity", "etf_equity", "etf_debt", "commodity_future", "all"]
SETTLEMENT_METHODS = [
    "cash_t2",
    "cash_t1",
    "cash_t0_optional",
    "due_date_rate_3day_average",
    "both_option",
    "compulsory_delivery",
    "compulsory_delivery_staggered_5d",
    "compulsory_delivery_staggered_3d",
    "physical_delivery",
]

# column -> kind, used by loaders to convert the string CSV
TYPES: dict[str, dict[str, str]] = {
    "instruments_us": {
        "listing_date": "date",
        "delisting_date": "date",
        "include": "bool",
        "verified_on": "date",
    },
    "instruments_in": {
        "amfi_scheme_code": "Int64",
        "is_mirae": "bool",
        "listing_date": "date",
        "inception_date": "date",
        "creation_unit_units": "float",
        "include": "bool",
        "verified_on": "date",
    },
    "symbol_history": {"valid_from": "date", "valid_to": "date"},
    "nav_clock": {"effective_from": "date", "effective_to": "date"},
    "corporate_actions_manual": {"ex_date": "date", "ratio": "float"},
    "duty_india": {
        "effective_from": "date",
        "effective_to": "date",
        "specific_inr": "float",
        "bcd_pct": "float",
        "aidc_pct": "float",
        "sws_pct": "float",
        "other_pct": "float",
        "total_pct": "float",
    },
    "band_regimes_india": {
        "effective_from": "date",
        "effective_to": "date",
        "band_init_pct": "float",
        "flex_step_pct": "float",
        "flex_max": "float",
    },
    "series_catalogue": {"publication_lag_days": "int", "start_expected": "date"},
    "calendar_overrides_in": {"date": "date"},
    "calendar_events_in": {"date": "date", "known_at": "date"},
    "wedding_season_in": {"start": "date", "end": "date", "known_at": "date"},
    "amfi_code_history": {"amfi_scheme_code": "int", "valid_from": "date", "valid_to": "date"},
    "cost_schedule": {
        "effective_from": "date",
        "effective_to": "date",
        "value": "float",
        "known_at": "date",
    },
    "contract_spec": {
        "effective_from": "date",
        "effective_to": "date",
        "lot_size": "float",
        "known_at": "date",
    },
    "expiry_calendar": {"expiry_date": "date", "delivery_start": "date", "delivery_end": "date"},
    "settlement_method": {"effective_from": "date", "effective_to": "date", "known_at": "date"},
}


def _nonempty(s: pd.Series) -> pd.Series:
    return s.fillna("").astype(str).str.strip() != ""


def _source_when(flag_col: str, flag_true) -> Check:
    def check(df: pd.DataFrame) -> pd.Series:
        need = df[flag_col] == flag_true
        return ~need | _nonempty(df["source_url"])

    return Check(check, element_wise=False, error=f"source_url required when {flag_col} = {flag_true}")


def _reason_when_excluded() -> Check:
    return Check(
        lambda df: df["include"] | _nonempty(df["exclude_reason"]),
        element_wise=False,
        error="exclude_reason required when include = false",
    )


def _ordered(start: str, end: str, strict: bool = False) -> Check:
    def check(df: pd.DataFrame) -> pd.Series:
        ok = df[end].isna() | df[start].isna()
        return ok | ((df[start] < df[end]) if strict else (df[start] <= df[end]))

    return Check(check, element_wise=False, error=f"{start} must be {'<' if strict else '<='} {end}")


def _unique(cols: list[str]) -> Check:
    return Check(
        lambda df: ~df.duplicated(subset=cols, keep=False), element_wise=False, error=f"duplicate key {cols}"
    )


DATE = pa.DateTime
OPT_STR = Column(str, nullable=True, required=True)

SCHEMAS: dict[str, DataFrameSchema] = {
    "instruments_us": DataFrameSchema(
        {
            "instrument_id": Column(str, Check.str_matches(r"^US:[A-Z.]+$"), unique=True),
            "market": Column(str, Check.equal_to("US")),
            "ticker": Column(str, unique=True),
            "isin": Column(str, Check.str_matches(r"^US[0-9A-Z]{9}[0-9]$"), nullable=True),
            "cusip": Column(str, Check.str_length(9, 9), nullable=True),
            "name": Column(str),
            "issuer": Column(str),
            "group": Column(str, Check.isin(US_GROUPS)),
            "subgroup": Column(str),
            "underlying": Column(str),
            "legal_form": Column(str, Check.isin(LEGAL_FORMS)),
            "rule_6c11": Column(str, Check.isin(YNU)),
            "listing_date": Column(DATE),
            "delisting_date": Column(DATE, nullable=True),
            "currency": Column(str, Check.equal_to("USD")),
            "nav_source_id": Column(str),
            "px_source_id": Column(str),
            "shares_source_id": Column(str, nullable=True),
            "include": Column(bool),
            "exclude_reason": Column(str, nullable=True),
            "notes": Column(str, nullable=True),
            "source_url": Column(str, nullable=True),
            "verified_by": Column(str),
            "verified_on": Column(DATE),
        },
        checks=[
            _source_when("include", True),
            _reason_when_excluded(),
            _ordered("listing_date", "delisting_date"),
        ],
        strict=False,
    ),
    "instruments_in": DataFrameSchema(
        {
            "instrument_id": Column(str, Check.str_matches(r"^IN:IN[FE][0-9A-Z]{9}$"), unique=True),
            "market": Column(str, Check.equal_to("IN")),
            "isin": Column(str, Check.str_matches(r"^IN[FE][0-9A-Z]{9}$"), unique=True),
            "amfi_scheme_code": Column("Int64", nullable=True),
            "name": Column(str),
            "issuer": Column(str),
            "is_mirae": Column(bool),
            "group": Column(str, Check.isin(IN_GROUPS)),
            "subgroup": Column(str, nullable=True),
            "underlying": Column(str, nullable=True),
            "benchmark_name": Column(str, nullable=True),
            "nse_symbol_current": Column(str, nullable=True),
            "bse_code": Column(str, nullable=True),
            "listing_date": Column(DATE, nullable=True),
            "inception_date": Column(DATE, nullable=True),
            "creation_unit_units": Column(float, nullable=True),
            "include": Column(bool),
            "exclude_reason": Column(str, nullable=True),
            "notes": Column(str, nullable=True),
            "source_url": Column(str, nullable=True),
            "verified_by": Column(str),
            "verified_on": Column(DATE),
        },
        checks=[
            _source_when("include", True),
            _reason_when_excluded(),
            Check(
                lambda df: ~df["include"] | df["amfi_scheme_code"].notna(),
                element_wise=False,
                error="included Indian instruments need an AMFI scheme code",
            ),
        ],
        strict=False,
    ),
    "symbol_history": DataFrameSchema(
        {
            "instrument_id": Column(str, Check.str_matches(r"^(US|IN):")),
            "exchange": Column(str, Check.isin(EXCHANGES)),
            "symbol": Column(str),
            "isin": Column(str, nullable=True),
            "valid_from": Column(DATE, nullable=True),
            "valid_to": Column(DATE, nullable=True),
            "source_url": Column(str),
        },
        checks=[_unique(["instrument_id", "exchange", "valid_from"]), _ordered("valid_from", "valid_to")],
        strict=False,
    ),
    "nav_clock": DataFrameSchema(
        {
            "instrument_id": Column(str, Check.str_matches(r"^(US|IN):")),
            "effective_from": Column(DATE),
            "effective_to": Column(DATE, nullable=True),
            "nav_basis": Column(str, Check.isin(NAV_BASES)),
            "valuation_time_local": Column(str, Check.str_matches(r"^\d{2}:\d{2}$"), nullable=True),
            "valuation_tz": Column(str, nullable=True),
            "source_url": Column(str),
            "notes": Column(str, nullable=True),
        },
        checks=[_unique(["instrument_id", "effective_from"]), _ordered("effective_from", "effective_to")],
        strict=False,
    ),
    "corporate_actions_manual": DataFrameSchema(
        {
            "instrument_id": Column(str, Check.str_matches(r"^(US|IN):")),
            "ex_date": Column(DATE),
            "type": Column(str, Check.isin(CA_TYPES)),
            "ratio": Column(float, Check.gt(0)),
            "applies_to": Column(str, Check.isin(APPLIES_TO)),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str, nullable=True),
            "notes": Column(str, nullable=True),
        },
        checks=[_unique(["instrument_id", "ex_date", "type", "applies_to"]), _source_when("verified", "y")],
        strict=False,
    ),
    "duty_india": DataFrameSchema(
        {
            "metal": Column(str, Check.isin(["gold", "silver"])),
            "effective_from": Column(DATE),
            "effective_to": Column(DATE, nullable=True),
            "bcd_pct": Column(float, Check.in_range(0, 100), nullable=True),
            "aidc_pct": Column(float, Check.in_range(0, 100), nullable=True),
            "sws_pct": Column(float, Check.in_range(0, 100), nullable=True),
            "other_pct": Column(float, Check.in_range(0, 100), nullable=True),
            "total_pct": Column(float, Check.in_range(0, 100), nullable=True),
            "specific_inr": Column(float, Check.in_range(0, 5000), nullable=True),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str, nullable=True),
            "notes": Column(str, nullable=True),
        },
        checks=[
            _unique(["metal", "effective_from"]),
            _ordered("effective_from", "effective_to"),
            _source_when("verified", "y"),
            Check(
                lambda df: (df["verified"] == "n") | (df["total_pct"].notna() ^ df["specific_inr"].notna()),
                element_wise=False,
                error="verified rows need either total_pct or specific_inr",
            ),
        ],
        strict=False,
    ),
    "band_regimes_india": DataFrameSchema(
        {
            "market": Column(str, Check.equal_to("IN")),
            "exchange": Column(str, Check.isin(["NSE", "BSE"])),
            "group": Column(str, Check.isin(BAND_GROUPS)),
            "effective_from": Column(DATE),
            "effective_to": Column(DATE, nullable=True),
            "base_rule": Column(str, Check.isin(BASE_RULES)),
            "band_init_pct": Column(float, Check.gt(0)),
            "flex_step_pct": Column(float, nullable=True),
            "flex_max": Column(float, nullable=True),
            "cooling_off_note": Column(str, nullable=True),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str, nullable=True),
        },
        checks=[
            _unique(["market", "exchange", "group", "effective_from"]),
            _ordered("effective_from", "effective_to"),
            _source_when("verified", "y"),
        ],
        strict=False,
    ),
    "series_catalogue": DataFrameSchema(
        {
            "series_id": Column(str, unique=True),
            "description": Column(str),
            "source_id": Column(str),
            "source_code": Column(str),
            "unit": Column(str),
            "frequency": Column(str),
            "publication_lag_days": Column(int, Check.ge(0)),
            "tz": Column(str),
            "start_expected": Column(DATE, nullable=True),
            "notes": Column(str, nullable=True),
        },
        strict=False,
    ),
    "calendar_overrides_in": DataFrameSchema(
        {
            "date": Column(DATE, unique=True),
            "is_trading": Column(str, Check.isin(YN)),
            "session_type": Column(str, Check.isin(SESSION_TYPES), nullable=True),
            "reason": Column(str),
            "apply": Column(str, Check.isin(YN)),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str),
        },
        strict=False,
    ),
    "calendar_events_in": DataFrameSchema(
        {
            "event": Column(str, Check.isin(["akshaya_tritiya", "dhanteras", "union_budget"])),
            "date": Column(DATE),
            "known_at": Column(DATE),
            "known_basis": Column(str, Check.isin(["almanac", "custom", "announced", "assumed"])),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str),
            "second_source": Column(str, nullable=True),
            "notes": Column(str, nullable=True),
        },
        checks=[_unique(["event", "date"]), _ordered("known_at", "date"), _source_when("verified", "y")],
        strict=False,
    ),
    "wedding_season_in": DataFrameSchema(
        {
            "start": Column(DATE, unique=True),
            "end": Column(DATE),
            "season": Column(str, Check.isin(["winter", "summer", "autumn"])),
            "start_rule": Column(str),
            "end_rule": Column(str),
            "known_at": Column(DATE),
            "source_url": Column(str),
        },
        checks=[_ordered("start", "end"), _ordered("known_at", "start")],
        strict=False,
    ),
    "amfi_code_history": DataFrameSchema(
        {
            "instrument_id": Column(str, Check.str_matches(r"^IN:")),
            "amfi_scheme_code": Column(int, Check.gt(0), unique=True),
            "scheme_name_at_source": Column(str),
            "isin_at_source": Column(str, nullable=True),
            "valid_from": Column(DATE),
            "valid_to": Column(DATE, nullable=True),
            "link_evidence": Column(str),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str),
            "notes": Column(str, nullable=True),
        },
        checks=[_unique(["instrument_id", "valid_from"]), _ordered("valid_from", "valid_to")],
        strict=False,
    ),
    "cost_schedule": DataFrameSchema(
        {
            "market": Column(str, Check.isin(["IN", "US"])),
            "item": Column(str, Check.isin(COST_ITEMS)),
            "instrument_type": Column(str, Check.isin(COST_INSTRUMENT_TYPES)),
            "effective_from": Column(DATE),
            "effective_to": Column(DATE, nullable=True),
            "value": Column(float, Check.ge(0)),
            "unit": Column(str, Check.isin(COST_UNITS)),
            "side": Column(str, Check.isin(["buy", "sell", "both"]), nullable=True),
            "known_at": Column(DATE, nullable=True),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str, nullable=True),
            "notes": Column(str),
        },
        checks=[
            _unique(["market", "item", "instrument_type", "side", "effective_from"]),
            _ordered("effective_from", "effective_to"),
            _source_when("verified", "y"),
            Check(
                lambda df: df["side"].notna() | df["item"].isin(COST_ITEMS_WITHOUT_SIDE),
                element_wise=False,
                error="turnover items need a side",
            ),
            Check(
                lambda df: (df["verified"] == "n") | df["known_at"].notna(),
                element_wise=False,
                error="verified rows need known_at",
            ),
        ],
        strict=False,
    ),
    "contract_spec": DataFrameSchema(
        {
            "exchange": Column(str, Check.isin(FUTURES_EXCHANGES)),
            "symbol": Column(str),
            "effective_from": Column(DATE),
            "effective_to": Column(DATE, nullable=True),
            "underlying": Column(str, Check.isin(UNDERLYINGS)),
            "unit": Column(str, Check.isin(["gram", "kg", "troy_oz", "barrel", "mmbtu"])),
            "lot_size": Column(float, Check.gt(0)),
            "quote_unit": Column(str, Check.str_matches(r"^(INR|USD)/\d+(g|kg|oz|bbl|mmbtu)$")),
            "purity": Column(str, Check.isin(["995", "999"]), nullable=True),
            "expiry_rule": Column(str),
            "delivery_rule": Column(str),
            "known_at": Column(DATE, nullable=True),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str, nullable=True),
            "notes": Column(str, nullable=True),
        },
        checks=[
            _unique(["exchange", "symbol", "effective_from"]),
            _ordered("effective_from", "effective_to"),
            _source_when("verified", "y"),
        ],
        strict=False,
    ),
    "expiry_calendar": DataFrameSchema(
        {
            "exchange": Column(str, Check.isin(FUTURES_EXCHANGES)),
            "symbol": Column(str),
            "contract_month": Column(str, Check.str_matches(r"^\d{4}-(0[1-9]|1[0-2])$")),
            "expiry_date": Column(DATE),
            "delivery_start": Column(DATE),
            "delivery_end": Column(DATE),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str),
            "notes": Column(str, nullable=True),
        },
        checks=[
            _unique(["exchange", "symbol", "contract_month"]),
            _unique(["exchange", "symbol", "expiry_date"]),
            _ordered("delivery_start", "delivery_end"),
        ],
        strict=False,
    ),
    "settlement_method": DataFrameSchema(
        {
            "exchange": Column(str, Check.isin([*FUTURES_EXCHANGES, "NSE", "BSE"])),
            "segment": Column(str),
            "effective_from": Column(DATE),
            "effective_to": Column(DATE, nullable=True),
            "method": Column(str, Check.isin(SETTLEMENT_METHODS)),
            "known_at": Column(DATE, nullable=True),
            "verified": Column(str, Check.isin(YN)),
            "source_url": Column(str, nullable=True),
            "notes": Column(str, nullable=True),
        },
        checks=[
            _unique(["exchange", "segment", "effective_from"]),
            _ordered("effective_from", "effective_to"),
            _source_when("verified", "y"),
        ],
        strict=False,
    ),
}
