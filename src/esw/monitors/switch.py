"""Monitor `metal_or_future` (P17): what the gold-fund rule of `esw.trading.gold_switch` says today.

Logged every day, like `cheapest_fund`. It states the average gap of the last ten days and what to do, never how the rule
has done since 2024: those years stay closed until MI-11.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.monitors.rules import _frame, _texts
from esw.trading.gold_switch import Costs, cost_rule, first_live, load_market, signal

KEPT = 0.5  # share of the quoted gap that was kept until the next contract change, 2015 to 2023


def live_market(live: Settings):
    """The market table of the live store, up to its own last day."""
    last = (live.path("curated") / "DATA_CUTOFF.txt").read_text(encoding="utf-8").strip()
    cut = live.model_copy(
        update={"params": live.params.model_copy(update={"DATA_CUTOFF": dt.date.fromisoformat(last)})}
    )
    return load_market("gold", cut, frozen=True)


def metal_or_future(m, costs: Costs | None = None) -> pd.DataFrame:
    """One row per day. The reading of a day uses that day's prices and is acted on the next day."""
    costs = costs or Costs()
    rule = cost_rule(m, costs)
    known = (
        pd.DataFrame(signal(m, rule.n_days)).shift(-1).to_numpy(copy=True)
    )  # `signal` is as of the next morning
    last = pd.DataFrame(m.cheap[-rule.n_days :]).mean().to_numpy()
    known[-1] = last
    k = first_live(m, rule.fresh_days)
    gap = np.where(k >= 0, known[np.arange(len(k)), k], np.nan)
    d = pd.DataFrame({"date": m.dates, "gap": gap, "k": k}).dropna()
    say = np.where(d["gap"] > rule.enter, "futures", np.where(d["gap"] < rule.leave, "metal", "no change"))
    what = {
        "futures": "Hold the future with T-bills instead of metal.", "metal": "Hold metal.",
        "no change": "Keep what you hold: the gap does not pay for a change.",
    }  # fmt: skip
    save = [
        f" Expected saving about Rs {KEPT * g:.0f} lakh per Rs 100 crore until the next contract change, before the cost "
        "of changing, with wide swings." if s == "futures" else "" for g, s in zip(d["gap"], say, strict=True)
    ]  # fmt: skip
    return _frame(
        d, market="IN", monitor="metal_or_future", id="mcx_gold", name="Gold fund", direction=say, value=d["gap"],
        unit="bps", threshold=round(rule.enter, 1),
        text=_texts(
            "Over ten days the MCX gold future ({}) was {:.0f} bps {} than metal, T-bill interest included. {}{}",
            [m.contracts[i].split(":")[-1][:7] for i in d["k"]], d["gap"].abs(), np.where(d["gap"] < 0, "dearer", "cheaper"), [what[s] for s in say], save,
        ),
    )  # fmt: skip
