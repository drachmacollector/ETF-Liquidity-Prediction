"""P14 acceptance: targets v2, composite, trade outcomes, gates, target card."""

import re

import numpy as np
import pandas as pd
import pytest

from esw.config import find_repo_root, get_settings
from esw.reporting.wording import has_disclaimer, scan

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()
LAB = ST.path("derived") / "labels"
if not (LAB / "trade_outcomes.parquet").exists():
    pytest.skip("targets not built", allow_module_level=True)
REP = ROOT / "reports" / "labels"
HS = ST.params_v2.HORIZONS


@pytest.fixture(scope="module")
def t():
    return pd.read_parquet(LAB / "targets_v2.parquet")


@pytest.fixture(scope="module")
def o():
    return pd.read_parquet(LAB / "trade_outcomes.parquet")


def test_ac_14_1_reversion_targets(t):
    for h in HS:
        r = t[f"rev_h{h}"]
        assert r[~t["E"]].isna().all() and set(r.dropna().unique()) <= {0.0, 1.0}
        assert t[f"dprem_h{h}"].notna().mean() > 0.8
    e = t[t["E"]]
    ok = e[[f"rev_h{h}" for h in HS]].dropna()
    assert (ok["rev_h1"] <= ok["rev_h3"]).all() and (ok["rev_h3"] <= ok["rev_h5"]).all()


def test_ac_14_1_five_random_cases_by_hand(t):
    """Recompute `rev_h5` from premiums alone for random development days."""
    e = t[t["E"] & t["rev_h5"].notna() & t["group"].eq("IN_GOLD") & t["date"].lt("2023-12-01")]
    for r in e.sample(5, random_state=1).itertuples():
        g = t[t["instrument_id"].eq(r.instrument_id)].sort_values("date").reset_index(drop=True)
        i = g.index[g["date"].eq(r.date)][0]
        base = r.prem_bps - r.dev_bps
        nxt = g["prem_bps"].iloc[i + 1 : i + 6]
        hit = (np.sign(r.dev_bps) * (nxt - base) <= 0.5 * abs(r.dev_bps) + 1e-9).any()
        assert hit == bool(r.rev_h5)


def test_ac_14_2_layer1_and_basis_targets():
    x = pd.read_parquet(LAB / "targets_layer1.parquet")
    assert set(x["metal"]) == {"gold", "silver"}
    assert x.loc[x["lp_null_reason"].str.startswith("duty"), "lp_rev_h5"].isna().all()
    b = pd.read_parquet(LAB / "targets_basis.parquet").sort_values(["underlying", "date"])
    assert b["underlying"].nunique() == 6
    assert b.loc[b["expiry_excluded"], ["bas_rev_h5", "dmispr_h5"]].isna().all().all()
    later = b.groupby("underlying")["contract_id_1"].shift(-1)
    assert b.loc[later.ne(b["contract_id_1"]), "dmispr_h1"].isna().all()  # never across a contract change


def test_ac_14_3_breakdown_and_composite(t):
    for h in HS:
        y, c = t[f"y_h{h}"], t[f"y_comp_h{h}"]
        both = y.notna()
        assert (c[both] >= y[both]).all() and c[~t["eligible"].eq(True)].isna().all()
    n = t[["y_h5", "y_comp_h5"]].sum()
    assert n["y_comp_h5"] > n["y_h5"]


def test_ac_14_4_every_trade_and_horizon(o):
    want = {("IN", x) for x in ("T-RICH", "T-CHEAP", "T-PEER", "T-CARRY", "T-BUYER")}
    want |= {("US", x) for x in ("T-RICH", "T-CHEAP", "T-BUYER")}
    assert want == set(zip(o["market"], o["trade"], strict=True))
    assert set(o["hold_max"]) == {1, 3, 5, 10, 20}
    ok = o[o["status"].eq("ok")]
    x = ok[ok["trade"].ne("T-BUYER")]
    assert (x["cost_bps"] > 0).all()
    assert ((x["gross_bps"] - x["cost_bps"] - x["net_bps"]).abs() < 1e-6).all()
    assert (x["exit_date"] > x["entry_date"]).all() and (x["entry_date"] > x["date"]).all()


def test_ac_14_4_development_only(o):
    us = o["market"].eq("US")
    for c in ("date", "window_end"):
        assert o.loc[us, c].max() <= pd.Timestamp(ST.params.DEV_END)
        assert o.loc[~us, c].max() <= pd.Timestamp(ST.params_v2.INDIA_DEV_END)


def test_ac_14_4_one_trade_by_hand(o):
    """Gross result of a T-CHEAP trade from raw closes and settlements of the contract held."""
    p = pd.read_parquet(
        ST.path("derived") / "pricing" / "pricing_panel.parquet", columns=["instrument_id", "date", "close"]
    )
    f = pd.read_parquet(ST.path("curated") / "futures_daily.parquet")
    b = pd.read_parquet(ST.path("derived") / "basis" / "basis_daily.parquet")
    near = b[b["underlying"].eq("mcx_gold")].set_index("date")["contract_id_1"]
    x = o[o["trade"].eq("T-CHEAP") & o["market"].eq("IN") & o["group"].eq("IN_GOLD") & o["status"].eq("ok")]
    x = x[x["size"].eq("small_1L") & x["hold_max"].eq(20) & x["exit_exec_lag"].eq(1)]
    c0, c1 = x["entry_date"].map(near), x["exit_date"].map(near)
    r = x[c0.eq(c1)].iloc[100]  # no contract change while the trade is open
    px = p[p["instrument_id"].eq(r["instrument_id"])].set_index("date")["close"]
    s = f[f["contract_id"].eq(near[r["entry_date"]])].drop_duplicates("date").set_index("date")["settle"]
    etf = px[r["exit_date"]] / px[r["entry_date"]] - 1
    fut = s[r["exit_date"]] / s[r["entry_date"]] - 1
    assert r["gross_bps"] == pytest.approx(1e4 * (etf - fut), abs=0.01)


def test_ac_14_5_gates():
    g = pd.read_csv(REP / "gates_v2.csv")
    core = g[g["gate"].str.contains("core funds|fund-months|Breakdown")]
    assert core["passed"].all()
    failed = g[~g["passed"]]["gate"]
    assert failed.str.startswith("Elevated mispricing rows").all()  # handled by a recorded decision
    if len(failed):
        assert "D-050" in (ROOT / "records" / "DECISIONS.md").read_text(encoding="utf-8")


def test_ac_14_6_target_card():
    card = (REP / "target_card_v2.md").read_text(encoding="utf-8")
    assert has_disclaimer(card) and not scan(card)
    for line in card.splitlines():  # held-out splits: counts only
        if "_lockbox" in line and line.count("|") > 5:
            assert line.count("held out") == 3, line
    assert not re.findall(r"\b202[4-9]-\d\d", card)
    c = pd.read_csv(REP / "event_counts_v2.csv")
    assert c.loc[c["split"].str.endswith("lockbox"), ["events", "rate"]].isna().all().all()
