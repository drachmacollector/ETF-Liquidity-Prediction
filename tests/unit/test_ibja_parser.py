"""P12 T12.5: IBJA page and PDF parsers, on trimmed copies of archived pages (tests/fixtures/ibja)."""

from pathlib import Path

import pandas as pd
import pytest

from esw.ingest import ibja

FIX = Path(__file__).parents[1] / "fixtures" / "ibja"


def _file(name: str) -> bytes:
    if not (FIX / name).exists():
        pytest.skip(f"{name}: IBJA pages are kept locally only (D-103)")
    return (FIX / name).read_bytes()


def _page(name: str, ts: str) -> tuple[pd.DataFrame, list[str]]:
    return ibja.parse_page(_file(name), ts)


def _get(df, metal, day, session, purity=999, origin=None):
    m = df.metal.eq(metal) & df.date.eq(pd.Timestamp(day)) & df.session.eq(session) & df.purity.eq(purity)
    if origin:
        m &= df.origin.eq(origin)
    return sorted(set(df.loc[m, "price_inr"]))


def test_2016_layout_calendar_block_today_block_and_history():
    df, notes = _page("home_2016.html", "20160128085947")
    assert not notes
    # today's block (28 Jan, 14:29 IST) has an AM price and no PM price yet
    assert _get(df, "gold", "2016-01-28", "AM") == [26890.0]
    assert _get(df, "silver", "2016-01-28", "AM") == [35320.0]
    assert _get(df, "gold", "2016-01-28", "PM") == []
    # the first block carries the calendar-box date and agrees with the history row of that date
    for session in ("AM", "PM"):
        b = _get(df, "gold", "2016-01-27", session, origin="block1")
        assert len(b) == 1 and b == _get(df, "gold", "2016-01-27", session, origin="history")
    # an empty cell stays in its column: this Saturday had a PM price only
    assert _get(df, "gold", "2015-09-26", "AM") == []
    assert _get(df, "gold", "2015-09-26", "PM") == [26755.0]
    assert _get(df, "silver", "2015-09-26", "PM") == [36210.0]


def test_block_heading_is_a_clock_so_the_history_table_dates_the_block():
    # saved 04:36 IST on 19 Jun 2018: the second block is headed "19 Jun 2018" but holds the 18 Jun prices
    df, notes = _page("home_2018_night.html", "20180618230603")
    assert not notes
    assert df.date.max() == pd.Timestamp("2018-06-18")
    assert _get(df, "gold", "2018-06-18", "PM", purity=995) == [30765.0]
    assert _get(df, "gold", "2018-06-06", "PM") == []


def test_2020_layout_ignores_the_commented_stale_date():
    df, notes = _page("home_2020.html", "20200424122126")
    assert not notes
    assert df.date.min() == pd.Timestamp("2020-04-22")  # not the commented-out 05 Feb 2020
    # both blocks agree with the dated history rows, which proves the block dates
    for day, origin, am, pm in [
        ("2020-04-23", "block1", 46265, 46536),
        ("2020-04-24", "block2", 46496, 46607),
    ]:
        assert (
            _get(df, "gold", day, "AM", origin=origin)
            == [am]
            == _get(df, "gold", day, "AM", origin="history")
        )
        assert (
            _get(df, "gold", day, "PM", origin=origin)
            == [pm]
            == _get(df, "gold", day, "PM", origin="history")
        )
    assert _get(df, "gold", "2020-04-24", "AM", purity=995) == [46310.0]
    assert set(df.purity) == {995, 999}


def test_2022_layout_dates_the_unlabelled_block_from_the_update_time():
    df, notes = _page("home_2022.html", "20220119135957")
    assert not notes
    assert _get(df, "gold", "2022-01-18", "PM") == [48122.0]
    assert _get(df, "gold", "2022-01-19", "PM") == [48250.0]
    assert _get(df, "silver", "2022-01-19", "AM") == [63004.0]


def test_unlabelled_block_is_reported_not_guessed():
    df, notes = _page("home_2022.html", "20220125060000")  # snapshot day differs from the update day
    assert set(df.date) == {pd.Timestamp("2022-01-18")}
    assert len(notes) == 1 and notes[0].startswith("undated block2")


def test_2023_page_before_todays_upload():
    df, notes = _page("home_2023_not_yet_uploaded.html", "20230120193000")
    assert not notes
    assert set(df.date) == {pd.Timestamp("2023-01-20")}
    assert _get(df, "gold", "2023-01-20", "PM") == [57050.0]


def test_2026_tabs_and_chart():
    df, _ = _page("home_2026.html", "20260111051051")
    assert _get(df, "gold", "2026-01-09", "AM", origin="tabs") == [137195.0]
    assert _get(df, "gold", "2026-01-09", "PM", purity=995) == [136573.0]
    assert _get(df, "silver", "2026-01-08", "PM") == [235826.0]
    assert _get(df, "gold", "2026-01-09", "PM", origin="chart") == [137122.0]


