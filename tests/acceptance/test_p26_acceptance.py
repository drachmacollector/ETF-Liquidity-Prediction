"""P26: the stored tables are what the code makes today, both price sources agree, the rule and the live logs are untouched."""

import numpy as np
import pandas as pd
import pytest

from esw.config import get_settings
from esw.evaluation.prereg import text_sha256
from esw.oilgas import archive as A
from esw.oilgas import curve as C
from esw.oilgas import forecast as F
from esw.oilgas import report as R
from esw.oilgas import run as RUN
from esw.oilgas import split as S

S0 = get_settings()
D = S0.path("derived") / "oilgas"
pytestmark = pytest.mark.skipif(not (D / "forecasts.parquet").exists(), reason="tables of P26 are not here")


def test_rule_file_is_the_committed_one():
    assert text_sha256(S0.root / RUN.RULE_FILE) == RUN.RULE_HASH
    assert RUN.RULE_HASH in (S0.root / "records" / "DECISIONS.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("fund", list(C.ROOT))
def test_stored_split_is_what_the_code_makes_and_adds_up(fund):
    t = pd.read_parquet(D / "split_daily.parquet")
    t = t[t["fund"].eq(fund)].set_index("date").drop(columns="fund")
    d = S.daily(S0, fund, C.LAST_DAY)
    pd.testing.assert_frame_equal(t, d, check_names=False, check_freq=False)
    px = C.prices(S0, C.LAST_DAY)[fund]
    g = np.random.default_rng(1)
    for _ in range(200):
        a, b = sorted(g.choice(len(t), 2, replace=False))
        a, b = t.index[a], t.index[b]
        s = S.split(t, a, b)
        assert abs(100 + s["money"].sum() - 100 * px[b] / px[a]) < 0.01


def test_archive_copies_equal_the_agency():
    eia = F.contracts(S0, "CL")
    t = A.table(S0, "CL")
    t = t[t["date"].le(C.EIA_END)]
    assert len(t) >= 15
    for r in t.itertuples():
        assert r.near == pytest.approx(eia.at[r.date, 1], abs=0.005)
        assert r.next == pytest.approx(eia.at[r.date, 2], abs=0.005)


@pytest.mark.parametrize("root", ["CL", "BZ", "NG"])
def test_no_archive_price_is_from_after_the_decision_day(root):
    """The copy really used: downloaded by the archive before the day after the decision ends, its settlement not later than that day,
    and both prices equal to the stored distance."""
    t = A.table(S0, root).dropna(subset=["near"])
    days = C.navs(S0, C.LAST_DAY)["USO"].index
    d = A.distances(S0, root)
    seen = 0
    for x in C.expiries(root, S0):
        i = int(days.searchsorted(x - pd.Timedelta(days=14)))
        if i >= len(days) or days[i] not in d.index:
            continue
        used = t[t["end"].eq(x)]
        used = used[
            np.isclose(100 * np.log(used["next"].astype(float) / used["near"].astype(float)), d[days[i]])
        ].iloc[-1]
        assert used["date"] <= days[i]
        assert used["taken"] <= (days[i] + pd.Timedelta(days=1)).tz_localize("America/New_York")
        seen += 1
    assert seen == len(d) >= 11


def test_stored_forecasts_are_what_the_code_makes():
    f = pd.read_parquet(D / "forecasts.parquet")
    pd.testing.assert_frame_equal(f, RUN.exam_forecasts(S0))
    assert not f.duplicated(["fund", "date"]).any()
    assert f.loc[f["source"].eq("E1"), "date"].between("2020-01-01", "2024-03-31").all()


@pytest.mark.parametrize("fund,until", [("USO", "2020-03-31"), ("UNG", "2026-11-16"), ("BNO", "2026-11-16")])
def test_quoted_price_changes_contract_on_the_calendar_day(fund, until):
    """Against the fund: on the day of the switch the quoted price jumps and the fund does not; one day later both move alike again.
    A calendar that is one day off fails here (Brent, I-049)."""
    root = C.ROOT[fund]
    q = F.quoted(S0, root)
    nav = C.navs(S0, C.LAST_DAY)[fund].dropna().drop(C.faulty_nav_days(S0, C.LAST_DAY), errors="ignore")
    days = q.index.intersection(nav.index)
    days = days[(days >= "2010-06-01") & (days <= until)]
    gap = (np.log(q.reindex(days)).diff() - np.log(nav.reindex(days)).diff()).abs().to_numpy() * 100
    ends = C.expiries(root, S0)
    i = np.flatnonzero(C.last_days(days, ends, C.late(root, ends)))
    i = i[(i > 0) & (i + 2 < len(days))]
    switch, after = gap[i + 1], gap[i + 2]
    assert np.nanmedian(switch) > 10 * np.nanmedian(after)
    assert np.nanmean(after < 0.3) > 0.95


def test_page_is_what_the_tables_say():
    p = S0.root / R.OUT
    assert p.read_text(encoding="utf-8") == R.page(S0)
