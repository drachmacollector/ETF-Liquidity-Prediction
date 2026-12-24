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
    t = A.table(S0, root)
    assert (t["date"] <= t["end"]).all()
    days = C.navs(S0, C.LAST_DAY)["USO"].index
    d = A.distances(S0, root)
    for x in C.expiries(root, S0):
        i = int(days.searchsorted(x - pd.Timedelta(days=14)))
        if i < len(days) and days[i] in d.index:
            assert (t[t["end"].eq(x)]["date"].min()) <= days[i]


def test_stored_forecasts_are_what_the_code_makes():
    f = pd.read_parquet(D / "forecasts.parquet")
    pd.testing.assert_frame_equal(f, RUN.exam_forecasts(S0))
    assert not f.duplicated(["fund", "date"]).any()
    assert f.loc[f["source"].eq("E1"), "date"].between("2020-01-01", "2024-03-31").all()


@pytest.mark.parametrize("root,col", [("CL", "wti"), ("NG", "hh")])
def test_quoted_price_changes_contract_on_the_calendar_day(root, col):
    """On the day after the last trading day the quoted price is what the next contract was: the smallest change by contract 2."""
    s = C.series(S0, [f"{col}_c1", f"{col}_c2"]).dropna().loc["2009":"2024-03"]
    s = s[(s > 0).all(axis=1)]
    q = C.series(S0, [C.FRONT[root]])[C.FRONT[root]].reindex(s.index)
    last = C.last_days(s.index, C.expiries(root, S0))
    i = np.flatnonzero(last)
    i = i[i + 1 < len(s)]
    new = np.abs(np.log(q.to_numpy()[i + 1] / s[f"{col}_c1"].to_numpy()[i + 1]))
    assert np.nanmax(new) < 0.02


def test_page_is_what_the_tables_say():
    p = S0.root / R.OUT
    assert p.read_text(encoding="utf-8") == R.page(S0)
