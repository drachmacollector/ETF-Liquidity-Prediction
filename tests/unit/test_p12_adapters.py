"""P12: MCX bhavcopy, T-bill and CFTC parsers, and their release clocks."""

import io
import zipfile

import pandas as pd
import pytest

from esw.curate import pit
from esw.ingest import cftc, mcx, rates_in

WEB = b"""Date,Instrument Name,Symbol,Expiry Date,Option Type,Strike Price,Open,High,Low,Close,Previous Close,Volume(Lots),Volume(In 000's),Value(Lacs),Open Interest(Lots)
05/01/2023,FUTCOM,GOLD   ,03FEB2023,-,0,"55,000.00",55100,54900,55050,54990,1200,,6606,9000
05/01/2023,FUTCOM,SILVER,03MAR2023,-,0,0,0,0,69000,69000,0,,0,12
05/01/2023,OPTFUT,GOLD,25JAN2023,CE,55000,10,11,9,10,9,5,,1,4
05/01/2023,FUTCOM,CRUDEOIL,19JAN2023,-,0,6000,6100,5900,6050,6000,10,,1,4
"""


def test_mcx_parser_keeps_metal_futures_only():
    d = mcx.parse_bhavcopy(WEB)
    assert d["contract_id"].tolist() == ["MCX:GOLD:2023-02-03", "MCX:SILVER:2023-03-03"]
    g, s = d.iloc[0], d.iloc[1]
    assert g["date"] == pd.Timestamp("2023-01-05")  # DD/MM/YYYY, not 1 May
    assert (g["open"], g["settle"], g["volume"], g["open_interest"]) == (55000.0, 55050.0, 1200, 9000)
    assert pd.isna(s["open"]) and s["settle"] == 69000  # 0 means "no trade", the settlement still exists


def test_mcx_parser_rejects_other_tables():
    with pytest.raises(ValueError, match="not an MCX bhavcopy"):
        mcx.parse_bhavcopy(b"a,b\n1,2\n")


def test_tbill_parser():
    raw = b"date,91-day T-bill: cut-off yield,other\n2013-01-02,8.1,1\n2013-01-09,,1\n"
    d = rates_in.parse_tbill(raw)
    assert d["value"].tolist() == [8.1]


def test_cot_parser_and_release_clock():
    cols = [
        "CFTC_Contract_Market_Code", "Report_Date_as_YYYY-MM-DD", "Open_Interest_All",
        "M_Money_Positions_Long_All", "M_Money_Positions_Short_All", "Prod_Merc_Positions_Long_All",
        "Prod_Merc_Positions_Short_All",
    ]  # fmt: skip
    txt = ",".join(cols) + "\n088691,2019-12-24,100,40,10,5,20\n000000,2019-12-24,1,1,1,1,1\n"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("f.txt", txt)
    d = cftc.parse_cot(buf.getvalue())
    assert d["market"].tolist() == ["gold"] and d["mm_long"].iloc[0] == 40
    rel = cftc.release_date(pd.Series(pd.to_datetime(["2019-06-04", "2019-12-24", "2019-01-08"])))
    # normal Friday; pushed by Christmas; government shutdown backlog
    assert rel.dt.strftime("%Y-%m-%d").tolist() == ["2019-06-07", "2019-12-30", "2019-03-08"]
    assert str(pit.cot_known_at(rel).iloc[0]) == "2019-06-07 19:30:00+00:00"


def test_indian_clocks():
    d = pd.Series(pd.to_datetime(["2023-01-05", "2023-01-05"]))
    assert str(pit.mcx_known_at(d).iloc[0]) == "2023-01-05 19:00:00+00:00"  # 00:30 IST next day
    k = pit.ibja_known_at(d, pd.Series(["AM", "PM"]))
    assert [str(x)[11:16] for x in k] == ["07:00", "12:00"]
    assert str(pit.tbill_known_at(d).iloc[0])[11:16] == "13:30"


def test_px_corrections_touch_only_the_listed_bar():
    from esw.config import get_settings
    from esw.curate.build import correct_px

    px = pd.DataFrame(
        {
            "instrument_id": "US:CORN",
            "date": pd.to_datetime(["2014-01-09", "2014-01-10"]),
            "open": [30.35, 24.56],
            "high": [30.35, 25.18],
            "low": [29.66, 24.27],
            "close": [29.94, 25.09],
        }
    )
    out = correct_px(px, get_settings())
    assert out["close"].tolist() == [29.94, 31.16]
    assert out["open"].notna().tolist() == [True, False]


def test_mcx_activity_report_checks_the_contract_files():
    head = "".join(
        f"<th>{c}</th>"
        for c in (
            "Instrument",
            "Date",
            "Segment",
            "Commodity",
            "Traded Contract (Lots)",
            "Total Value (Lakhs)",
        )
    )
    row = "<td>FUTCOM</td><td>05 Jan 2023</td><td>BULLION</td><td>GOLD</td><td>1250</td><td>68812.5</td>"
    raw = f"<table><thead><tr>{head}</tr></thead><tbody><tr>{row}</tr></tbody></table>".encode()
    assert mcx.is_activity(raw)
    a = mcx.parse_activity(raw)
    c = mcx.check_activity(mcx.parse_bhavcopy(WEB), a).iloc[0]
    assert c["lots_ratio"] == pytest.approx(1200 / 1250)
    assert c["vwap"] == pytest.approx(55050.0) and c["vwap_in_range"]
