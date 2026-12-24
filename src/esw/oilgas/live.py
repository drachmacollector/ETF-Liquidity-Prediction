"""Today's distance between the contracts and what it means for USO, BNO and UNG: `python -m esw.oilgas.live`.

Part B of `config/oilgas_rule.md` on live prices: settlements of the single contracts from Yahoo (`CLG27.NYM`). One line per fund and US
trading day goes to `outputs/forward_log/oilgas.csv`; lines are added, never changed. A line counts when it was written before the next
US trading day opens. After 20 trading days the result is compared (`reports/forward/oilgas_scorecard.md`). No order, no signal."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.oilgas import curve as C
from esw.reporting.wording import DISCLAIMER, assert_output_ok

NY = "America/New_York"
FIRST_DAY = pd.Timestamp("2026-12-24")
FRONT = {"CL": "CL=F", "NG": "NG=F", "BZ": "BZ=F"}
WHAT = {"USO": "US oil (WTI)", "BNO": "Brent oil", "UNG": "US natural gas"}
COLUMNS = ["date", "written_at", "in_time", "fund", "near", "near_price", "then", "then_price", "distance_pct", "said_pct", "text", "code", "disclaimer"]  # fmt: skip
MONTHS = "FGHJKMNQUVXZ"


def log_file(s: Settings):
    return s.root / "outputs" / "forward_log" / "oilgas.csv"


def read_log(s: Settings) -> pd.DataFrame:
    p = log_file(s)
    return pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame(columns=COLUMNS)


def ticker(root: str, end: pd.Timestamp) -> str:
    """Name of the contract that stops trading on `end`."""
    m = end.to_period("M") + (2 if root == "BZ" else 1)
    return f"{root}{MONTHS[m.month - 1]}{m.year % 100:02d}.NYM"


def last_settled(now: pd.Timestamp, days: pd.DatetimeIndex) -> pd.Timestamp:
    """Last US trading day whose settlements are out for sure (6:00 PM New York)."""
    t = now.tz_convert(NY)
    i = int(days.searchsorted(t.tz_localize(None).normalize(), side="right" if t.hour >= 18 else "left")) - 1
    return days[i]


def in_time(now: pd.Timestamp, day: pd.Timestamp, days: pd.DatetimeIndex) -> bool:
    nxt = days[days.searchsorted(day, side="right")]
    return now < (nxt + pd.Timedelta(hours=9, minutes=30)).tz_localize(NY)


def fetch(s: Settings, names: list[str], now: pd.Timestamp) -> pd.DataFrame:
    """Daily settlements of the last weeks, saved as they came."""
    import yfinance as yf

    from esw.ingest.base import Fetcher, FetchTask

    f = Fetcher(s, "")
    out = []
    folder = s.path("raw") / "mkt_yf" / "oilgas_live" / f"{now.tz_convert('Asia/Kolkata'):%Y-%m-%d_%H%M%S}"
    folder.mkdir(parents=True, exist_ok=False)
    for n in names:
        t = FetchTask("mkt_yf", f"SERIES:{n}", f"yfinance:{n}", folder / f"{n.replace('=', '_')}.csv")
        try:
            h = yf.Ticker(n).history(start=f"{now - pd.Timedelta(days=60):%Y-%m-%d}", auto_adjust=False)
            if h.empty:
                raise ValueError("empty")
            h.to_csv(t.path)
            f.log(t, "ok", rows=len(h))
            out.append(pd.DataFrame({"name": n, "date": pd.to_datetime([str(x)[:10] for x in h.index]), "close": h["Close"].to_numpy(float)}))  # fmt: skip
        except Exception as e:  # noqa: BLE001 - one missing contract must not stop the others
            f.log(t, "failed", error=str(e)[:200])
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["name", "date", "close"])


def plan(s: Settings, day: pd.Timestamp, days: pd.DatetimeIndex) -> pd.DataFrame:
    """For each fund the contract quoted on `day` and the one quoted 20 trading days later."""
    until = days[days.get_loc(day) + 20]
    rows = []
    for f, root in C.ROOT.items():
        ends = C.expiries(root, s)
        quoted = [int(ends.searchsorted(d)) for d in (day, until)]  # fmt: skip
        rows.append({"fund": f, "root": root, "until": until, "near": ticker(root, ends[quoted[0]]), "then": ticker(root, ends[quoted[1]])})  # fmt: skip
    return pd.DataFrame(rows)


def text(fund: str, said: float, until: pd.Timestamp) -> str:
    when = f"{until:%d %b %Y}"
    said = 100 * float(np.expm1(said / 100))  # from log % to what the quoted price must do
    what = WHAT[fund]
    if said >= 0.05:
        t = f"{fund}: expected to fall about {said:.1f}% behind the quoted price of {what} until {when}. The quoted price must rise by about that much for a holder not to lose."  # fmt: skip
    elif said <= -0.05:
        t = f"{fund}: expected to do about {-said:.1f}% better than the quoted price of {what} until {when}."
    else:
        t = f"{fund}: expected to move with the quoted price of {what} until {when}."
    assert_output_ok(t + " " + DISCLAIMER)
    return t


def lines(s: Settings, px: pd.DataFrame, p: pd.DataFrame, day: pd.Timestamp, bill: float, now: pd.Timestamp, days: pd.DatetimeIndex, code: str) -> pd.DataFrame:  # fmt: skip
    w = px[px["date"].eq(day)].set_index("name")["close"]
    fee = C.fees(s)
    rows = []
    for r in p.itertuples():
        a, b = w.get(r.near, np.nan), w.get(r.then, np.nan)
        base = {"date": str(day.date()), "written_at": f"{now.tz_convert('Asia/Kolkata'):%Y-%m-%d %I:%M:%S %p}", "in_time": in_time(now, day, days), "fund": r.fund, "near": r.near, "then": r.then, "code": code, "disclaimer": DISCLAIMER}  # fmt: skip
        front = w.get(FRONT[r.root], np.nan)
        if not (a > 0 and b > 0) or not abs(front / a - 1) < 0.005:
            why = "no settlements of the contracts" if not (a > 0 and b > 0) else "the quoted price is not that of the near contract"  # fmt: skip
            rows.append(base | {"text": f"{r.fund}: not possible, {why}."})
            continue
        dist = 100 * float(np.log(b / a))
        span = (r.until - day).days
        d = bill / 100
        carry = 100 * span / 365 * (365 / 91 * (1 / (1 - d * 91 / 360) - 1) - fee.at[day.year if day.year in fee.index else fee.index[-1], r.fund] / 100)  # fmt: skip
        said = dist - carry
        rows.append(base | {"near_price": round(float(a), 3), "then_price": round(float(b), 3), "distance_pct": round(dist, 2), "said_pct": round(said, 2), "text": text(r.fund, said, r.until)})  # fmt: skip
    return pd.DataFrame(rows).reindex(columns=COLUMNS)


def results(
    s: Settings, live: Settings, log: pd.DataFrame, px: pd.DataFrame, days: pd.DatetimeIndex
) -> pd.DataFrame:
    """What became of the lines whose 20 trading days are over. Quoted prices: this run's download (60 days)."""
    nav = pd.read_parquet(
        live.path("curated") / "nav_daily.parquet", columns=["instrument_id", "date", "nav"]
    )
    nav = nav.assign(date=pd.to_datetime(nav["date"])).set_index(["instrument_id", "date"])["nav"]
    q = px.set_index(["name", "date"])["close"]
    rows = []
    for r in log[log["said_pct"].astype(str).ne("")].itertuples():
        a = pd.Timestamp(r.date)
        i = days.get_loc(a) + 20
        b, f = days[i], FRONT[C.ROOT[r.fund]]
        v = [nav.get((f"US:{r.fund}", x), np.nan) for x in (a, b)]
        p = [q.get((f, x), np.nan) for x in (a, b)]
        if not np.isfinite([*v, *p]).all():
            continue
        rows.append({"date": r.date, "fund": r.fund, "in_time": str(r.in_time) == "True", "said": float(r.said_pct), "behind": 100 * float(np.log(p[1] / p[0]) - np.log(v[1] / v[0]))})  # fmt: skip
    return pd.DataFrame(rows, columns=["date", "fund", "in_time", "said", "behind"])


