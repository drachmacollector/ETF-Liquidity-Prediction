"""P18: reasons, cause tags, past cases, price-chain texts."""

import re

import numpy as np
import pandas as pd
import pytest

from esw.config import get_settings
from esw.explain import analogues, forecasts, narratives, tags, validate
from esw.explain.points import GAP_DAYS, past_cases
from esw.explain.reasons import choose, families_of, fill, money, percent, reasons, templates
from esw.models.scorecard import Scorecard
from esw.models.train import read_configs
from esw.reporting.wording import directional_without_candidate, scan

CONFIGS = read_configs(get_settings())


def _strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    else:
        yield x


# ---------------------------------------------------------------- wording
def test_no_banned_words_and_no_advice_in_reasons():
    t = templates()
    assert not [h for s in _strings(t) for h in scan(s)]
    assert not [
        s
        for s in _strings(t["signals"])
        if re.search(r"\b(buy|sell|hedge|switch|should|recommend|profit)\b", s, re.I)
    ]
    assert not [s for s in _strings(t["headline"]) if directional_without_candidate(s)]


@pytest.mark.parametrize("name", CONFIGS)
def test_every_card_signal_has_a_sentence(name):
    for s in CONFIGS[name]["card"]["signals"]:
        for v in (-1.7, 0.0, 0.3, 1.0, 4.0, np.nan):
            for side in (1, -1):
                text = fill(s, v, side, CONFIGS[name]["market"], 1)
                assert text.endswith(".") and "{" not in text and "nan" not in text


def test_numbers_in_plain_money():
    assert money(-210) == "2.1% (Rs 2,100 on Rs 1 lakh)" and money(30, "US") == "0.3% ($30 on $10,000)"
    assert percent(0.004) == "under 1%" and percent(0.999) == "over 99%" and percent(0.42) == "42%"


def test_signals_with_a_side_are_turned_back():
    # s_ signals point in the direction of the gap: a cheap fund (-1) with +2 means metal is cheaper than normal
    assert "cheaper" in fill("s_lp_z", 2.0, -1, "IN") and "same side" in fill("s_lp_z", 2.0, -1, "IN")
    assert "dearer" in fill("s_lp_z", 2.0, 1, "IN")
    assert "fell" in fill("s_ret_px5", 0.03, -1, "IN") and "rose" in fill("s_ret_px5", 0.03, 1, "IN")


# ---------------------------------------------------------------- reasons
def test_reasons_one_per_family_and_largest_first():
    p = np.array([9.0, -8.0, 7.0, 1.0, -3.0])
    assert choose(p, ["a", "a", "a", "b", "c"]) == [0, 4, 3]
    assert choose(p, ["a", "a", "a", "a", "b"]) == [0, 1, 4]


def test_reason_effect_follows_the_points():
    c = CONFIGS["rev_IN_core"]
    sig = list(c["card"]["signals"])
    d = pd.DataFrame({f"pts_{s}": [0.0] for s in sig} | {f"v_{s}": [0.5] for s in sig}).assign(gap_bps=-100.0)
    d["pts_x_ar20"], d["pts_x_jump_share"] = -12.0, 7.0
    r = reasons(d, c).iloc[0]
    assert (r.signal_1, r.signal_2) == ("x_ar20", "x_jump_share")
    assert r.reason_1.endswith("speaks against closing.") and "high" in r.reason_1
    assert r.reason_2.endswith("speaks for closing.") and r.reason_3 == ""


def test_families_cover_every_signal():
    for c in CONFIGS.values():
        assert set(families_of(c)) == set(c["card"]["signals"])


# ---------------------------------------------------------------- cause tags
def _days(n=2500, start="2010-01-01"):
    rng = np.random.default_rng(1)
    d = pd.DataFrame({"date": pd.bdate_range(start, periods=n)})
    for k in {k for v in tags.EVIDENCE.values() for k in v}:
        d[k] = 0.0 if k in tags.FACTS else rng.normal(size=n)
    return d


def test_a_documented_stop_beats_a_statistic():
    d = _days()
    d.loc[2400, ["f3_constraint_active", "f8_global_vix_z"]] = [1.0, 2.0]
    t = tags.pick(tags.rarity(d)).loc[2400]
    assert t["tag"] == "CRE" and t["tag_rarity"] == tags.FACT


