"""P17: two savings for people who buy a gold ETF anyway (F6, F24). Traded prices, development years.

**Cheapest fund.** On each day: the fund with the lowest premium to NAV plus its trading cost there and back, among funds that
trade at least `floor` a day. Compared with buying GOLDBEES at the next close and holding both for `hold` days; the
difference in trading cost is deducted.

**Waiting.** On days when a fund is dear, buy `hold` days later. The saving is the fall of the ETF against gold in India, so the
move of gold itself, which can go either way, is left out and shown separately.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.trading.backtest import mean_ci
from esw.trading.labels import _panel
from esw.trading.spread import load_model

REFERENCE = "GOLDBEES"


def wide_panel(settings: Settings | None = None, size_inr: float = 1e5) -> dict[str, pd.DataFrame]:
    settings = settings or get_settings()
    p = _panel(settings, "IN", ["IN_GOLD"])
    p = p[p["traded_value"].fillna(0).gt(0) & p["lock_class"].ne("confirmed_locked")]
    tick = pd.read_parquet(settings.path("curated") / "instrument.parquet").set_index("instrument_id")[
        "ticker"
    ]
    one = load_model(settings).estimate(p["instrument_id"], p["date"], size_inr)["central"].to_numpy()
    p = p.assign(fund=p["instrument_id"].map(tick), one_way=one)
    cols = ("close", "prem_bps", "dev_bps", "traded_value", "one_way")
    w = {c: p.pivot(index="date", columns="fund", values=c) for c in cols}
    w["adv"] = w["traded_value"].fillna(0).rolling(20, min_periods=20).median()
    return w


def cheapest(w: dict, hold: int, floor: float = 1e6, start="2010-01-01") -> pd.DataFrame:
    """One row per day: the cheapest fund, how much cheaper than GOLDBEES it is quoted, and what it saved (`net`, bps)."""
    price = w["close"].ffill(limit=5)
    score = (w["prem_bps"] + 2 * w["one_way"]).where(w["adv"].ge(floor))
    score = score[score[REFERENCE].notna()].loc[start:]
    pos = price.index.get_indexer(score.index)
    keep = pos + 1 + hold < len(price)
    score, pos = score[keep], pos[keep]
    fund = score.idxmin(axis=1)
    a, b = price.columns.get_indexer(fund), price.columns.get_loc(REFERENCE)
    px, one = price.to_numpy(), w["one_way"].ffill(limit=20).to_numpy()
    e, x = pos + 1, pos + 1 + hold
    gain = 1e4 * (px[x, a] / px[e, a] - px[x, b] / px[e, b])
    out = pd.DataFrame({"date": score.index, "fund": fund.to_numpy(), "gross": gain})
    out["quoted"] = (score[REFERENCE] - score.min(axis=1)).to_numpy()
    out["net"] = gain - 2 * (one[e, a] - one[e, b])
    return out[out["net"].notna()].reset_index(drop=True)


def waiting(w: dict, spot: pd.Series, dear_bps: float, hold: int, floor: float = 1e6) -> pd.DataFrame:
    """One row per fund and day with a premium at least `dear_bps` above usual: `net` saving against gold in India, and
    `with_gold`, the price change of the ETF including the move of gold."""
    s = np.log(spot.reindex(w["close"].index).ffill(limit=5))
    rows = []
    for f in w["close"]:
        raw = np.log(w["close"][f])
        later = raw.ffill(limit=3)
        dear = w["dev_bps"][f].ge(dear_bps) & w["prem_bps"][f].gt(0) & w["adv"][f].ge(floor)
        net = 1e4 * ((raw - s).shift(-1) - (later - s).shift(-1 - hold))
        gold = 1e4 * (raw.shift(-1) - later.shift(-1 - hold))
        rows.append(
            pd.DataFrame({"date": raw.index, "fund": f, "net": net, "with_gold": gold})[dear.to_numpy()]
        )
    return pd.concat(rows, ignore_index=True).dropna().sort_values("date", ignore_index=True)


def describe_saving(x: pd.DataFrame, seed: int, n_rep: int = 500) -> dict:
    lo, hi = mean_ci(x["net"], x["date"], n_rep, seed)
    late = x[x["date"].ge("2021-01-01")]
    return {
        "days": len(x), "months": x["date"].dt.to_period("M").nunique(), "saves (bps)": x["net"].mean(),
        "range": f"{lo:.0f} to {hi:.0f}", "helped": f"{(x['net'] > 0).mean():.0%}",
        "from 2021": late["net"].mean() if len(late) else np.nan, "Rs per lakh": 10 * x["net"].mean(),
    }  # fmt: skip