def write_scorecard(s: Settings, log: pd.DataFrame, new: pd.DataFrame) -> None:
    keep = s.root / "reports" / "forward" / "oilgas_results.csv"
    old = pd.read_csv(keep) if keep.exists() else pd.DataFrame(columns=new.columns)
    k = set(zip(old["date"], old["fund"], strict=True))
    add = new[[(a, b) not in k for a, b in zip(new["date"], new["fund"], strict=True)]]
    done = pd.concat([x for x in (old, add) if len(x)], ignore_index=True) if len(old) or len(add) else old
    if len(done):
        done.to_csv(keep, index=False, float_format="%.4f", lineterminator="\n")
    good = done[done["in_time"].astype(str).eq("True")]
    rows = []
    for f in C.ROOT:
        g, n = good[good["fund"].eq(f)], log[log["fund"].eq(f)]
        e = (g["behind"] - g["said"]).abs()
        rows.append({"fund": f, "lines in time": int(n["in_time"].astype(str).eq("True").sum()), "late": int(n["in_time"].astype(str).ne("True").sum()), "judged": len(g),
                     "said on average, %": f"{g['said'].mean():.2f}" if len(g) else "", "true, %": f"{g['behind'].mean():.2f}" if len(g) else "", "average error, points": f"{e.mean():.2f}" if len(g) else ""})  # fmt: skip
    t = f"""# Scorecard: how far US oil and gas ETFs fall behind

Lines from 24 December 2026 on, written after the US settlement and before the next US trading day. Judged after 20 trading days. Lines of neighbouring days overlap: 20 lines are about one independent case per fund. Rule: `config/oilgas_rule.md`, part B.

{pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True)}

{DISCLAIMER}
"""
    (s.root / "reports" / "forward" / "oilgas_scorecard.md").write_text(t, encoding="utf-8", newline="\n")


