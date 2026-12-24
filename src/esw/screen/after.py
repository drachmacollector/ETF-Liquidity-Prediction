"""Added after the result was seen (D-096): the correction with the market state, taken apart. No mark is judged with it."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.screen import cases, correct, judge, relearn
from esw.value.metals import event_id

CARDS = ["card again", "metals apart", "size and age"]
VERSIONS = {"calm and tense": correct.Rule("two"), "three states": correct.Rule("three")}


def known(x: pd.DataFrame, all_cases: pd.DataFrame) -> pd.DataFrame:
    """The versions, known on the day, as columns of the cases since 2024."""
    return x.assign(**{n: correct.known_on_the_day(x, all_cases, r) for n, r in VERSIONS.items()})


def by_event(x: pd.DataFrame, cols: list[str], days: pd.DatetimeIndex, tense: bool = True) -> pd.DataFrame:
    """HIGH evenings of the frozen card, one row per metal and event: said by each version, and what followed."""
    h = x[x["level"].eq("HIGH") & x["tense"].eq(tense)].copy()
    h["event"] = event_id(h["date"], h["metal"], days)
    g = h.groupby("event")
    t = g.agg(first=("date", "min"), last=("date", "max"), evenings=("y", "size"), followed=("y", "sum"), true=("y", "mean"), **{c: (c, "mean") for c in cols})  # fmt: skip
    t[["true", *cols]] *= 100
    return t.reset_index()


def left_out(all_cases: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    """The versions with the table of today, had it never seen the stretch the case lies in."""
    out = []
    for a, b in relearn.STRETCHES.values():
        x = all_cases[all_cases["date"].between(a, b)]
        past = all_cases[relearn.outside(all_cases["date"], a, b, days)]
        out.append(x.assign(**{n: correct.apply(x, correct.table(past, r), r) for n, r in VERSIONS.items()}))  # fmt: skip
    return pd.concat(out, ignore_index=True)


def readings(x: pd.DataFrame, every: pd.DataFrame, b: pd.DataFrame, old: pd.DataFrame, high: float, days: pd.DatetimeIndex) -> pd.DataFrame:  # fmt: skip
    """Ways to read HIGH, found by the reviewer or after the result: false alarms outside and inside the storms, breakdowns warned, and the
    price in older years. `x`: cases since 2024, `old`: 2016 to 2023."""
    on = {
        "today's screen": lambda t: t["p"] >= high,
        "HIGH only in a tense market": lambda t: (t["p"] >= high) & t["tense"],
        "the same, in silver only": lambda t: (t["p"] >= high) & (t["tense"] | t["metal"].eq("gold")),
        "HIGH only at ALARM": lambda t: (t["p"] >= high) & t["stage"].eq("ALARM"),
        "corrected, version chosen": lambda t: t["corrected"] >= high,
        "corrected, calm and tense apart": lambda t: t["calm and tense"] >= high,
    }
    storm, calm = b[cases.in_storm(b["onset"])], b[~cases.in_storm(b["onset"]) & b["onset"].ge("2024-01-01")]
    before = b[b["onset"].between("2016-01-01", "2023-12-31")]
    warn = lambda z, f: judge.warned(z, every.assign(on=f(every)), "on", days) > 0  # noqa: E731
    today, rows = warn(storm, on["today's screen"]), []
    for n, f in on.items():
        q, s = x[~x["storm"]], x[x["storm"]]
        out, ins, was, now = judge.false_alarms(q, f(q), days), judge.false_alarms(s, f(s), days), judge.false_alarms(old, f(old), days), warn(storm, f)  # fmt: skip
        rows.append({"reading": n, "false evenings outside": out["false"], "false warnings outside": out["false_spells"], "false evenings in the storms": ins["false"], "storm warned": int(now.sum()), "lost": int((today & ~now).sum()), "gained": int((now & ~today).sum()), "storm breakdowns": len(storm),
                     "other warned": int(warn(calm, f).sum()), "other breakdowns": len(calm), "older false": was["false"], "older warned": int(warn(before, f).sum()), "older breakdowns": len(before)})  # fmt: skip
    return pd.DataFrame(rows)


def wider_gap(s: Settings, whole: pd.DataFrame, days: pd.DatetimeIndex, later: int = 75) -> pd.DataFrame:
    """The card learned again without the storm and without `later` trading days after it: signals look back up to 60 days, so lessons shortly
    after a storm still carry it. Mean squared error times 1,000 against today's card."""
    from esw.models.train import _stack, make_card, read_configs

    c, rows, out = read_configs(s)["y_IN_all"], relearn.lessons(s), []
    sig = list(c["card"]["signals"])
    for name, (a, b) in cases.STORMS.items():
        x = whole[whole["date"].between(a, b)]
        z = x.merge(rows[5].drop(columns=[k for k in rows[5] if k in x and k not in cases.KEY]), on=cases.KEY)
        r = {"storm": name, "today": 1000 * ((x["p"] - x["y"]) ** 2).mean()}
        for g in (relearn.KNOWN_AFTER, later):
            tr = [d[relearn.outside(d["date"], a, b, days, g)] for d in rows.values()]
            q = make_card(c).fit(_stack(tr, sig)).predict(z.assign(horizon=5))
            r[f"learned again, {g} days left out"] = 1000 * ((q - z["y"]) ** 2).mean()
        out.append(r)
    return pd.DataFrame(out)


