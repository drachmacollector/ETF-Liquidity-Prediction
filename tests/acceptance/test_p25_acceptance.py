"""P25: rule committed first, stored tables are what the code makes today, live code equals test code, old logs and cards untouched."""

import json
import subprocess

import numpy as np
import pandas as pd
import pytest

from esw.config import get_settings
from esw.evaluation.prereg import text_sha256
from esw.screen import after, cases, correct, live, record, report
from esw.screen import run as RUN
from esw.value.metals import KEY

S0 = get_settings()
D = S0.path("derived") / "screen"
pytestmark = pytest.mark.skipif(not (D / "cases_all.parquet").exists(), reason="tables of P25 are not here")


@pytest.fixture(scope="module")
def desk():
    return {n: pd.read_parquet(S0.root / "data" / "desk" / f"{n}.parquet") for n in ("funds", "risk", "stages", "days", "exam_risk")}  # fmt: skip


@pytest.fixture(scope="module")
def days(desk):
    return pd.DatetimeIndex(desk["days"]["date"])


@pytest.fixture(scope="module")
def whole():
    return pd.read_parquet(D / "cases_all.parquet")


def git(*a):
    return subprocess.run(["git", *a], cwd=S0.root, capture_output=True, text=True, encoding="utf-8", check=True).stdout  # fmt: skip


def test_rule_file_is_the_committed_one_and_older_than_every_run():
    assert text_sha256(S0.root / RUN.RULE_FILE) == RUN.RULE_HASH
    assert RUN.RULE_HASH in (S0.root / "records" / "DECISIONS.md").read_text(encoding="utf-8")
    first = pd.Timestamp(git("log", "--format=%cI", "--", RUN.RULE_FILE).split()[-1]).tz_convert("UTC")
    runs = sorted(p.name for p in S0.path("runs").glob("*_screen"))
    assert pd.to_datetime(runs[0][:15], format="%Y%m%d-%H%M%S", utc=True) > first
    assert len(git("log", "--format=%h", "--", RUN.RULE_FILE).split()) == 1


def test_cases_are_those_of_the_exam():
    from esw.brief.exam import high_evenings

    e = pd.read_parquet(S0.root / "data" / "desk" / "base_exam_risk.parquet")
    h = high_evenings({"exam_risk": e}, cases.limits(S0)[1])
    x = pd.read_parquet(D / "cases.parquet")
    x = x[x["level"].eq("HIGH")]
    for m in ("gold", "silver"):
        for name, on in (("storms", x["storm"]), ("outside", ~x["storm"])):
            g = x[on & x["metal"].eq(m)]
            assert (len(g), g["y"].sum()) == (h.loc[(m, name), "evenings"], h.loc[(m, name), "followed"])


def test_stored_chances_are_what_the_code_makes(whole):
    x, name = pd.read_parquet(D / "cases.parquet"), json.loads((D / "summary.json").read_text())["chosen"]
    np.testing.assert_allclose(x["corrected"], correct.known_on_the_day(x, whole, correct.CANDIDATES[name]))
    again = RUN.choose(whole)
    assert again[0] == name


def test_later_outcomes_do_not_change_earlier_chances(whole):
    day = pd.Timestamp("2025-10-13")
    x = whole[whole["date"].le(day)]
    turned = whole.assign(y=np.where(whole["known"] > day, 1 - whole["y"], whole["y"]))
    for rule in after.VERSIONS.values():
        np.testing.assert_array_equal(correct.known_on_the_day(x, whole, rule), correct.known_on_the_day(x, turned, rule))  # fmt: skip


def test_live_code_gives_the_chances_of_the_test(desk, days, whole):
    from esw.monitors.live import live_settings

    x = live.evenings(S0, desk)
    c = live.all_cases(S0, live_settings(S0), x, days)
    assert not c.duplicated(KEY).any()
    for day in ("2025-10-14", "2026-01-23", "2026-03-23", "2026-10-15"):
        d = pd.Timestamp(day)
        t = whole[whole["date"].eq(d)]
        t = t.assign(want=correct.known_on_the_day(t, whole, live.RULE))
        m = live.corrected(x, c, d).merge(t[[*KEY, "want"]], on=KEY)
        assert len(m) == len(t) >= 5
        np.testing.assert_allclose(m["corrected"], m["want"])


def test_live_outcomes_equal_the_research_outcomes(whole):
    from esw.monitors.live import live_settings

    y = live.outcomes(live_settings(S0), pd.Timestamp("2025-06-30")).dropna(subset=["y"])
    m = whole.merge(y, on=KEY, suffixes=("", "_live"))
    assert len(m) > 8000
    assert (m["y"] == m["y_live"]).all()


def test_lines_of_an_evening(desk, days):
    from esw.monitors.live import live_settings

    x = live.evenings(S0, desk)
    c, day = live.all_cases(S0, live_settings(S0), x, days), pd.Timestamp("2026-01-23")
    n = live.lines(live.corrected(x, c, day), day, pd.Timestamp("2026-01-23 23:40", tz="Asia/Kolkata"), days, "test")  # fmt: skip
    assert {"GOLDETF", "SILVERAG"} <= set(n["fund"]) and n["in_time"].all()
    assert n["corrected_pct"].between(0, 100).all() and not n.duplicated("fund").any()
    assert not live.in_time(pd.Timestamp("2026-01-27 08:00", tz="Asia/Kolkata"), day, days)


def test_record_counts_only_what_was_known(desk, days):
    now = record.count(desk, days[days.searchsorted(pd.Timestamp("2026-12-01"))], days, "silver", "HIGH", S0)
    x = pd.read_parquet(D / "cases.parquet")
    x = x[x["metal"].eq("silver") & x["level"].eq("HIGH")]
    q = x[x["tense"] & ~x["storm"]]
    assert now.pop("tense, outside the storms") == (len(q), int(q["y"].sum()))
    assert now == {k: (int((x["tense"] == v).sum()), int(x.loc[x["tense"] == v, "y"].sum())) for k, v in (("calm", False), ("tense", True))}  # fmt: skip
    then = record.count(desk, pd.Timestamp("2025-10-14"), days, "silver", "HIGH", S0)
    assert set(then) == {"calm", "tense"}  # nobody knew then which months would be the storms
    assert sum(h for _, h in then.values()) <= 1 and sum(n for n, _ in then.values()) < 40


def test_page_is_the_one_the_code_writes():
    assert (S0.root / report.OUT).read_text(encoding="utf-8") == report.page(S0)


def test_old_logs_and_cards_are_untouched():
    from esw.contra.run import RULE_HASH as CONTRA  # noqa: F401

    tag = "fallback-2026-12-23"
    assert not git("diff", "--name-only", tag, "--", "config/model_configs", "config/pre_registration.md", "src/esw/value", "src/esw/models", "src/esw/monitors").strip()  # fmt: skip
    old = git("show", f"{tag}:outputs/forward_log/monitors.csv").splitlines()
    assert (S0.root / "outputs/forward_log/monitors.csv").read_text(encoding="utf-8").splitlines()[: len(old)] == old  # fmt: skip
