"""P13 acceptance: waterfall, basis, fair NAV, street prices, known facts, disconnect report, monitors."""

import re

import numpy as np
import pandas as pd
import pytest

from esw.config import find_repo_root, get_settings
from esw.reporting.wording import has_disclaimer, scan

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()
DER = ST.path("derived")
if not (DER / "waterfall" / "fairnav_daily.parquet").exists():
    pytest.skip("price chain not built", allow_module_level=True)
REP = ROOT / "reports" / "pricing"
REPORTS = ["waterfall_report.md", "basis_report.md", "fairnav_report.md"]


def _der(name):
    return pd.read_parquet(DER / f"{name}.parquet")


def test_ac_13_1_waterfall_reconciles_and_covers():
    w = _der("waterfall/waterfall_daily")
    ok = w["wf_null_reason"].eq("")
    assert w.loc[ok, "wf_residual_bps"].abs().max() < 1
    dev = w["date"].between("2008-01-01", "2023-12-31")
    assert ok[dev].mean() > 0.9
    assert w.loc[~ok, "wf_null_reason"].ne("").all()


def test_ac_13_1_one_row_by_hand():
    """GOLDBEES on 1 Aug 2022: parity from the previous US close, 15% duty, 995 purity, 10 g."""
    w = _der("waterfall/waterfall_daily")
    r = w[w["instrument_id"].eq("IN:INF204KB17I5") & w["date"].eq("2022-08-01")].iloc[0]
    parity = r["g_usd"] * r["fx"] / 31.1034768 * 10 * 0.995 * 1.15
    assert r["parity_inr"] == pytest.approx(parity)
    total = (
        (r["domestic_spot_inr"] / parity)
        * (r["nav"] / (r["k"] * r["domestic_spot_inr"]))
        * (r["close"] / r["nav"])
    )
    assert r["wf_total"] == pytest.approx(1e4 * (total - 1))


def test_ac_13_2_basis_for_every_underlying():
    b = _der("basis/basis_daily")
    want = {"mcx_gold", "mcx_silver", "comex_gold", "comex_silver", "nymex_wti", "nymex_natgas"}
    assert set(b["underlying"]) == want
    for u, g in b[b["date"] < "2020-01-01"].groupby("underlying"):
        cols = ["fair", "mispr_bps", "impl_rate", "backw", "mispr_z"]
        assert (g[cols].notna().mean() > 0.7).all(), u
        if not u.startswith("comex"):  # only the front month is free (D-047)
            assert g["slope"].notna().mean() > 0.6, u


def test_ac_13_2_one_row_by_hand():
    b = _der("basis/basis_daily")
    r = b[b["underlying"].eq("mcx_silver") & b["date"].eq("2022-08-01")].iloc[0]
    d = (r["T1"] - r["date"]).days
    assert r["impl_rate"] == pytest.approx(100 * (r["F1"] / r["S"] - 1) * 365 / d)
    fair = r["S"] * (1 + r["r"] / 100 * d / 365)
    assert r["mispr_bps"] == pytest.approx(1e4 * (r["F1"] - fair) / r["S"])


def test_ac_13_3_fair_nav():
    f = _der("waterfall/fairnav_daily")
    assert (f["fnav_null_reason"].eq("") == f["prem_adj_bps"].notna()).all()
    dev = f[f["date"].le("2019-12-31") & f["instrument_id"].isin(["US:GLD", "US:SLV"])]
    s = dev.dropna(subset=["prem_adj_bps"]).groupby("instrument_id")[["prem_bps", "prem_adj_bps"]].std()
    assert (s["prem_adj_bps"] < 0.7 * s["prem_bps"]).all()  # the clock is most of the US metal premium


def test_ac_13_3_inputs_known_by_decision_time():
    """Changing everything published after the decision time of a day must not change that day."""
    from esw.pricing.layer1 import daily_spot, fill_from_street

    polls = pd.read_parquet(ST.path("curated") / "in_spot_polls.parquet")
    street = pd.read_parquet(ST.path("curated") / "spot_street.parquet")
    for day in ("2016-03-22", "2020-05-05", "2022-08-01"):
        cut = pd.Timestamp(day)
        tau = (cut + pd.Timedelta(days=1, hours=8)).tz_localize("Asia/Kolkata").tz_convert("UTC")
        full = fill_from_street(daily_spot(polls), street)
        p2, s2 = polls.copy(), street.copy()
        p2.loc[p2["known_at"] > tau, "price_inr"] *= 1.3
        s2.loc[s2["known_at"] > tau, "price_inr"] *= 0.7
        part = fill_from_street(daily_spot(p2), s2)
        a, b = (x[x["date"] <= cut].set_index(["metal", "date"])["domestic_spot_inr"] for x in (full, part))
        assert len(a) > 6000 and np.allclose(a, b.reindex(a.index), equal_nan=True)


def test_ac_13_4_street_comparison():
    t = (REP / "waterfall_report.md").read_text(encoding="utf-8")
    assert "Street price, MCX spot and MCX future" in t and "street_vs_mcx_bps" in t


def test_ac_13_5_known_facts_recorded():
    a, b = (pd.read_csv(REP / f"{x}_known_facts.csv") for x in ("waterfall", "basis"))
    assert a["ok"].all()
    missed = b[~b["ok"]]["check"].tolist()  # the one accepted miss is explained in the report
    assert len(missed) == 1 and missed[0].startswith("MCX gold term slope minus T-bill")


def test_ac_13_6_disconnect_examples():
    t = (REP / "waterfall_report.md").read_text(encoding="utf-8")
    assert len(re.findall(r"^### ", t, flags=re.M)) >= 4
    assert t.count("| World price in dollars |") >= 4


@pytest.mark.parametrize("name", REPORTS)
def test_reports_stay_in_the_development_period(name):
    t = (REP / name).read_text(encoding="utf-8")
    assert has_disclaimer(t) and not scan(t)
    late = re.findall(r"\b(?:202[4-9])-\d\d(?:-\d\d)?\b|^\|\s*(?:202[4-9])\s*\|", t, flags=re.M)
    assert not late, late


def test_ac_13_7_forward_log():
    p = ROOT / "outputs" / "forward_log" / "monitors.csv"
    x = pd.read_csv(p, parse_dates=["asof_date"])
    assert (x["asof_date"] > pd.Timestamp(ST.params.DATA_CUTOFF)).all()
    assert not x.duplicated(["asof_date", "monitor", "id", "direction", "revision"]).any()
    days = x[x["monitor"].eq("run_summary")].groupby("market")["asof_date"].nunique()
    assert (days >= 20).all() and set(days.index) == {"US", "IN"}
