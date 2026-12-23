"""The two rules added before India part 2 (D-065)."""

import numpy as np
import pandas as pd
import pytest

from esw.evaluation import added_rules as a
from esw.trading.gold_switch import Costs, Market, cost_rule, simulate

DAYS = pd.bdate_range("2025-01-01", "2026-12-31")


def market(cheap):
    n = len(cheap)
    z = np.zeros(n)
    return Market(pd.bdate_range("2025-01-01", periods=n), ["c"], np.zeros((n, 1)), z, np.asarray(cheap, float)[:, None],
                  np.full((n, 1), 500), z, z, z, z, np.zeros((n, 1)))  # fmt: skip


def test_calm_rule_goes_in_as_before_and_out_only_when_dearer_by_the_whole_cost():
    c = Costs()
    m = market([60] * 20 + [-10] * 30 + [-60] * 20)
    calm, frozen = a.calm_rule(m, c), cost_rule(m, c)
    assert (
        calm.enter == frozen.enter == 30
        and calm.leave == -30
        and frozen.leave == 0
        and calm.n_days == frozen.n_days
    )
    x, y = simulate(m, calm, c), simulate(m, frozen, c)
    first = lambda r: r.index.get_loc(r.index[r["action"].eq("leave")][0])  # noqa: E731
    assert x.index[x["action"].eq("enter")][0] == y.index[y["action"].eq("enter")][0]
    assert first(y) < 50 < first(x)  # the frozen rule leaves at -10, the calm one waits for -60


def test_months_that_are_not_complete_do_not_count():
    q = pd.Series(1.0, index=pd.period_range("2026-08", "2026-11", freq="M"))
    assert a.whole_months(q, DAYS, pd.Timestamp("2026-11-16")).index[-1] == pd.Period("2026-10")
    assert a.whole_months(q, DAYS, pd.Timestamp("2026-11-30")).index[-1] == pd.Period("2026-11")


def test_episodes_join_signals_within_five_trading_days_of_all_funds():
    d = pd.Series(pd.to_datetime(["2025-08-18", "2025-08-01", "2025-08-08", "2025-08-01"]))
    assert a.episodes(d, DAYS).tolist() == [2, 1, 1, 1]  # 5 trading days apart: same episode; 6: a new one


def book(net, months):
    return pd.DataFrame({"date": pd.to_datetime([f"{m}-05" for m in months]), "net": np.asarray(net, float)})


def test_pass_mark_needs_trades_months_and_more_than_one_good_episode():
    m = [f"2025-{k:02d}" for k in range(7, 13)] + ["2026-01", "2026-02"]
    good = book([50, 60, 70] * 8, np.repeat(m, 3))
    r = a.judge_trades(good, DAYS, 1)
    assert r["holds"] and r["n"] == 24 and r["months"] == 8 and r["episodes"] == 8
    assert not a.judge_trades(good.head(18), DAYS, 1)["holds"]  # 18 trades
    assert not a.judge_trades(book([60] * 24, np.repeat(m[:4], 6)), DAYS, 1)["holds"]  # 4 months
    one = a.judge_trades(book([500] * 3 + [-5] * 21, np.repeat(m, 3)), DAYS, 1)
    assert one["value"] > 0 and one["without_best_episode"] < 0 and not one["holds"]
    assert a.judge_trades(good.head(0), DAYS, 1) == {"n": 0, "holds": False}


def test_parts_of_the_indian_years():
    d = pd.Series(pd.to_datetime(["2024-02-01", "2025-10-13", "2026-04-02", "2026-09-04", "2026-09-07"]))
    p = a.periods(d)
    assert p["part 1 (to June 2025)"].tolist() == [True, False, False, False, False]
    assert p["without October 2025 and February 2026"].tolist() == [True, False, True, True, True]
    assert p["after the price-band change of 7 September 2026"].tolist() == [False, False, False, False, True]
    assert a.periods(pd.Series(pd.to_datetime(["2022-01-03", "2023-01-03"]))) == {}
    assert a.periods(pd.period_range("2025-05", "2025-08", freq="M"))["part 2 (from July 2025)"].sum() == 2


def test_yearly_range_is_that_of_the_frozen_measure():
    from esw.trading.carry_study import interval

    q = pd.Series(
        np.random.default_rng(3).normal(0.001, 0.003, 17),
        index=pd.period_range("2025-07", periods=17, freq="M"),
    )
    r = a.yearly(q, 5)
    assert (r["lo"], r["hi"]) == pytest.approx(interval(q, 5)) and r["lo_975"] <= r["lo"]


def test_no_range_for_a_few_months():
    q = pd.Series([0.001, 0.002], index=pd.period_range("2026-09", periods=2, freq="M"))
    r = a.yearly(q, 1)
    assert r["value"] == pytest.approx(1.8) and np.isnan(r["lo"])


def test_added_rules_need_a_hash_for_every_file(tmp_path):
    from esw.config import load_settings
    from esw.evaluation import held_out
    from esw.evaluation.dataset import LockboxError
    from esw.evaluation.prereg import sha256, text_sha256

    s = load_settings().model_copy(update={"root": tmp_path})
    for d in ("config", "records", "src/esw/evaluation", "src/esw/trading"):
        (tmp_path / d).mkdir(parents=True)
    for f in held_out.ADDED_CODE:
        (tmp_path / f).write_text("x = 1\n", encoding="utf-8")
    p, log = tmp_path / "config" / "pre_registration_added_rules.md", tmp_path / "records" / "DECISIONS.md"

    def freeze(lines):
        p.write_text("\n".join(lines), encoding="utf-8")
        log.write_text(f"Added rules frozen\nSHA-256: {sha256(p)}", encoding="utf-8")

    line = [f"  - `{f}`: `{text_sha256(tmp_path / f)}`" for f in held_out.ADDED_CODE]
    freeze(line)
    assert held_out.check_added_rules(s) == sha256(p)
    freeze(["`⟨hash⟩`"])
    with pytest.raises(LockboxError, match="no hash"):
        held_out.check_added_rules(s)
    freeze(line)
    (tmp_path / held_out.ADDED_CODE[0]).write_text("x = 2\n", encoding="utf-8")
    with pytest.raises(LockboxError, match="changed after"):
        held_out.check_added_rules(s)