def test_pdf_rows_holidays_and_missing_pm():
    df, notes = ibja.parse_pdf_text(_file("pdf_30days.txt").decode())
    assert not notes
    assert _get(df, "gold", "2026-11-16", "PM") == [134971.0]
    assert _get(df, "gold", "2026-11-16", "PM", purity=995) == [134431.0]
    assert _get(df, "silver", "2026-11-16", "AM") == [169280.0]
    assert _get(df, "gold", "2026-11-10", "AM") == [142420.0]
    assert _get(df, "gold", "2026-11-10", "PM") == []
    assert not df.date.isin(pd.to_datetime(["2026-11-08", "2026-11-09", "2026-11-15"])).any()


def test_pdf_2015_columns_and_single_session_rows():
    text = (
        "23-Dec-15 25360 25345 25210 25195 23230 23216 34430 34460\n"
        "12-Nov-15 25721 25571 23560 35001\n"  # PM only, but the text alone does not say so
        "11-Nov-15\n"
    )
    df, notes = ibja.parse_pdf_text(text)
    assert set(df.date) == {pd.Timestamp("2015-12-23")}
    assert _get(df, "silver", "2015-12-23", "PM") == [34460.0]
    assert _get(df, "gold", "2015-12-23", "PM", purity=995) == [25195.0]
    assert len(notes) == 1 and "2015-11-12" in notes[0]
    # six numbers in the newest row: issued before the PM fixing
    today, _ = ibja.parse_pdf_text("08-Oct-18 31315 31165 28685 23486 18319 38180\n")
    numeric, _ = ibja.parse_pdf_text("01-09-26 154798 153183 154178 152570 1 1 1 1 1 1 235488 230419\n")
    assert set(numeric.date) == {pd.Timestamp("2026-09-01")}  # one 2026 PDF prints dd-mm-yy
    assert set(today.session) == {"AM"} and _get(today, "silver", "2018-10-08", "AM") == [38180.0]


def test_pdf_page_breaks_short_days_and_a_mistyped_year():
    row = " 31900 32080 31775 31955 29220 29385 23925 34060 18662 18767 37710 37970"
    text = f"20-Mar-19{row}\n\f19-Mar-20{row}\n18-Mar-19{row}\n17-Mar-19 SUN\n16-Mar-19 SAT\n"
    df, notes = ibja.parse_pdf_text(text)
    assert sorted(set(df.date)) == list(pd.to_datetime(["2019-03-18", "2019-03-19", "2019-03-20"]))
    assert len(notes) == 1 and "corrected to 2019-03-19" in notes[0]
    df, notes = ibja.parse_pdf_text(f"02-Feb-21{row}\n1-Feb-21{row}\n31-Jan-21 SUN\n")
    assert not notes and df.date.min() == pd.Timestamp("2021-02-01")


def test_resolve_keeps_the_majority_and_reports_the_conflict():
    def ob(price, path):
        d = pd.Timestamp("2016-01-04")
        return ("gold", d, "AM", price, 999, "history", "s", path)

    cols = [*ibja.ROW_COLS, "source_id", "raw_path"]
    obs = pd.DataFrame([ob(100.0, "a"), ob(100.0, "b"), ob(100.0, "b"), ob(101.0, "c")], columns=cols)
    df, clash = ibja.resolve(obs)
    assert df.price_inr.tolist() == [100.0] and df.raw_path.tolist() == ["a"]
    assert clash.set_index("price_inr").n_files.to_dict() == {100.0: 2, 101.0: 1}
    assert clash.set_index("price_inr").chosen.to_dict() == {100.0: True, 101.0: False}
    tie, _ = ibja.resolve(obs.iloc[[0, 3]])
    assert tie.price_inr.tolist() == [101.0]  # tie: the newest file, because IBJA corrects old rows


@pytest.mark.parametrize("cell", ["", "NA", "-", "0", "12"])
def test_price_rejects_non_prices(cell):
    assert ibja._price(cell) is None


def test_wanted_takes_every_copy_of_the_overwritten_pdf_and_one_per_named_issue():
    base, named = (
        "http://ibjarates.com/ratespdf/Rate.pdf",
        "https://ibjarates.com/UploadedFiles/30DaysPdf/a.pdf",
    )
    rows = [["20210310124221", base, "1"], ["20210325154835", base, "1"], ["20260101000000", named, "1"]]
    rows += [
        ["20260102000000", named + "?utm_source=x", "1"],
        ["20260103000000", "https://x/holidays.pdf", "1"],
    ]
    assert [ts for ts, _ in ibja._wanted("pdf", rows)] == [
        "20210310124221",
        "20210325154835",
        "20260101000000",
    ]
    day = [["20220301050000", "u", "1"], ["20220301140000", "u", "1"], ["20220302050000", "u", "1"]]
    assert [ts for ts, _ in ibja._wanted("home_all", day)] == ["20220301140000"]


def test_pdf_reader_is_found_beside_git_when_not_on_the_path(tmp_path, monkeypatch):
    """A Windows task has git on its PATH, but not the folder with pdftotext."""
    from esw.ingest import ibja

    git, reader = tmp_path / "Git/cmd/git.exe", tmp_path / "Git/mingw64/bin/pdftotext.exe"
    for p in (git, reader):
        p.parent.mkdir(parents=True)
        p.touch()
    monkeypatch.setattr(ibja.shutil, "which", lambda n: str(git) if n == "git" else None)
    assert ibja._pdftotext() == str(reader.resolve())
    reader.unlink()
    assert ibja._pdftotext() is None