def tables(settings: Settings) -> dict[str, pd.DataFrame]:
    from esw.config import use_settings
    from esw.evaluation.splits import market_days

    s = cases.store(settings)
    use_settings(s)
    days, seed, d = market_days("IN", s), s.params.SEED, settings.path("derived") / "screen"
    whole = cases.load(settings, days)
    x = known(pd.read_parquet(d / "cases.parquet"), whole)
    lo = left_out(whole, days)
    cols, high = ["p", "corrected", *VERSIONS], cases.limits(settings)[1]
    every, b = known(pd.read_parquet(d / "every.parquet"), whole), pd.read_parquet(d / "breakdowns.parquet")
    st = b[cases.in_storm(b["onset"])]
    rows, err = [], []
    for n in VERSIONS:
        for how, z in (("known on the day", x), ("stretch left out", lo)):
            t = judge.said_true(z[z["level"].eq("HIGH")], n, ["metal", "tense"], days, seed)
            c = z[~z["storm"]]
            new = judge.false_alarms(c, c[n] >= high, days)
            ev = every if how == "known on the day" else every[[*cases.KEY, "p"]].merge(lo[[*cases.KEY, n]], on=cases.KEY)  # fmt: skip
            now, then = (judge.warned(st, ev.assign(on=ev[k] >= high), "on", days) for k in (n, "p"))
            rows.append({"version": n, "tested": how, **{f"{r.metal} {'tense' if r.tense else 'calm'}": r.off_by for r in t.itertuples()}, "false evenings": new["false"], "false warnings": new["false_spells"],
                         "warned": int((now > 0).sum()), "warned today": int((then > 0).sum()), "lost": ", ".join(st.loc[(then > 0) & (now == 0), "fund"])})  # fmt: skip
            for part, i in {"gold": z["metal"].eq("gold"), "silver": z["metal"].eq("silver"), **{k: z["date"].between(*v) for k, v in cases.STORMS.items()}, "all": z["y"].notna()}.items():  # fmt: skip
                m, lw, hi = judge.difference(z[i], n, "p", seed)
                err.append({"version": n, "tested": how, "cases": part, "difference": m, "low": lw if i.sum() and z[i]["date"].dt.to_period("M").nunique() > 1 else np.nan, "high": hi if z[i]["date"].dt.to_period("M").nunique() > 1 else np.nan})  # fmt: skip
    # the versions against the relearned cards, learned from the same lessons, on the same cases
    m = lo.merge(pd.read_parquet(d / "left_cases.parquet")[[*cases.KEY, *CARDS]], on=cases.KEY)
    for k in CARDS:
        for part, i in {
            "gold": m["metal"].eq("gold"),
            "silver": m["metal"].eq("silver"),
            "all": m["y"].notna(),
        }.items():
            v = judge.difference(m[i], "calm and tense", k, seed)
            err.append({"version": f"calm and tense against {k}", "tested": "stretch left out", "cases": part, "difference": v[0], "low": v[1], "high": v[2]})  # fmt: skip
    count = []  # false alarms outside the storms, per metal
    for n in ["p", "corrected", *VERSIONS]:
        for k in ("gold", "silver"):
            c = x[~x["storm"] & x["metal"].eq(k)]
            count.append(
                {
                    "version": n,
                    "metal": k,
                    "years": "2024 to 2026",
                    **judge.false_alarms(c, c[n] >= high, days),
                }
            )
    old = known(
        whole[whole["date"].between("2016-01-01", "2023-12-31")].merge(
            every[[*cases.KEY, "corrected"]], on=cases.KEY
        ),
        whole,
    )
    e, w = every.copy(), b[b["onset"].between("2016-01-01", "2023-12-31")]
    for n in ["p", *VERSIONS]:
        for k in ("gold", "silver"):
            c, z = old[old["metal"].eq(k)], w[w["metal"].eq(k)]
            count.append({"version": n, "metal": k, "years": "2016 to 2023", **judge.false_alarms(c, c[n] >= high, days), "breakdowns": len(z), "warned": int((judge.warned(z, e.assign(on=e[n] >= high), "on", days) > 0).sum())})  # fmt: skip
    more = {"readings": readings(x, every, b, old, high, days), "wider_gap": wider_gap(s, whole, days)}
    return more | {"by_metal": pd.DataFrame(count), "events_tense": by_event(x, cols, days), "events_calm": by_event(x, cols, days, False), "versions": pd.DataFrame(rows), "errors": pd.DataFrame(err)}  # fmt: skip
