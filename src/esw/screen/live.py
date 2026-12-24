"""The corrected chance on live evenings, on trial: `python -m esw.screen.live`, started by `scripts/daily_log.py` after everything else.

Version "calm and tense" (`esw.screen.after`, D-096). It was picked after its result was known, so only these lines can prove it. One line per
evening for Mirae's two funds and for every gold or silver ETF at WATCH or HIGH of the frozen card. Lines are added, never changed. The frozen
chance, its levels and the evening log stay as they are."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.screen import correct, judge
from esw.screen.after import VERSIONS
from esw.screen.cases import KNOWN_AFTER, add_state, level, limits
from esw.value.metals import KEY

RULE = VERSIONS["calm and tense"]
FIRST_DAY = pd.Timestamp("2026-12-24")
IST = "Asia/Kolkata"
RESULTS = "screen_results.csv"  # beside the scorecard: every line whose outcome exists
COLUMNS = ["date", "written_at", "in_time", "metal", "fund", "market", "level", "said_pct", "corrected_pct", "earlier_cases", "earlier_followed", "running", "text", "code", "disclaimer"]  # fmt: skip


def log_file(s: Settings):
    return s.root / "outputs" / "forward_log" / "screen.csv"


def read_log(s: Settings) -> pd.DataFrame:
    p = log_file(s)
    return pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame(columns=COLUMNS)


def in_time(now: pd.Timestamp, day: pd.Timestamp, days: pd.DatetimeIndex) -> bool:
    """Written before 8:00 AM of the next trading day, as in the evening log."""
    nxt = days[days.searchsorted(day, side="right")]
    return now < (nxt + pd.Timedelta(hours=8)).tz_localize(IST)


def outcomes(live: Settings, after: pd.Timestamp) -> pd.DataFrame:
    """`y` of the days after the research cases, by the project's own label code on the live prices (the same outcomes as in the research
    store wherever both exist, tested)."""
    from esw.labels.episodes import LabelParams, label_instrument
    from esw.labels.targets import targets

    p = LabelParams.from_settings(live.params)
    x = pd.read_parquet(live.path("derived") / "pricing" / "pricing_panel.parquet", columns=[*KEY, "prem_bps", "valid"], filters=[("group", "in", ["IN_GOLD", "IN_SILVER"])])  # fmt: skip
    out = []
    for _, g in x.sort_values(KEY).groupby("instrument_id"):
        prem = g["prem_bps"].to_numpy(float)
        ok = g["valid"].fillna(False).to_numpy(bool) & np.isfinite(prem)
        d, e = label_instrument(prem, ok, p)
        out.append(g[KEY].assign(y=targets(d, e, ok, p)["y_h5"].to_numpy()))
    y = pd.concat(out, ignore_index=True)
    return y[y["date"] > after]


def evenings(s: Settings, desk: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Every gold and silver fund and evening since 2024 with the frozen chance, its level and the market state."""
    f = desk["funds"].loc[desk["funds"]["metal"].isin(["gold", "silver"]), [*KEY, "metal", "fund", "mirae"]]
    x = desk["risk"][[*KEY, "p_5", "running"]].rename(columns={"p_5": "p"}).merge(f, on=KEY)
    x["level"] = level(x["p"], *limits(s))
    st = desk["stages"][["metal", "date", "stage"]].assign(tense=desk["stages"]["stage"].ne("calm"))
    return add_state(x, st)