def test_no_tag_when_nothing_is_rare_or_known():
    r = pd.DataFrame(1.0, index=[0, 1], columns=tags.FAMILIES)
    r.loc[1, ["LIQ", "DEM"]] = [0.05, 0.051]
    t = tags.pick(r)
    assert t["tag"].tolist() == [tags.NONE, "LIQ"] and t["second"].tolist() == [tags.NONE, tags.NONE]


def test_rarity_uses_earlier_years_only():
    d = _days()
    a = tags.rarity(d)
    cut = d["date"].dt.year.to_numpy() >= 2017
    later = d.copy()
    later.loc[cut, "f4_edge_spread21_z"] += 50
    b = tags.rarity(later)
    pd.testing.assert_frame_equal(a[~cut], b[~cut])
    pd.testing.assert_frame_equal(a[~cut], tags.rarity(d[~cut]))


def test_points_rule_names_the_largest_family():
    p = pd.DataFrame(
        {"pts_x_dist": [30.0, 5.0], "pts_f8_global_vix_z": [4.0, -1.0], "pts_f4_edge_spread21_z": [6.0, -2.0]}
    )
    assert tags.points_tag(p).tolist() == ["LIQ", tags.NONE]


# ---------------------------------------------------------------- past cases never from the future
def _library():
    lib = pd.DataFrame(0.1, index=range(2), columns=tags.FAMILIES)
    lib["STL"] = 3.0
    return lib.assign(
        incident_id=["A", "B"],
        group="IN_GOLD",
        direction=1,
        known=pd.to_datetime(["2015-03-02", "2016-01-04"]),
    )


def test_incident_only_after_the_public_knew():
    q = pd.DataFrame(0.1, index=range(4), columns=tags.FAMILIES)
    q["STL"] = 3.0
    q = q.assign(
        date=pd.to_datetime(["2015-03-01", "2015-03-02", "2015-03-03", "2016-01-05"]),
        group="IN_GOLD",
        side=1.0,
    )
    x = analogues.closest(q, _library())
    assert x["incident"].isna().tolist() == [True, True, False, False] and x.loc[2, "incident"] == "A"
    assert x["incident_2"].isna().tolist() == [True, True, True, False]


def test_other_side_and_other_kind_are_further_away():
    q = np.full((1, len(tags.FAMILIES)), 0.1)
    base = analogues.distances(q, [1.0], ["metal"], _library())[0, 0]
    assert analogues.distances(q, [-1.0], ["metal"], _library())[0, 0] == pytest.approx(base + 0.5)
    assert analogues.distances(q, [1.0], ["bond"], _library())[0, 0] == pytest.approx(base + 0.25)


def test_similar_days_are_over_and_on_the_same_side():
    rng = np.random.default_rng(3)
    n = 400
    d = pd.DataFrame(
        {
            "instrument_id": "IN:X",
            "day": np.arange(n),
            "date": pd.bdate_range("2014-01-01", periods=n),
            "a": rng.normal(size=n),
        }
    )
    d["dev_bps"] = np.where(rng.random(n) < 0.5, 100.0, -100.0)
    d["y"] = (d["a"] + rng.normal(size=n) > 0).astype(int)
    tr, te = d.iloc[:200], d.iloc[200:]
    card = Scorecard({"a": 1}).fit(tr)
    x = past_cases(card, tr, te, 5)
    day = d.set_index("date")["day"]
    assert ((te["day"] - x["case_date"].map(day)) >= GAP_DAYS).all()
    assert (np.sign(x["case_gap_bps"]) == np.sign(te["dev_bps"])).all()
    changed = te.assign(y=np.where(te["day"] >= 380, 1 - te["y"], te["y"]))  # later outcomes must not matter
    pd.testing.assert_frame_equal(x.loc[:379], past_cases(card, tr, changed, 5).loc[:379])


def test_record_counts_only_finished_cases():
    day, y = np.array([0, 3, 5, 6, 12]), pd.Series([1, 0, np.nan, 1, 0])
    n, hits = forecasts.known_record(np.zeros(5), y, day, 5)
    assert n.tolist() == [0, 0, 0, 1, 3] and hits.tolist() == [0, 0, 0, 1, 2]


