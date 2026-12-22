"""AMFI daily NAV report parser (both layouts) and predecessor scheme codes (I-003, D-037). Offline."""

from pathlib import Path

import pandas as pd
import pytest

from esw.ingest import india
from esw.ingest import parsers as P

FX = Path(__file__).resolve().parents[1] / "fixtures" / "in_amfi_report"


def _parse(name: str) -> pd.DataFrame:
    return P.parse_amfi_nav_report((FX / name).read_bytes())


def test_old_layout_benchmark_gold_bees():
    df = _parse("amfi_report_20070320_trimmed.txt")
    gb = df[df["amfi_scheme_code"] == 105085].iloc[0]
    assert gb["nav"] == pytest.approx(944.0906)
    assert gb["date"] == pd.Timestamp("2007-03-20")
    assert gb["isin_growth"] is None  # no ISIN in AMFI files of 2007
    # an invalid Sale Price does not affect the NAV column
    assert df.loc[df["amfi_scheme_code"] == 104620, "nav"].iloc[0] == pytest.approx(10.1957)
    assert list(df.columns) == ["amfi_scheme_code", "scheme_name", "isin_growth", "isin_reinv", "nav", "date"]


def test_invalid_nav_and_trailing_spaces():
    df = _parse("amfi_report_20080107_trimmed.txt").set_index("amfi_scheme_code")
    assert pd.isna(df.loc[102340, "nav"])  # "N.A."
    assert df.loc[105085, "nav"] == pytest.approx(1093.9257)  # "1093.9257 " in the file


def test_old_layout_goldman_code_with_isin():
    df = _parse("amfi_report_20110822_trimmed.txt").set_index("amfi_scheme_code")
    assert df.loc[115744, "isin_growth"] == "INF732E01102"
    assert df.loc[115744, "nav"] == pytest.approx(2701.8420)


def test_new_layout_from_august_2025():
    df = _parse("amfi_report_20250825_trimmed.txt").set_index("amfi_scheme_code")
    assert df.loc[140088, "isin_growth"] == "INF204KB17I5"
    assert df.loc[140088, "nav"] == pytest.approx(82.5345)
    assert df.loc[151416, "scheme_name"] == "Mirae Asset Gold ETF"
    assert (df["date"] == pd.Timestamp("2025-08-25")).all()


def test_non_report_bytes_give_empty_frame():
    assert P.parse_amfi_nav_report(b"<html>No data</html>").empty


def test_predecessor_codes_join_the_current_instrument():
    codes = india.amfi_codes()
    assert codes[140088] == codes[115744] == codes[105085] == "IN:INF204KB17I5"  # GOLDBEES
    assert codes[115939] == codes[151961] == "IN:INF767K01SM1"  # IDBI Gold -> LIC MF Gold
    # R*Shares Gold ETF (107015) merged in Nov 2016 is a separate, excluded instrument, not a predecessor
    assert codes.get(107015) != "IN:INF204KB17I5"
    assert 105085 not in india.amfi_codes(predecessors=False)


def test_code_periods_clip_rows():
    periods = india.amfi_code_periods()
    gold = periods[periods["instrument_id"] == "IN:INF204KB17I5"].set_index("amfi_scheme_code")
    assert gold.loc[105085, "valid_from"] == pd.Timestamp("2007-03-16")
    assert gold.loc[115744, "valid_to"] == pd.Timestamp("2016-11-03")
    rows = pd.DataFrame(
        {
            "amfi_scheme_code": [105085, 105085, 115744, 140088, 140088, 106193],
            "instrument_id": ["IN:INF204KB17I5"] * 5 + ["IN:INF174KA1HJ8"],
            "date": pd.to_datetime(
                ["2011-08-18", "2011-08-22", "2011-08-22", "2016-11-04", "2016-11-07", "2007-07-30"]
            ),
            "nav": [1.0] * 6,
        }
    )
    kept = india.clip_to_periods(rows, periods)
    assert set(zip(kept["amfi_scheme_code"], kept["date"].dt.strftime("%Y-%m-%d"), strict=True)) == {
        (105085, "2011-08-18"),
        (115744, "2011-08-22"),
        (140088, "2016-11-07"),
        (106193, "2007-07-30"),  # instruments without a history row are not clipped
    }


def test_report_dates_before_the_amfi_api_and_listed_gaps():
    days = india.report_dates()
    gap = [d for d in days if d.year > 2009]
    assert gap[0] >= pd.Timestamp("2018-03-01").date() and gap[-1] <= pd.Timestamp("2018-07-06").date()
    days = [d for d in days if d.year <= 2009]
    assert days[0] >= pd.Timestamp("2007-01-01").date()
    assert days[-1] <= pd.Timestamp("2009-12-31").date()
    assert all(d.weekday() < 5 for d in days)
    assert pd.Timestamp("2007-03-16").date() in days  # first Gold BeES NAV
