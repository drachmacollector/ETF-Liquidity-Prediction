"""P25: the plain correction, its judging and the alarm versions, on made-up cases."""

import numpy as np
import pandas as pd
import pytest

from esw.screen import alarm_versions, cases, correct, judge

DAYS = pd.bdate_range("2014-01-01", "2020-12-31")


def made(n=1500, seed=1):
    rng = np.random.default_rng(seed)
    x = pd.DataFrame({"instrument_id": rng.choice(["a", "b", "c", "d"], n), "date": rng.choice(DAYS[:-20], n)}).drop_duplicates(ignore_index=True)  # fmt: skip
    x["metal"] = np.where(x["instrument_id"].isin(["a", "b"]), "gold", "silver")
    x["level"] = rng.choice(["NORMAL", "WATCH", "HIGH"], len(x), p=[0.6, 0.2, 0.2])
    x["stage"] = rng.choice(["calm", "PRESSURE", "ALARM"], len(x), p=[0.7, 0.1, 0.2])
    x["tense"] = x["stage"].ne("calm")
    x["y"] = (rng.random(len(x)) < 0.05 + 0.4 * (x["level"].eq("HIGH") & x["tense"])).astype(int)
    x["known"] = DAYS[DAYS.searchsorted(x["date"]) + cases.KNOWN_AFTER]
    return x


@pytest.mark.parametrize("rule", [correct.Rule(), correct.Rule("none", 3), correct.Rule("three", 5)])
def test_nothing_that_was_not_known_is_used(rule):
    x, cut = made(), pd.Timestamp("2018-06-01")
    a = correct.known_on_the_day(x, x, rule)
    later = x.assign(y=np.where(x["known"] > cut, 1 - x["y"], x["y"]))
    b = correct.known_on_the_day(x, later, rule)
    early = (x["date"] <= cut).to_numpy()
    np.testing.assert_array_equal(a[early], b[early])
    assert (np.nan_to_num(a[~early]) != np.nan_to_num(b[~early])).any()  # the test can fail


@pytest.mark.parametrize("rule", [correct.Rule(), correct.Rule("none", 3), correct.Rule("three", 3)])
def test_all_evenings_at_once_equal_the_table_of_each_evening(rule):
    x = made()
    fast = pd.Series(correct.known_on_the_day(x, x, rule), index=x.index)
    for d in np.random.default_rng(5).choice(x.loc[x["date"].ge("2014-06-01"), "date"].unique(), 40):
        now = x[x["date"].eq(d)]
        past = correct.window(x[x["known"].le(d)], pd.Timestamp(d), rule)
        np.testing.assert_allclose(fast[now.index], correct.apply(now, correct.table(past, rule), rule))


def test_shares_by_hand():
    d = pd.to_datetime(["2015-01-05", "2015-01-06", "2015-02-03", "2015-03-02"])
    x = pd.DataFrame({"date": d, "metal": ["silver", "silver", "silver", "gold"], "level": "HIGH", "stage": "calm", "tense": False, "y": [1, 0, 0, 1]})  # fmt: skip
    t = correct.table(x, correct.Rule(pull=5)).set_index(["metal", "level", "state"])["chance"]
    whole = 2 / 4
    both = (3 * 0.5 + 5 * whole) / 8  # three months
    assert t["silver", "HIGH", "calm"] == pytest.approx((2 * (1 / 3) + 5 * both) / 7)  # two months
    assert t["gold", "HIGH", "calm"] == pytest.approx((1 * 1 + 5 * both) / 6)
    assert t["silver", "HIGH", "tense"] == pytest.approx(whole)  # no case: the share of the level


def test_memory_and_order_of_rows():
    x = made()
    r = correct.Rule(years=3)
    a = pd.Series(correct.known_on_the_day(x, x, r))
    y = x.sample(frac=1, random_state=3)
    b = pd.Series(correct.known_on_the_day(y, y, r), index=y.index).sort_index()
    np.testing.assert_allclose(a, b)
    old = x.assign(y=np.where(x["date"] < "2015-01-01", 1, x["y"]))
    late = x["date"].ge("2018-02-01").to_numpy()
    np.testing.assert_allclose(a[late], correct.known_on_the_day(old, old, r)[late])


def test_false_alarms_are_counted_as_warnings_and_as_evenings():
    d = DAYS[[0, 1, 4, 20, 40, 41]]
    x = pd.DataFrame({"instrument_id": ["a"] * 5 + ["b"], "date": d, "metal": "gold", "y": [0, 0, 1, 0, 0, 0]})  # fmt: skip
    r = judge.false_alarms(x, pd.Series(True, index=x.index), DAYS)
    assert r["evenings"] == 6 and r["false"] == 5 and r["spells"] == 4 and r["false_spells"] == 3


def test_a_breakdown_is_warned_only_in_the_five_days_before():
    b = pd.DataFrame({"instrument_id": ["a", "a", "b"], "onset": DAYS[[10, 30, 10]]})
    e = pd.DataFrame({"instrument_id": ["a", "a", "a", "b"], "date": DAYS[[5, 9, 24, 10]], "on": True})
    assert judge.warned(b, e, "on", DAYS).tolist() == [5, 0, 0]


def test_outcome_counts_only_later_first_days():
    b = pd.DataFrame({"instrument_id": ["a"], "onset": DAYS[[10]]})
    x = pd.DataFrame({"instrument_id": "a", "date": DAYS[[4, 5, 9, 10, 11]]})
    assert cases.follows(x, b, DAYS).tolist() == [0, 1, 1, 0, 0]


def test_alarm_versions():
    n = 4
    d = pd.DataFrame({"metal": ["gold"] * n + ["silver"] * n, "date": list(DAYS[:n]) * 2, "alarm": [False, True, True, False] + [False, False, True, True], "pressure": False})  # fmt: skip
    v = alarm_versions.versions(d)
    assert v["ALARM two evenings"].tolist() == [False, False, True, False, False, False, False, True]
    assert v["both metals at once"].tolist() == [False, False, True, False, False, False, True, False]
    assert v["PRESSURE two evenings"].equals(v["today's rule"])


def test_sentence_of_the_record():
    from esw.screen.record import sentence

    c = {"calm": (76, 1), "tense": (171, 49)}
    t = sentence(c, "silver", "HIGH", "tense")
    assert "1 of 76 cases while" in t and "49 of 171 cases while" in t and "count and not a forecast" in t
    assert sentence({"calm": (3, 0), "tense": (0, 0)}, "silver", "HIGH", "calm") == ""