def all_cases(s: Settings, live: Settings, x: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    """Research cases plus the live ones whose outcome exists."""
    old = pd.read_parquet(s.path("derived") / "screen" / "cases_all.parquet")
    y = outcomes(live, old["date"].max()).dropna(subset=["y"])
    new = x.merge(y, on=KEY)
    new["known"] = days[np.minimum(days.searchsorted(new["date"]) + KNOWN_AFTER, len(days) - 1)]
    keep = [*KEY, "metal", "fund", "mirae", "p", "level", "stage", "tense", "y", "known"]
    return pd.concat([old[keep], new[keep]], ignore_index=True)


def corrected(x: pd.DataFrame, cases: pd.DataFrame, day: pd.Timestamp) -> pd.DataFrame:
    """The rows of one evening with the corrected chance and the cases behind it."""
    now = x[x["date"].eq(day)].copy()
    t = correct.table(cases[cases["known"] <= day], RULE)
    now["corrected"] = correct.apply(now, t, RULE)
    now["market"] = np.where(now["tense"], "tense", "calm")
    t = t.rename(columns={"state": "market"})[["metal", "level", "market", "cases", "followed"]]
    return now.merge(t, on=["metal", "level", "market"], how="left").sort_values(["metal", "fund"], ignore_index=True)  # fmt: skip


def text(r) -> str:
    t = f"{r.fund}: the card says {100 * r.p:.0f}% ({r.level}), the {r.metal} market is {r.market}. Of {r.cases:,} earlier cases like this {r.followed:,} were followed by a lasting breakdown within 5 trading days. Corrected chance {100 * r.corrected:.0f}% (on trial; few cases are pulled towards gold and silver together)."  # fmt: skip
    if r.running:
        t += " A breakdown is already running: the chance is for a new one and means little now."
    assert_output_ok(t + " " + DISCLAIMER)
    return t


def lines(now: pd.DataFrame, day: pd.Timestamp, written: pd.Timestamp, days: pd.DatetimeIndex, code: str) -> pd.DataFrame:  # fmt: skip
    rows = [
        {"date": str(day.date()), "written_at": f"{written.tz_convert(IST):%Y-%m-%d %I:%M:%S %p}", "in_time": in_time(written, day, days), "metal": r.metal, "fund": r.fund, "market": r.market, "level": r.level,
         "said_pct": round(100 * r.p, 2), "corrected_pct": round(100 * r.corrected, 2), "earlier_cases": r.cases, "earlier_followed": r.followed, "running": bool(r.running), "text": text(r), "code": code, "disclaimer": DISCLAIMER}
        for r in now[now["mirae"] | now["level"].ne("NORMAL")].itertuples()
    ]  # fmt: skip
    return pd.DataFrame(rows, columns=COLUMNS)


def judged(log: pd.DataFrame, cases: pd.DataFrame) -> pd.DataFrame:
    """Lines in time whose outcome exists. Evenings with a breakdown running or just ended have none."""
    x = log[log["in_time"].astype(str).eq("True")].assign(date=lambda t: pd.to_datetime(t["date"]))
    return x.merge(cases[["date", "fund", "y"]], on=["date", "fund"]).astype({"said_pct": float, "corrected_pct": float})  # fmt: skip


def write_scorecard(s: Settings, log: pd.DataFrame, cases: pd.DataFrame, days: pd.DatetimeIndex) -> None:
    j, rows = judged(log, cases), []
    t = log[log["in_time"].astype(str).eq("True")]
    for m in ("gold", "silver"):
        for lev in ("HIGH", "WATCH", "NORMAL"):
            for k in ("calm", "tense"):
                a, b = (z[z["metal"].eq(m) & z["level"].eq(lev) & z["market"].eq(k)] for z in (t, j))
                if a.empty:
                    continue
                w = b.assign(instrument_id=b["fund"])
                n = len(judge.spells(w, pd.Series(True, index=w.index), days)) if len(w) else 0
                pct = lambda v: f"{v:.1f}" if len(b) else ""  # noqa: B023, E731
                rows.append({"metal": m, "level": lev, "market": k, "lines in time": len(a), "judged": len(b), "warnings": n, "followed": int(b["y"].sum()), "the card said, %": pct(b["said_pct"].mean()), "corrected, %": pct(b["corrected_pct"].mean()), "true, %": pct(100 * b["y"].mean())})  # fmt: skip
    body = pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True) if rows else "No line yet."
    out = f"""# Scorecard: the risk screen with corrected chances (on trial)

Lines from {FIRST_DAY:%d %B %Y} on, written before 8:00 AM of the next trading day: Mirae's two funds every evening, other gold and silver ETFs at WATCH or HIGH. One line is one fund on one evening; a "warning" is one fund on neighbouring evenings. Judged about ten trading days later. The correction was picked after its result was known (`reports/screen/screen_tests.md`), so only these lines can prove it. The same lines judge a second idea found after the result: take HIGH seriously only in a tense market. First judgement after 5 tense spells or 20 warnings in a calm market; until then these are counts, not results.

{body}

{DISCLAIMER}
"""
    assert_output_ok(out)
    p = s.root / "reports" / "forward" / "screen_scorecard.md"
    p.write_text(out, encoding="utf-8", newline="\n")
    cols = ["date", "metal", "fund", "market", "level", "said_pct", "corrected_pct", "y"]
    j[cols].to_csv(p.with_name(RESULTS), index=False, date_format="%Y-%m-%d", lineterminator="\n")


def run(settings: Settings | None = None, now: pd.Timestamp | None = None, write: bool = True) -> dict:
    from esw.monitors.live import live_settings
    from esw.runlog import git_commit

    s = settings or get_settings()
    now = now or pd.Timestamp.now(tz="UTC")
    desk = {n: pd.read_parquet(s.root / "data" / "desk" / f"{n}.parquet") for n in ("funds", "risk", "stages", "days")}  # fmt: skip
    days = pd.DatetimeIndex(desk["days"]["date"])
    x = evenings(s, desk)
    day = desk["stages"]["date"].max()
    if day < FIRST_DAY and write:
        return {"written": 0, "day": str(day.date()), "say": "before the first live evening"}
    cases = all_cases(s, live_settings(s), x, days)
    new = lines(corrected(x, cases, day), day, now, days, git_commit(s.root)[:12])
    log = read_log(s)
    done = set(log.loc[log["date"].eq(str(day.date())), "fund"])
    new = new[~new["fund"].isin(done)]
    if write:
        if len(new):
            f = log_file(s)
            new.to_csv(f, mode="a", header=not f.exists(), index=False, lineterminator="\n")
        write_scorecard(s, read_log(s), cases, days)
    return {"written": len(new) if write else 0, "day": str(day.date()), "say": " ".join(new["text"])}


if __name__ == "__main__":
    print(run())
