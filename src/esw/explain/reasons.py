"""P18: numbers to sentences. All wording comes from `templates.yaml`."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from esw.evaluation.prereg import text_sha256

PATH = Path(__file__).with_name("templates.yaml")
SMALL = 0.5  # points below this "hardly matter"
FULL = 0.995
NORMAL = 0.5  # usual swings within which a market signal is called normal


@lru_cache(1)
def templates() -> dict:
    return yaml.safe_load(PATH.read_text(encoding="utf-8"))


def template_hash() -> str:
    return text_sha256(PATH)


def money(bps: float, market: str = "IN") -> str:
    """ "2.1% (Rs 2,100 on Rs 1 lakh)" or "0.3% ($30 on $10,000)"."""
    b = abs(float(bps))
    pct = f"{b / 100:.1f}%" if b >= 10 else f"{b / 100:.2f}%"
    return f"{pct} (Rs {10 * b:,.0f} on Rs 1 lakh)" if market == "IN" else f"{pct} (${b:,.0f} on $10,000)"


def percent(p: float) -> str:
    return "under 1%" if p < 0.01 else ("over 99%" if p > 0.99 else f"{p:.0%}")


def fill(signal: str, v: float, side: float, market: str, level: int = 0) -> str:
    """The sentence of one signal. `side`: +1 = the fund is dearer than usual, -1 = cheaper. `level`: +1 = a high value
    for such days, -1 = a low one, 0 = say nothing."""
    t = templates()
    s = t["signals"][signal]
    if v is None or not np.isfinite(v):
        return t["missing"]
    if isinstance(s, dict):
        if signal == "x_jump_share":
            s = s["all"] if v >= FULL else s["none"] if v <= 1 - FULL else s["text"]
        elif "one" in s:
            s = s["one"] if v >= 0.5 else s["zero"]
        elif "zero" in s:
            s = s["zero"] if v == 0 else s["text"]
        else:
            s = s["mid"] if "mid" in s and abs(v) < NORMAL else s["up"] if v > 0 else s["down"]
    raw = v * (side or 1)  # signals named s_ point in the direction of the gap; `raw` undoes that
    return s.format(
        v=v, a=abs(v), share=float(np.clip(v, 0, None)) if signal.startswith("x_dist") or signal == "x_big_step20"
        else float(np.clip(v, 0, 1)), n20=20 * v, days="day" if v == 1 else "days", money=money(v, market),
        metal_side="dearer" if raw > 0 else "cheaper", rose="rose" if raw > 0 else "fell",
        level=t["level"]["high" if level > 0 else "low"] if level else "",
    )  # fmt: skip


def choose(points: np.ndarray, families: list[str], n: int = 3) -> list[int]:
    """The signals to show: most points first (either sign), one per family; further signals of a family already shown
    only if fewer than `n` families exist."""
    order = [int(j) for j in np.argsort(-np.abs(points), kind="stable")]
    first, seen = [], set()
    for j in order:
        if families[j] not in seen:
            seen.add(families[j])
            first.append(j)
    rest = [j for j in order if j not in first]
    return sorted((first + rest)[:n], key=order.index)


def families_of(config: dict) -> dict[str, str]:
    """signal -> family; a signal without a family is a family of its own."""
    f = {s: name for name, group in config.get("families", {}).items() for s in group}
    return {s: f.get(s, s) for s in config["card"]["signals"]}


def reasons(d: pd.DataFrame, config: dict, n: int = 3) -> pd.DataFrame:
    """`n` reasons per row of a points table: `signal_j`, `points_j`, `reason_j` (sentence and its effect)."""
    cols = [c for c in d if c.startswith("pts_")]
    sig = [c.removeprefix("pts_") for c in cols]
    fam = families_of(config)
    fams = [fam.get(s, s) for s in sig]
    kind = "y" if config["target"] == "y" else "rev"
    say, market = templates()["effect"][kind], config["market"]
    p, up = d[cols].to_numpy(float), [config["card"]["signals"][s] for s in sig]
    v = d[[f"v_{s}" for s in sig]].to_numpy(float)
    p = np.where(np.isfinite(v), p, 0.0)  # a missing figure moves the forecast, but it is no reason to show
    # signals named s_ are turned by the side of the gap; for breakdown rows the side is that of the premium's gap
    side = np.sign(d["gap_bps"].to_numpy(float)) if "gap_bps" in d else np.ones(len(d))
    out: dict[str, list] = {f"{k}_{j + 1}": [] for j in range(n) for k in ("signal", "points", "reason")}
    for i in range(len(d)):
        show = choose(p[i], fams, n)
        for j in range(n):
            if j >= len(show):
                vals = ("", np.nan, "")
            else:
                k = show[j]
                x = p[i, k]
                if j and abs(x) < SMALL:  # after the first reason, signals that hardly matter are left out
                    for name in ("signal", "points", "reason"):
                        out[f"{name}_{j + 1}"].append(np.nan if name == "points" else "")
                    continue
                eff = say["none"] if abs(x) < SMALL else say["plus"] if x > 0 else say["minus"]
                text = fill(
                    sig[k], v[i, k], side[i] if np.isfinite(side[i]) else 1.0, market, up[k] * int(np.sign(x))
                )
                vals = (sig[k], x, f"{text[:-1]}: {eff}.")
            for name, val in zip(("signal", "points", "reason"), vals, strict=True):
                out[f"{name}_{j + 1}"].append(val)
    return pd.DataFrame(out, index=d.index)


def top_signals(d: pd.DataFrame, prefix: str, n: int = 3) -> pd.DataFrame:
    """Names and points of the `n` largest contributions among the columns `<prefix><signal>` (trees)."""
    p = d.filter(like=prefix)
    x, names = p.to_numpy(float), np.array([c.removeprefix(prefix) for c in p], object)
    order, rows = np.argsort(-np.abs(x), axis=1, kind="stable")[:, :n], np.arange(len(x))
    out = {}
    for j in range(order.shape[1]):
        out |= {f"signal_{j + 1}": names[order[:, j]], f"points_{j + 1}": x[rows, order[:, j]]}
    return pd.DataFrame(out, index=d.index)
