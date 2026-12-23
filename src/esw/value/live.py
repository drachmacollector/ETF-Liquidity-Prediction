"""The three signals of P20 for the days after the research data, for the forward log (`esw monitors`):

| monitor | logged | says |
|---|---|---|
| `market_alarm` | every day, gold and silver | calm, PRESSURE or ALARM (`esw.value.market_alarm`) |
| `premium_call` | when a fund is unusually dear, 1% or more | how much of the premium should be gone in 1, 3 and 5 days |
| `buy_other_fund` | when a fund is 2% dear and another one at least 0.5% cheaper | which fund of the same metal to take instead (F60) |

Rules as fixed in D-072. The history up to 16 November 2026 comes from `esw value build` (`data/derived/value/`)."""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.monitors.rules import COLUMNS, _frame, _texts
from esw.value import market_alarm as ma
from esw.value import overpaid as op
from esw.value import premium_call as pc
from esw.value.metals import KEY, fund_days
from esw.value.study import STORE

MONITORS = ("market_alarm", "premium_call", "buy_other_fund")


def with_last_day(live: Settings) -> Settings:
    """The live settings, with the last day of the live store as their cutoff."""
    last = (live.path("curated") / "DATA_CUTOFF.txt").read_text(encoding="utf-8").strip()
    return live.model_copy(update={"params": live.params.model_copy(update={"DATA_CUTOFF": dt.date.fromisoformat(last)})})  # fmt: skip


def build_signals(live: Settings) -> pd.DataFrame:
    """Price chain and signals of the live store (about 7 seconds)."""
    if not live.paths.derived.startswith("data/live"):  # also a shortened copy of it, for checks
        raise ValueError(f"only the live store may be read here, not {live.paths.derived}")
    from esw.features.build import build_features
    from esw.models import inputs
    from esw.waterfall.build import build_layer1, build_waterfall
    from esw.waterfall.fairnav import build_fairnav

    for f in (build_layer1, build_waterfall, build_fairnav):
        f(live)
    build_features(live, ("IN",))
    inputs._TABLES.pop(("IN", str(live.path("derived")), True), None)  # rebuilt just now
    return inputs.signal_table("IN", live, frozen=True)


def change_cards(settings: Settings, year: int) -> dict:
    """The frozen forecast of the change of a premium, fitted on everything before `year`: horizon -> model."""
    from esw.evaluation import splits, tasks
    from esw.models import inputs
    from esw.models.train import CardShares, read_configs

    c, out = read_configs(settings)["rev_IN_core"], {}
    days = splits.market_days("IN", settings)
    for h in pc.HORIZONS:
        t = tasks.Task("dprem_e", h, "IN", "core")
        f = ma.year_fold(year, days, settings.params.EMBARGO)
        out[h] = CardShares(c, h).fit(splits.split(inputs.load(t, settings), f, settings, days, t.lookahead(settings))[0])  # fmt: skip
    return out


