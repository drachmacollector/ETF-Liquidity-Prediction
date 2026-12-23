"""P20 acceptance: the one page says what the stored data say, signals are logged live, nothing banned is written."""

import re

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation import held_out
from esw.reporting.wording import has_disclaimer, scan

ST = load_settings()
OUT = ST.path("reports") / "value"
RUN = ST.path("runs") / "20261223-092953_lockbox_in_all" / "oof"


@pytest.fixture(scope="module")
def page() -> str:
    return (OUT / "value_one_page.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def panel() -> pd.DataFrame:
    f = held_out.settings_for("in_all", ST).path("derived") / "pricing" / "pricing_panel.parquet"
    if not f.exists() or not RUN.exists():
        pytest.skip("opened store not on this machine")
    p = pd.read_parquet(f)
    return p[p["group"].isin(["IN_GOLD", "IN_SILVER"])]


def _old_nav(panel) -> pd.Series:
    """Fund-days without a new NAV: London closed (NAV on the London price until March 2026) or the NAV of most funds of the
    metal unchanged."""
    c = pd.read_parquet(held_out.settings_for("in_all", ST).path("curated") / "calendar.parquet")
    london = set(c.loc[c["market"].eq("XLON") & c["is_trading"], "date"])
    still = panel["ret_nav"].abs().lt(5e-5).astype(float).where(panel["ret_nav"].notna())
    most = still.groupby([panel["group"], panel["date"]]).transform("mean") > 0.5
    return most | (~panel["date"].isin(london) & panel["date"].lt("2026-04-01"))


def test_ac_20_1_premium_call_is_the_frozen_exam(page, panel):
    """G1 straight from the exam file: no code of `esw.value` involved."""
    new = panel.loc[~_old_nav(panel), ["instrument_id", "date", "dev_bps"]]
    d = pd.read_parquet(RUN / "dprem_e_h5_IN_core.parquet").merge(new, on=["instrument_id", "date"])
    d = d[d["dev_bps"] >= 100]
    assert f"in {100 * (d['d'] < 0).mean():.0f}% of {len(d)} calls**" in page
    mirae = d[d["instrument_id"].isin(["IN:INF769K01JP9", "IN:INF769K01KG6"])]
    assert f"{(mirae['d'] < 0).sum()} of {len(mirae)}" in page


def test_ac_20_3_rupees_from_the_price_table(page, panel):
    """G3 without `esw.value`: money traded times distance from NAV plus the usual premium, average price of the day."""
    ok = panel["date"].ge("2024") & panel["volume"].gt(0) & panel["prem_bps"].notna() & ~_old_nav(panel)
    x = panel[ok]
    dev = 1e4 * (x["traded_value"] / x["volume"] / x["nav"] - 1) - x["b_bps"]
    crore = x["volume"] * x["nav"] / 1e7 * dev / 1e4  # units bought times their NAV times the distance
    assert f"Rs {round(crore[dev >= 50].sum(), -2):,.0f} crore too much" in page
    assert f"gave away about Rs {round(-crore[dev <= -50].sum(), -2):,.0f} crore" in page


def test_ac_20_4_price_chain_adds_up():
    from esw.value import price_chain as ch

    s = held_out.settings_for("in_all", ST)
    for fund in ("GOLDBEES", "GOLDETF", "SILVERAG"):
        d = ch.load(s, fund)
        for a, b in (("2026-01-29", "2026-10-30"), ("2024-07-01", "2025-10-15")):
            c = ch.between(d, a, b)
            px = d.set_index("date")["close"]
            assert np.isclose(sum(c["points"].values()), 100 * (px[c["to"]] / px[c["from"]] - 1))


def test_ac_20_2_alarm_table_lists_misses_and_false_alarms():
    t = (OUT / "value_annex.md").read_text(encoding="utf-8")
    assert "| false " in t and "23 Jul 2024" in t and "23 Mar 2026" in t


def test_ac_20_5_signals_are_in_the_forward_log():
    log = pd.read_csv(ST.path("outputs") / "forward_log" / "monitors.csv")
    a = log[log["monitor"].eq("market_alarm")]
    assert set(a["id"]) == {"gold", "silver"} and set(a["direction"]) <= {"calm", "PRESSURE", "ALARM"}
    assert log["monitor"].eq("premium_call").any() and log["monitor"].eq("buy_other_fund").any()
    late = pd.to_datetime(a["logged_at_utc"]) > pd.to_datetime(a["decision_time_utc"])
    assert (a["backfilled"].astype(bool) == late).all()


def test_ac_20_6_texts(page):
    for f in OUT.glob("*.md"):
        t = f.read_text(encoding="utf-8")
        assert not scan(t) and has_disclaimer(t), f.name
    for name in re.findall(r"`(value_\w+\.png)`", page):
        assert (OUT / name).exists()
    assert len(page.split()) < 1100, "one page"
