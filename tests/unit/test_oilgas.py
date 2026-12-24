"""P26: change of contracts, exact split, forecast and pair arithmetic on made-up markets."""

import numpy as np
import pandas as pd
import pytest

from esw.oilgas import archive as A
from esw.oilgas import curve as C
from esw.oilgas import split as S
from esw.oilgas import tables as T

DAYS = pd.bdate_range("2015-01-02", "2015-06-30")
ENDS = pd.DatetimeIndex(
    ["2015-01-20", "2015-02-20", "2015-03-20", "2015-04-21", "2015-05-19", "2015-06-22", "2015-07-21"]
)


def market(step: float = 0.02, vol: float = 0.01, seed: int = 1):
    """Contracts that all move together; each stands `step` above the one before it."""
    level = np.exp(np.cumsum(np.random.default_rng(seed).normal(0, vol, len(DAYS))))
    k = ENDS.searchsorted(DAYS)  # number of the near contract
    near, far = 50 * level * np.exp(step * k), 50 * level * np.exp(step * (k + 1))
    return pd.Series(near, DAYS), pd.Series(far, DAYS), pd.Series(level, DAYS)


def test_four_day_change_starts_two_weeks_before_the_end():
    w = C.next_share("UNG", DAYS, ENDS)
    d = DAYS[DAYS.searchsorted(pd.Timestamp("2015-02-20") - pd.Timedelta(days=14))]
    i = DAYS.get_loc(d)
    assert w.iloc[i - 1] == 0
    assert list(w.iloc[i : i + 5]) == [0.25, 0.5, 0.75, 1.0, 1.0]
    assert w[pd.Timestamp("2015-02-20")] == 1.0
    assert w[pd.Timestamp("2015-02-23")] == 0.0


def test_uso_has_no_single_rule_while_it_held_several_months():
    days = pd.bdate_range("2020-01-02", "2024-06-28")
    w = C.next_share("USO", days, C.expiries("BZ", _settings()))
    assert w[C.MIXED[0] : C.MIXED[1]].isna().all()
    assert (
        w[: C.MIXED[0] - pd.Timedelta(days=1)].notna().all()
        and w[C.MIXED[1] + pd.Timedelta(days=1) :].notna().all()
    )


def _settings():
    from esw.config import get_settings

    return get_settings()


def test_the_fund_earns_the_common_move_and_not_the_step_between_contracts():
    near, far, level = market()
    r = C.futures_return(near, far, C.next_share("UNG", DAYS, ENDS), C.last_days(DAYS, ENDS))
    own = np.log1p(r).fillna(0).cumsum()
    np.testing.assert_allclose(own, np.log(level / level.iloc[0]), atol=1e-12)
    behind = np.log(near / near.iloc[0]) - own
    assert behind.iloc[-1] == pytest.approx(0.02 * int(ENDS.searchsorted(DAYS[-1])), abs=1e-9)


def test_next_contract_is_found_again_from_the_fund():
    near, far, _ = market(seed=3)
    r = C.futures_return(near, far, C.next_share("UNG", DAYS, ENDS), C.last_days(DAYS, ENDS))
    nav = 10 * (1 + r.fillna(0)).cumprod()
    b = C.rebuild_next(near, nav, pd.Series(0.0, DAYS), "UNG", ENDS)
    have = b.dropna()
    assert len(have) > 40
    np.testing.assert_allclose(have, far.reindex(have.index), rtol=1e-9)


def steps(n: int = 60) -> pd.DataFrame:
    g = np.random.default_rng(5)
    d = pd.DataFrame(
        g.normal(0, 0.01, (n, 6)), columns=list(S.STEPS), index=pd.bdate_range("2015-01-01", periods=n)
    )
    d["price"] = 30 * np.exp(d[list(S.STEPS)].sum(axis=1).cumsum())
    d["contracts"] = "prices"
    return d


@pytest.mark.parametrize("a,b", [(0, 59), (3, 4), (10, 40)])
def test_split_adds_up_to_the_price_of_the_etf(a, b):
    d = steps()
    t = S.split(d, d.index[a], d.index[b])
    assert 100 + t["money"].sum() == pytest.approx(100 * d["price"].iloc[b] / d["price"].iloc[a], abs=1e-9)
    assert t["pct"].iloc[0] == pytest.approx(100 * (np.exp(d["oil"].iloc[a + 1 : b + 1].sum()) - 1))


def test_split_refuses_unknown_days_and_wrong_order():
    d = steps()
    with pytest.raises(KeyError):
        S.split(d, "2015-01-03", d.index[9])
    with pytest.raises(ValueError):
        S.split(d, d.index[9], d.index[3])


def test_archive_page_gives_the_settlement_of_the_day_before():
    page = b"<html><script>x</script>Contract Last Change Open High Low Date <td>Jun 2025</td> <td>CLM25</td><td>61.64</td><td>+0.02</td> 61.7 <td>Jul 2025</td><td>CLN25</td> 61.18 +0.03 61.22 <td>Aug 2025</td><td>CLQ25</td> 60.66 0 60.75</html>"  # fmt: skip
    d = A.read(page)
    assert list(d["code"]) == ["CLM25", "CLN25", "CLQ25"]
    assert list(d["settle"]) == [61.62, 61.15, 60.66]