def run(settings: Settings | None = None, now: pd.Timestamp | None = None, write: bool = True) -> dict:
    from esw.monitors.live import live_settings
    from esw.runlog import git_commit

    s = settings or get_settings()
    live = live_settings(s)
    now = now or pd.Timestamp.now(tz="UTC")
    cal = pd.read_parquet(live.path("curated") / "calendar.parquet")
    days = pd.DatetimeIndex(pd.to_datetime(cal.loc[cal["market"].eq("XNYS") & cal["is_trading"].astype(bool), "date"])).sort_values()  # fmt: skip
    day = last_settled(now, days)
    log = read_log(s)
    if day < FIRST_DAY and write:
        return {"written": 0, "say": "before the first live day"}
    if str(day.date()) in set(log["date"]):
        return {"written": 0, "say": "already written"}
    p = plan(s, day, days)
    px = fetch(s, sorted({*p["near"], *p["then"], *FRONT.values()}), now)
    b = C.series(live, ["ust3m"])["ust3m"].dropna()
    new = lines(s, px, p, day, float(b.asof(day)), now, days, git_commit(s.root)[:12])
    if write:
        f = log_file(s)
        new.to_csv(f, mode="a", header=not f.exists(), index=False, lineterminator="\n")
        log = read_log(s)
        write_scorecard(s, log, results(s, live, log, px, days))
    return {"written": len(new) if write else 0, "day": str(day.date()), "say": " ".join(new["text"])}


if __name__ == "__main__":
    print(run())
