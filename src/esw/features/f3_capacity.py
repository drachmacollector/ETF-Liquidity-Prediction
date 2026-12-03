"""F3 capacity and constraints (family CRE): registered-share headroom and active operational events,
each used only from its `known_at`."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import FeatureContext, feature
from esw.features.util import roll, shift

CONSTRAINT_TYPES = {
    "creation_suspended",
    "creation_limited",
    "subscription_halt_fof",
    "subscription_halt_etf_direct",
    "industry_cap_stop",
    "prospectus_risk_warning",
}
# Separate catalogue events that end a constraint (D-023): a constraint is active from its known_at until
# the earlier of its own ended_known_at and the known_at of the first later resolving event for the same
# instrument. A constraint with neither decays after DECAY_DAYS calendar days, except industry_cap_stop
# (the industry-wide overseas limit, genuinely open-ended until lifted).
RESOLVED_BY = {
    "creation_suspended": {"creation_resumed", "registration_effective"},
    "creation_limited": {"creation_resumed", "registration_effective"},
    "prospectus_risk_warning": {"registration_effective", "creation_resumed"},
    "subscription_halt_fof": {"subscription_resume_fof"},
    "subscription_halt_etf_direct": {"subscription_resume_fof"},
    "industry_cap_stop": {"subscription_resume_fof"},
}
DECAY_DAYS = 90
NO_DECAY = {"industry_cap_stop"}


def constraint_spans(events: pd.DataFrame, types: set[str]) -> pd.DataFrame:
    """One row per (event, instrument): known_at and the time the end became known (NaT = open)."""
    ev = events[events["known_at"].notna()]
    rows = []
    for r in ev[ev["type"].isin(types)].itertuples(index=False):
        for iid in [i for i in r.instrument_ids.split(";") if i]:
            res = ev[
                ev["type"].isin(RESOLVED_BY.get(r.type, set()))
                & (ev["known_at"] > r.known_at)
                & ev["instrument_ids"].str.split(";").apply(lambda v, x=iid: x in v)
            ]
            ends = [
                t for t in (r.ended_known_at, res["known_at"].min() if len(res) else pd.NaT) if pd.notna(t)
            ]
            end = min(ends) if ends else pd.NaT
            if pd.isna(end) and r.type not in NO_DECAY:
                end = r.known_at + pd.Timedelta(days=DECAY_DAYS)
            rows.append(
                {
                    "event_id": r.event_id,
                    "type": r.type,
                    "instrument_id": iid,
                    "known_at": r.known_at,
                    "end_known_at": end,
                }
            )
    return pd.DataFrame(rows, columns=["event_id", "type", "instrument_id", "known_at", "end_known_at"])


def _remaining_asof(ctx: FeatureContext) -> pd.Series:
    cap = ctx.capacity[ctx.capacity["metric"] == "registered_shares_remaining"]
    out = pd.Series(np.nan, index=ctx.df.index)
    for iid, g in cap.groupby("instrument_id"):
        rows = ctx.df.index[ctx.df["instrument_id"] == iid]
        if len(rows) == 0:
            continue
        tau = ctx.df.loc[rows, "tau"].sort_values()
        g = g.sort_values("known_at").assign(
            known_at=lambda x: pd.to_datetime(x["known_at"], utc=True).astype("datetime64[ns, UTC]")
        )
        tau = pd.to_datetime(tau, utc=True).astype("datetime64[ns, UTC]")
        m = pd.merge_asof(
            pd.DataFrame({"tau": tau.reset_index(drop=True), "row": tau.index.to_numpy()}),
            g[["known_at", "value"]].astype({"value": float}),
            left_on="tau",
            right_on="known_at",
        )
        # a remaining count is informative for ~60 trading days after it is published
        age = (m["tau"] - m["known_at"]).dt.days
        out.loc[m["row"].values] = m["value"].where(age <= 90).values
    return out


@feature(
    "f3_reg_headroom_pct",
    "CRE",
    {"US"},
    False,
    1,
    "pct",
    ["capacity.registered_shares_remaining", "nav_daily.shares_out"],
    "registered shares remaining / shares outstanding (8-K disclosures, by known_at; null otherwise)",
)
def f3_reg_headroom_pct(ctx):
    so = ctx.df["shares_out"].where(ctx.df["shares_out"] > 0)
    return _remaining_asof(ctx) / so


@feature(
    "f3_headroom_days",
    "CRE",
    {"US"},
    False,
    21,
    "days",
    ["capacity", "nav_daily.shares_out"],
    "registered remaining / average daily net creations over 20 days (capped 250)",
)
def f3_headroom_days(ctx):
    so = ctx.df["shares_out"].where(ctx.df["shares_out"] > 0)
    cre = (so - shift(ctx.df, so, 1)).clip(lower=0)
    avg = roll(ctx.df, cre, 20, "mean", 10)
    rem = _remaining_asof(ctx)
    return (rem / avg.where(avg > 0)).clip(upper=250).where(rem.notna())


def _active(ctx: FeatureContext, types: set[str]) -> tuple[pd.Series, pd.Series]:
    """(active flag, known_at of the earliest active constraint) for constraints known by τ(t) and not yet
    known to have ended."""
    sp = constraint_spans(ctx.events, types)
    active = pd.Series(0.0, index=ctx.df.index)
    known = pd.Series(pd.NaT, index=ctx.df.index, dtype="datetime64[ns, UTC]")
    tau = ctx.df["tau"]
    for r in sp.itertuples(index=False):
        on = (ctx.df["instrument_id"] == r.instrument_id) & (tau >= r.known_at)
        if pd.notna(r.end_known_at):
            on &= tau < r.end_known_at
        active[on] = 1.0
        known[on] = known[on].where(known[on].notna() & (known[on] <= r.known_at), r.known_at)
    return active, known


@feature(
    "f3_constraint_active",
    "CRE",
    {"US", "IN"},
    True,
    1,
    "flag",
    ["operational_event"],
    "an active creation/subscription constraint applies to the instrument (known by τ(t))",
)
def f3_constraint_active(ctx):
    return _active(ctx, CONSTRAINT_TYPES)[0]


@feature(
    "f3_constraint_age",
    "CRE",
    {"US", "IN"},
    True,
    1,
    "days",
    ["operational_event"],
    "trading days since the active constraint became known (0 on the first row it is known; null if none)",
)
def f3_constraint_age(ctx):
    a, k = _active(ctx, CONSTRAINT_TYPES)
    pos = ctx.df.groupby("instrument_id", sort=False).cumcount()
    act = a > 0
    first = pos[act].groupby([ctx.df.loc[act, "instrument_id"], k[act]]).transform("min")
    out = pd.Series(np.nan, index=ctx.df.index)
    out[act] = (pos[act] - first).astype(float)
    return out


@feature(
    "f3_peer_constraint_active",
    "CRE",
    {"US", "IN"},
    True,
    1,
    "flag",
    ["operational_event", "instrument.subgroup"],
    "any other instrument in the same market and subgroup has an active constraint",
)
def f3_peer_constraint_active(ctx):
    a = _active(ctx, CONSTRAINT_TYPES)[0]
    d = ctx.df.assign(a=a)
    tot = d.groupby(["subgroup", "date"])["a"].transform("sum")
    return ((tot - d["a"]) > 0).astype(float)