@pytest.mark.parametrize("at,day", [("2024-03-05 14:42", "2024-03-04"), ("2024-03-06 19:10", "2024-03-06"), ("2024-01-08 17:55", "2024-01-05"), ("2023-11-05 20:52", "2023-11-03")])  # fmt: skip
def test_day_of_a_settlement(at, day):
    days = pd.bdate_range("2023-10-01", "2024-03-29")
    assert A.settlement_day(pd.Timestamp(at, tz="America/New_York"), days) == pd.Timestamp(day)


def test_score_counts_what_came_true():
    n = 24
    d = pd.DataFrame({"date": pd.date_range("2015-01-01", periods=n, freq="MS"), "said": 2.0, "behind": [2.1] * 23 + [0.0], "average": 0.0, "last month": 0.5, "oil": 1.0, "nav": -1.0})  # fmt: skip
    r = T.score(d)
    assert (
        r["cases"] == n
        and r["came true"] == 23
        and r["mark b"]
        and r["mark a"]
        and r["price up, holder down"] == n
    )


def test_brent_contracts_end_by_the_rule_of_their_time():
    e = C.expiries("BZ", _settings())
    for x in (
        "2014-01-16",
        "2015-06-15",
        "2016-01-15",
        "2016-01-29",
        "2016-02-29",
        "2017-01-31",
        "2019-12-30",
        "2024-10-31",
    ):
        assert pd.Timestamp(x) in e, x


def test_live_lines_count_only_before_the_next_us_day_opens():
    from esw.oilgas import live as L

    days = pd.DatetimeIndex(["2026-12-22", "2026-12-23", "2026-12-24", "2026-12-28"])
    morning = pd.Timestamp("2026-12-25 07:15", tz="Asia/Kolkata")
    assert L.last_settled(morning, days) == pd.Timestamp("2026-12-24")
    assert L.last_settled(pd.Timestamp("2026-12-25 02:00", tz="Asia/Kolkata"), days) == pd.Timestamp(
        "2026-12-23"
    )
    assert L.in_time(morning, pd.Timestamp("2026-12-24"), days)
    assert not L.in_time(
        pd.Timestamp("2026-12-28 20:01", tz="Asia/Kolkata"), pd.Timestamp("2026-12-24"), days
    )


def test_live_names_and_sentences():
    from esw.oilgas import live as L

    assert L.ticker("CL", pd.Timestamp("2027-01-20")) == "CLG27.NYM"
    assert L.ticker("NG", pd.Timestamp("2026-12-29")) == "NGF27.NYM"
    assert L.ticker("BZ", pd.Timestamp("2026-12-30")) == "BZG27.NYM"
    assert "must rise" in L.text("USO", 1.2, pd.Timestamp("2027-01-25"))
    assert "better than" in L.text("UNG", -3.0, pd.Timestamp("2027-01-25"))


def test_pair_costs_are_paid_at_both_ends_of_an_episode(monkeypatch):
    from esw.oilgas import pair as P

    days = pd.bdate_range("2015-01-02", periods=200)
    g = np.random.default_rng(2).normal(0, 0.01, 200)
    px = pd.DataFrame({"USO": 20 * np.exp(np.cumsum(1.1 * g)), "USL": 30 * np.exp(np.cumsum(g))}, days)
    monkeypatch.setattr(P.C, "prices", lambda s, e, c="close": px if c == "close" else px * 0 + 1e6)
    monkeypatch.setattr(P.C, "series", lambda s, n: pd.DataFrame({"ust3m": 0.0}, days))
    monkeypatch.setattr(P.C, "expiries", lambda r, s: ENDS)
    t = P.months(None, "oil", P.RULES["B"], days[-1], pd.Series(1.0, days))
    np.testing.assert_allclose(t["beta"], 1.1, atol=1e-9)
    assert t["gross"].abs().max() < 0.5  # the pair does not depend on oil
    assert t["cost"].iloc[0] > 5 * t["cost"].iloc[1] and t["cost"].iloc[-1] > 5 * t["cost"].iloc[1]
    np.testing.assert_allclose(t["net"], t["gross"] - t["cost"] - t["fee"])


def test_brent_quote_shows_the_old_contract_a_day_longer_only_before_2019():
    e = pd.DatetimeIndex(["2016-08-31", "2019-01-31", "2019-02-28", "2026-12-30"])
    assert list(C.late("BZ", e)) == [1, 1, 0, 0]
    assert not C.late("CL", e).any()


def test_live_plan_takes_the_new_brent_contract_the_day_after_the_old_one_ended():
    from esw.oilgas import live as L

    days = pd.bdate_range("2026-10-01", "2027-03-31").drop("2026-11-26")
    p = L.plan(_settings(), pd.Timestamp("2026-11-02"), days).set_index("fund")
    assert p.at["BNO", "near"] == "BZF27.NYM" and p.at["BNO", "then"] == "BZG27.NYM"
