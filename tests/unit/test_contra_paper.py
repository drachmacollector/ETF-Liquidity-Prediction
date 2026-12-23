"""P24 paper log: lines are added for every day, only signals logged in time are judged, one open trade per fund, wording allowed."""

import datetime as dt

import numpy as np
import pandas as pd
import pytest
from tests.unit.test_contra import fund, futures, world

from esw.contra import paper as P
from esw.contra import trade as T

N = 60


def funds(**kw):
    f = fund(N, **kw)
    return f | {"date": pd.bdate_range("2026-12-24", periods=N).to_numpy(), "value": np.full(N, 100.0)}


def log(*rows):
    return pd.DataFrame(rows, columns=["date", "fund", "in_time", "metal", "kind"])


def test_only_logged_signals_in_time_are_judged_and_one_trade_is_open_at_a_time():
    early = np.zeros(N)
    early[[2, 5, 30]] = 250.0
    f = funds(early=early)
    d = [str(pd.Timestamp(x).date()) for x in f["date"]]
    days = pd.DatetimeIndex(f["date"])
    x = log(
        (d[2], "X", "True", "gold", "paper trade"),
        (d[5], "X", "True", "gold", "paper trade"),
        (d[30], "X", "False", "gold", "paper trade"),
    )
    o = P.judge(x, [f], days)
    assert list(o["date"]) == [days[2]] and o["net"].iloc[0] == pytest.approx(-40)
    assert P.judge(x[x["in_time"].eq("False")], [f], days).empty
    y = P.scorecard(x, o, days, days[5])
    assert "too early" in y and "missing: " in y and "-400" in y


def test_a_signal_needs_the_gap_the_trading_and_the_cost_of_the_day_before():
    early = np.full(N, 250.0)
    f, day = funds(early=early), pd.Timestamp("2026-12-29")
    assert [x["fund"] for x in P.signals([f], day, "gold")] == ["X"]
    assert not P.signals([f], day, "silver")
    assert not P.signals([f | {"known_cost": np.full(N, 31.0)}], day, "gold")
    assert not P.signals([f | {"known_liquid": np.zeros(N, bool)}], day, "gold")
    assert not P.signals([f | {"early": np.full(N, 199.0)}], day, "gold")


def test_every_day_gets_a_line_per_metal():
    from esw.contra.clock import ratios

    w, day = world(), pd.Timestamp("2023-01-11")
    r = ratios(futures(200.0, 200.0), w, "gold")
    tables = {"gold": r, "silver": r.iloc[0:0], "gold world": w, "silver world": w}
    f = fund(N) | {
        "date": pd.bdate_range("2023-01-02", periods=N).to_numpy(),
        "value": np.full(N, 100.0),
        "early": np.full(N, 250.0),
    }
    x = P.lines(day, [f], tables, dt.datetime(2023, 1, 12, 7, 20), pd.Timestamp("2023-01-12"), "abc")
    assert list(x["kind"]) == ["paper trade", "not possible"] and x["in_time"].all()
    assert x["future_price"].iloc[0] == 200 and "not proven" in x["text"].iloc[0]
    late = P.lines(day, [f], tables, dt.datetime(2023, 1, 12, 15, 31), pd.Timestamp("2023-01-12"), "abc")
    assert not late["in_time"].any()


def test_the_paper_log_uses_the_frozen_rule_b():
    assert T.RULES["B"] == P.RULE and P.RULE.gap_bps == 200 and P.RULE.hold == 20