def live_calls(p: pd.DataFrame, signals: pd.DataFrame, cards: dict[int, dict], history: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:  # fmt: skip
    """`premium_call.forecast` for the new days: history and new days in one table, so that the repair can use both.
    `p`: fund days of the live store (`ahead` not needed); `cards`: year -> `change_cards`."""
    new = p[p["unusual"] & (p["date"] > history["date"].max())]
    x = new[[*KEY, "metal", "fund", "mirae", "dev_bps", "prem_bps"]].merge(signals.drop(columns=["dev_bps", "prem_bps"], errors="ignore"), on=KEY)  # fmt: skip
    parts = []
    g = p.groupby("instrument_id")["prem_bps"]
    for h in pc.HORIZONS:
        later = p[KEY].assign(d=g.shift(-h) - p["prem_bps"])
        y = x.merge(later, on=KEY, how="left").assign(horizon=h)
        for year, i in y.groupby(y["date"].dt.year).groups.items():
            y.loc[i, "card"] = cards[year][h].predict(y.loc[i])[:, 1]
        parts.append(y)
    keep = ["horizon", "metal", "fund", "mirae", "dev_bps", "prem_bps", "d", "card", *KEY]
    y = pd.concat(parts, ignore_index=True).reindex(columns=keep)
    y = pc.shares(y, y["dev_bps"])
    return pc.forecast(
        pd.concat([history.reindex(columns=[*y.columns, "simple_share"]), y], ignore_index=True), days
    )


def _record(done: pd.DataFrame, evening: pd.Timestamp) -> str:
    """How such calls did, counting only outcomes known on that evening."""
    x = done[done["known"] <= evening].tail(pc.LAST)
    return f"Of the last {len(x)} such calls {int((x['fell'] > 0).sum())} came down within 5 days."


def _call_rows(
    calls: pd.DataFrame, stage: pd.DataFrame, after: pd.Timestamp, days: pd.DatetimeIndex
) -> pd.DataFrame:
    w = calls.pivot_table(index=[*KEY, "metal", "fund", "dev_bps", "prem_bps"], columns="horizon", values="said").reset_index()  # fmt: skip
    w = w[(w["dev_bps"] >= pc.CALL_BPS) & (w["date"] > after)].merge(stage[["metal", "date", "stage"]], on=["metal", "date"], how="left")  # fmt: skip
    if w.empty:
        return pd.DataFrame(columns=COLUMNS)
    done = calls[calls["horizon"].eq(5) & (calls["dev_bps"] >= pc.CALL_BPS) & calls["fell"].notna()].sort_values("date")  # fmt: skip
    done = done.assign(known=days[np.minimum(days.searchsorted(done["date"]) + 5, len(days) - 1)])
    record = [_record(done, d) for d in w["date"]]
    care = np.where(w["stage"].eq("PRESSURE"), " Careful: pressure is building in this market, the premium can rise first.", "")  # fmt: skip
    return _frame(
        w, market="IN", monitor="premium_call", id=w["instrument_id"], name=w["fund"], direction="dear", value=w[5], unit="bps", threshold=pc.CALL_BPS,
        text=_texts("{} is {:.1f}% dearer than usual. Expected to be gone: {:.1f} points in 1 day, {:.1f} in 3, {:.1f} in 5 trading days. {}{}",
                    w["fund"], w["dev_bps"] / 100, w[1] / 100, w[3] / 100, w[5] / 100, record, care),
    )  # fmt: skip


def _alarm_rows(d: pd.DataFrame, after: pd.Timestamp) -> pd.DataFrame:
    d = d[d["date"] > after]
    say = {"calm": "No market-wide stress.", "PRESSURE": "Pressure is building: premiums can rise first and break away within days.",
           "ALARM": "Half or more of the funds are at HIGH: the market is breaking away or about to."}  # fmt: skip
    place = lambda v: [f"{100 * x:.0f}%" if np.isfinite(x) else "an unknown share" for x in v]  # noqa: E731
    return _frame(
        d, market="IN", monitor="market_alarm", id=d["metal"], name="Indian " + d["metal"] + " ETFs", direction=d["stage"], value=100 * d["share_high"], unit="% of funds at HIGH",
        threshold=100 * ma.SHARE_HIGH,
        text=_texts("Indian {} ETFs: {}. {} Trading is {:.1f} times normal (busier than on {} of all evenings), the metal in India is dearer against import cost than on {}, {} of the funds are at HIGH, {}.",
                    d["metal"], d["stage"], d["stage"].map(say), d["busy"], place(d["busy_place"]), place(d["india_place"]), place(d["share_high"]), [f"the middle fund is {g / 100:.1f}% off" if np.isfinite(g) else "no new NAV today, so no gap" for g in d["gap"]]),
    )  # fmt: skip


def _other_rows(o: pd.DataFrame, ids: dict[str, str], after: pd.Timestamp) -> pd.DataFrame:
    if o.empty or not (o["date"] > after).any():
        return pd.DataFrame(columns=COLUMNS)
    o = o[o["date"] > after]
    note = np.where(o["metal"].eq("gold"), "", " In silver this has not paid reliably.")
    return _frame(
        o, market="IN", monitor="buy_other_fund", id=o["fund"].map(ids), name=o["fund"], direction=o["other"], value=o["cheaper by"], unit="bps", threshold=op.SWITCH_GAIN,
        text=_texts("{} is {:.1f}% dearer than usual. Buy candidate instead: {}, {:.1f}% cheaper after costs.{}", o["fund"], o["dear"] / 100, o["other"], o["cheaper by"] / 100, note),
    )  # fmt: skip


def _cost_model(store: Settings, live: Settings, after: pd.Timestamp):
    """The measured trading costs of `esw.trading.spread`, with the prices of the new days added."""
    from esw.trading.spread import SpreadModel, load_official

    cols = ["instrument_id", "date", "open", "high", "low", "close", "traded_value", "split_factor_applied"]
    old, new = (pd.read_parquet(s.path("curated") / "px_daily.parquet", columns=cols) for s in (store, live))
    px = pd.concat([old[old["date"] <= after], new[new["date"] > after]], ignore_index=True)
    return SpreadModel(load_official(settings=store), px[px["instrument_id"].str.startswith("IN:")])


def compute(live: Settings, base: Settings | None = None) -> dict:
    """Everything the log, the report and the brief need for the days after DATA_CUTOFF: `stages`, `calls` (with history),
    `other`, `p`, `signals`."""
    from esw.evaluation import held_out
    from esw.evaluation.splits import market_days

    base = base or get_settings()
    after, folder = pd.Timestamp(base.params.DATA_CUTOFF), base.path("derived") / "value"
    if not (folder / "calls.parquet").exists():
        raise FileNotFoundError("run `esw value build` first")
    live, store = with_last_day(live), held_out.settings_for(STORE, base)
    signals = build_signals(live)
    p, days = fund_days(live, "2024-01-01"), market_days("IN", live)
    new = p[p["date"] > after]
    years = sorted(new["date"].dt.year.unique())
    past, history = (pd.read_parquet(folder / f"{n}.parquet") for n in ("stages", "calls"))
    if new.empty:
        return {
            "after": after,
            "stages": past.iloc[:0],
            "calls": history,
            "other": pd.DataFrame(),
            "p": p,
            "days": days,
            "signals": signals,
        }
    # market alarm: places among all evenings since 2010, history plus new days
    raw = ["metal", "date", "funds", "gap", "side", "traded", "india_z", "busy"]
    now = ma.pressure_inputs(p, signals[[*KEY, "f6_lp_z"]])
    d = ma.pressure(pd.concat([past[raw], now.loc[now["date"] > after, raw]], ignore_index=True))
    late = signals[signals["date"] > after]
    chances = pd.concat([ma.fund_chances(store, late[late["date"].dt.year.eq(y)], ma.yearly_card(store, y)) for y in years])  # fmt: skip
    share = ma.alarm(chances, p, base.params_v2.THR_HIGH["IN"][5])
    d = ma.stages(d[d["date"] > after], share)
    calls = history
    if new["unusual"].any():
        calls = live_calls(p, signals, {y: change_cards(store, y) for y in years}, history, days)
    o = op.other_fund(p, live, days, model=_cost_model(store, live, after))
    return {"after": after, "stages": d, "calls": calls, "other": o, "p": p, "days": days, "signals": signals}  # fmt: skip


def value_rows(live: Settings, base: Settings | None = None) -> pd.DataFrame:
    """All lines of the three monitors for the days after DATA_CUTOFF."""
    x = compute(live, base)
    ids = x["p"].drop_duplicates("fund").set_index("fund")["instrument_id"].to_dict()
    parts = [_alarm_rows(x["stages"], x["after"]), _call_rows(x["calls"], x["stages"], x["after"], x["days"]), _other_rows(x["other"], ids, x["after"])]  # fmt: skip
    parts = [y for y in parts if len(y)]
    return (
        pd.concat(parts, ignore_index=True).reindex(columns=COLUMNS)
        if parts
        else pd.DataFrame(columns=COLUMNS)
    )


def newest_days(live: Settings, base: Settings | None = None) -> dict[str, pd.DataFrame]:
    """How the rules did on the days after the research data. No rule was chosen on them."""
    x = compute(live, base)
    c = x["calls"]
    c = c[c["horizon"].eq(5) & c["dev_bps"].ge(pc.CALL_BPS) & c["date"].gt(x["after"])]
    c = c.merge(x["stages"][["metal", "date", "stage"]], on=["metal", "date"], how="left")
    d = x["stages"]
    s = ma.spells(d, d["stage"].ne("calm"), "2000", "2100")
    t = pd.DataFrame([{"first day": d["date"].min(), "last day": d["date"].max(), "largest middle gap, bps": d["gap"].max(), "evenings on": int(d["stage"].ne("calm").sum()), "breaks": int(d["break_"].sum())}])  # fmt: skip
    return {"new_calls": c[["date", "fund", "mirae", "size", "said", "fell", "stage"]].sort_values(["date", "fund"]), "new_alarm": s, "new_days": t}  # fmt: skip
