"""P12 (T12.3, T12.6, OQ-35): new rate and spot series, Teucrium and abrdn NAV, SLV-implied silver (offline)."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from esw.config import find_repo_root
from esw.ingest import slv_ounces as S
from esw.ingest import us_issuers as U
from esw.ingest.market import SERIES

FX = Path(__file__).resolve().parents[1] / "fixtures"
NEW = ["ust3m", "sofr", "fedfunds", "tips10y", "breakeven10y", "wti_spot", "hh_spot"]


def test_new_series_match_the_catalogue():
    cat = pd.read_csv(find_repo_root() / "reference" / "series_catalogue.csv").set_index("series_id")
    for sid in NEW:
        source, code, unit, tz, lag, _ = SERIES[sid]
        row = cat.loc[sid]
        assert (row.source_id, row.source_code, row.unit, row.tz) == (source, code, unit, tz)
        assert row.publication_lag_days == lag


def test_eia_spot_lag_covers_the_weekly_release():
    # a Wednesday price is first published in the following Wednesday's release
    price_day, release = pd.Timestamp("2026-12-09"), pd.Timestamp("2026-12-16")
    for sid in ("wti_spot", "hh_spot"):
        assert price_day + pd.offsets.BDay(SERIES[sid][4]) > release


def test_teucrium_csv_is_not_split_adjusted():
    raw = (FX / "us_iss_teucrium" / "TZ_Combined_Daily_trimmed.csv").read_bytes()
    weat = U.parse_teucrium_csv(raw, "WEAT").set_index("date")
    assert len(weat) == 4 and len(U.parse_teucrium_csv(raw, "CORN")) == 3
    before, after = weat.loc["2025-11-24"], weat.loc["2025-11-25"]
    assert after.nav / before.nav == pytest.approx(5, rel=0.02)
    assert after.issuer_close / before.issuer_close == pytest.approx(5, rel=0.02)
    assert ((weat.issuer_close / weat.nav - 1) * 1e4 - weat.issuer_prem_bps).abs().max() < 1


def _abrdn():
    folder = FX / "us_iss_abrdn"
    index = U.parse_abrdn_nav_index((folder / "SIVR_nav_index_trimmed.json").read_bytes())
    return index, U.parse_sec_nav((folder / "SIVR_sec_nav_trimmed.json").read_bytes())


def test_abrdn_index_scaled_to_sec_nav():
    index, sec = _abrdn()
    assert index["nav_index"].iloc[0] == 100 and sec["date"].is_unique
    scale, anchors = U.abrdn_nav_scale(index, sec)
    assert scale == pytest.approx(0.1378, abs=0.0002)  # silver was 13.78 USD on the listing day
    by_date = anchors.set_index("date")["err_bps"].abs()
    assert by_date["2015-12-31"] < 10 and by_date["2021-12-31"] < 10


def test_abrdn_anchor_needs_the_last_business_day():
    index, sec = _abrdn()
    # 2019-06-30 is a Sunday: matched to Friday's index value; without that value there is no anchor
    assert pd.Timestamp("2019-06-28") in set(U.abrdn_nav_scale(index, sec)[1]["date"])
    fewer = index[index["date"] != "2019-06-28"]
    assert not U.abrdn_nav_scale(fewer, sec)[1]["date"].between("2019-06-01", "2019-07-05").any()


def test_abrdn_chart_request_uses_page_values():
    share, inv = {"id": "s1"}, {"countryCode": "USA", "investorType": "1,4", "jurisdiction": "Live"}
    ctx = {
        "language": "en-US",
        "site": {"name": "Investor"},
        "fundsConfiguration": {"countryInvestors": inv | {"literatureAuthorization": "1"}},
    }
    fund = {
        "selectedShareclass": share,
        "assetClassId": "Alternatives",
        "id": "f1",
        "correlationFundRangeID": "r1",
        "fundRangeName": "Exchange Traded Fund",
        "name": "Fund",
    }
    page = {"layout": {"sitecore": {"context": ctx}}, "pageData": {"fundDetailsData": fund}}
    html = f'<script id="__NEXT_DATA__" type="application/json">{json.dumps({"props": {"pageProps": {"page": page}}})}</script>'
    body = U.abrdn_chart_request(html.encode())
    assert (body["shareClass"], body["fund"], body["countryInvestors"]) == ("s1", "f1", inv)
    with pytest.raises(ValueError):
        U.abrdn_chart_request(b"<html></html>")


TEXT_2015 = (
    "Period Total Number of Shares Redeemed Average Ounces of Silver Per Share "
    "10/01/15 to 10/31/15 7,150,000 0.9538 11/01/15 to 11/30/15 — — "
    "12/01/15 to 12/31/15 7,150,000 0.9529 Total 14,300,000 0.9534 Item 6. "
    "Shares issued and outstanding (c) 333,550,000 344,000,000 Net asset value per Share "
    "Ending balance 317,934.9 $ 5,979,252 $ 4,393,861 $ (212,156 ) "
    "December 31, 2014 Ending balance 329,564.2 $ 6,386,750"
)


def test_10k_ounces_months_and_balance():
    d = S.parse_10k_ounces(TEXT_2015, pd.Timestamp("2015-12-31"))
    months = d[d["measure"] == "redemption_month"]
    assert months["ounces_reported"].tolist() == [0.9538, 0.9529]  # the empty month is skipped
    assert months["date"].dt.month.tolist() == [10, 12]
    balance = d[d["measure"] == "year_end_balance"].iloc[0]  # reported in thousands of ounces
    assert balance.ounces_reported == pytest.approx(317_934_900 / 333_550_000)


def test_10k_quarter_total_row_is_not_a_month():
    text = (
        "Total Number of Shares Redeemed Average Price Per Share (ounces of silver) 10/01/07 to 10/31/07 — — "
        "12/01/07 to 12/31/07 1,800,000 9.91715 10/01/07 to 12/31/07 1,800,000 9.91715"
    )
    d = S.parse_10k_ounces(text, pd.Timestamp("2007-12-31"))
    assert d["date"].tolist() == [pd.Timestamp("2007-12-15")] and d["ounces_reported"].tolist() == [9.91715]


def test_decay_fit_ignores_rows_after_the_fit_end():
    dates = pd.date_range("2008-12-15", "2025-12-15", freq="365D")
    t = pd.DataFrame({"date": dates, "measure": "redemption_month"})
    t["ounces_per_share"] = np.exp(-0.005 * S._years(t["date"]))
    t.loc[t["date"] > S.FIT_END, "ounces_per_share"] = 0.5
    a, b = S.fit_decay(t)
    assert a == pytest.approx(0, abs=1e-9) and b == pytest.approx(-0.005)


def test_slv_ounces_table_follows_the_sponsor_fee():
    table = S.load_ounces()
    params = S.fit_decay(table)
    assert params[1] == pytest.approx(-0.005, abs=5e-5)  # 0.50% a year
    c = S.calibration(table, params)
    net = c[c["measure"] == "redemption_month"]
    gross = c[c["measure"] == "year_end_balance"]
    assert net["err_bps"].abs().max() < 5
    assert gross["err_bps"].between(0, 8).all()  # up to one month of accrued fee