# ---------------------------------------------------------------- price chain
def test_week_parts_add_up_and_text_renders():
    rng = np.random.default_rng(5)
    n = 12
    w = pd.DataFrame({"instrument_id": "IN:G", "date": pd.bdate_range("2020-01-01", periods=n), "group": "IN_GOLD",
                      "close": 50 + rng.normal(size=n), "nav": 50.0, "g_usd": 1500 + rng.normal(size=n), "fx": 71.0,
                      "duty_total_pct": 12.5, "parity_inr": 40000.0, "domestic_spot_inr": 39900.0, "wf_parity_to_spot": -25.0,
                      "wf_spot_to_nav": 2.0, "wf_nav_to_price": 80.0, "wf_total": 57.0, "wf_spot_to_future": np.nan,
                      "wf_null_reason": ""})  # fmt: skip
    w["parity_inr"] = w["g_usd"] * w["fx"] * (1 + w["duty_total_pct"] / 100) / 3
    m = narratives.week_parts(w)
    assert m["price"][:5].isna().all() and np.allclose(m[narratives.LINKS].sum(axis=1)[5:], m["price"][5:])
    x = narratives.narratives(w, pd.Series({"IN:G": "GOLDX"}))
    assert (
        len(x) == n
        and "In 5 trading days" not in x["text"].iloc[0]
        and "In 5 trading days" in x["text"].iloc[-1]
    )
    assert "0.2% below import cost" in x["text"].iloc[0] and "0.8% above its NAV" in x["text"].iloc[0]


# ---------------------------------------------------------------- agreement
def test_agreement_against_the_most_common_cause():
    c = pd.Series(["CRE"] * 3 + ["STL"] * 2)
    a = validate.agreement(c, pd.Series(["CRE", "CRE", "NONE", "STL", "MKT"]))
    assert (a["agree"], a["incidents"], a["always the most common"]) == (3, 5, 0.6)
    assert validate.need(11, 3 / 11) == 7


# ---------------------------------------------------------------- found by the independent review
def test_a_missing_figure_is_never_a_reason():
    c = CONFIGS["rev_IN_core"]
    sig = list(c["card"]["signals"])
    d = pd.DataFrame({f"pts_{s}": [1.0, 1.0] for s in sig} | {f"v_{s}": [0.5, np.nan] for s in sig}).assign(
        gap_bps=50.0
    )
    d.loc[0, ["pts_s_lp_z", "v_s_lp_z"]] = [30.0, np.nan]
    r = reasons(d, c)
    assert "s_lp_z" not in r.loc[0, ["signal_1", "signal_2", "signal_3"]].tolist()
    assert (
        r.loc[1, "reason_1"].startswith("The figures behind this forecast are missing")
        and r.loc[1, "reason_2"] == ""
    )


def test_a_contract_counts_two_trading_days_after_its_end():
    from esw.explain import money as mod

    days = pd.bdate_range("2020-01-01", periods=30)

    class M:
        dates, interest = days, np.full(30, 0.05)

    table = pd.DataFrame(
        {"contract change": [days[2].date(), days[10].date(), days[28].date()], "future cheaper by (bps)": 50.0, "signal": "futures",
         "rule: Rs lakh per 100 crore": 1.0, "always futures: Rs lakh": 1.0}
    )  # fmt: skip
    old, mod.per_contract, rule, mod.cost_rule = (
        mod.per_contract,
        lambda *a: table,
        mod.cost_rule,
        lambda *a: None,
    )
    try:
        b = mod.contract_book(M())
    finally:
        mod.per_contract, mod.cost_rule = old, rule
    assert b["known"].tolist() == [
        days[12]
    ]  # the second one ends on day 28 of 30: its result is not known yet


def test_expected_contract_changes_follow_the_metal():
    from esw.explain.money import _changes, _others

    slow, fast = np.arange(300) // 63, np.arange(300) // 21
    assert _changes({"rolls": slow}, 299, 20) < 1.35 < 1.8 < _changes({"rolls": fast}, 299, 20) < 2.0
    assert _others(0, 10, "gold").startswith("None of the 10") and _others(1, 10, "gold").startswith(
        "1 of 10 other gold funds is"
    )


def test_days_without_an_outcome_get_a_past_case_too():
    n = 200
    d = pd.DataFrame(
        {
            "instrument_id": "IN:X",
            "day": np.arange(n),
            "date": pd.bdate_range("2014-01-01", periods=n),
            "a": np.linspace(-1, 1, n),
        }
    )
    d["dev_bps"], d["y"] = 100.0, (np.arange(n) % 3 == 0).astype(int)
    card = Scorecard({"a": 1}).fit(d.iloc[:150])
    x = past_cases(card, d.iloc[:150], d.iloc[150:195], 5, d.iloc[195:].drop(columns="y"))
    assert len(x) == 5 and x["case_date"].notna().all()


def test_texts_never_quote_later_years():
    assert not [s for s in _strings(templates()) if re.search(r"\b20[12]\d\b", s)]
