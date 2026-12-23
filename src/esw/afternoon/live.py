"""The afternoon signal live (config/afternoon_rule.md, section 6). `scripts/afternoon_log.py` runs it at 2:32 PM.

Every trading day gets at least one line per metal in `outputs/forward_log/afternoon.csv`, also when nothing is dear. Lines are added,
never changed; the first run of a day counts. The old log `monitors.csv` is not touched."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

from esw.afternoon.rule import FROZEN, day_gaps, metal_in_unit, pick
from esw.config import Settings, get_settings
from esw.reporting.wording import DISCLAIMER, assert_output_ok

FIRST_DAY = pd.Timestamp("2026-12-24")
SIGNAL, OLDEST, IN_TIME = "14:15", "13:15", dt.time(14, 45)
OPEN = dt.time(14, 15)
MIRAE = {"gold": "GOLDETF", "silver": "SILVERAG"}
COLUMNS = ["date", "written_at", "in_time", "metal", "kind", "fund", "dearer_pct", "other", "less_dear_pct", "price", "price_other", "price_at", "price_source",
           "mirae_fund", "mirae_dearer_pct", "mirae_price", "mirae_price_nse", "mirae_inav", "mirae_value_est", "funds", "text", "code", "disclaimer"]  # fmt: skip


def log_file(settings: Settings) -> Path:
    return settings.root / "outputs" / "forward_log" / "afternoon.csv"


def read_log(settings: Settings) -> pd.DataFrame:
    p = log_file(settings)
    return pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame(columns=COLUMNS)


def trading_days(live: Settings) -> pd.DatetimeIndex:
    c = pd.read_parquet(live.path("curated") / "calendar.parquet")
    return pd.DatetimeIndex(c.loc[c["market"].eq("XNSE") & c["is_trading"], "date"].sort_values())


def prices_at(minutes: pd.DataFrame, day: pd.Timestamp) -> tuple[dict[str, float], str]:
    """Last trade of each fund between 1:15 and 2:15 PM from 5-minute bars (time = start of the bar), and the last time used."""
    x = minutes[minutes["date"].eq(day) & minutes["volume"].gt(0) & minutes["hm"].ge(OLDEST) & minutes["hm"].lt(SIGNAL)]  # fmt: skip
    if x.empty:
        return {}, ""
    last = pd.Timestamp(f"2000-01-01 {x['hm'].max()}") + pd.Timedelta(minutes=5)
    return x.sort_values("t").groupby("fund")["close"].last().to_dict(), last.strftime("%I:%M %p").lstrip("0")


class Store:
    """What was known the evening before: closes, NAVs, trading and costs of all funds."""

    def __init__(self, live: Settings, base: Settings, day: pd.Timestamp):
        from esw.evaluation import held_out
        from esw.value.live import _cost_model
        from esw.value.metals import fund_days
        from esw.value.study import STORE

        p = fund_days(live, str((day - pd.Timedelta(days=200)).date()))
        p = p[p["date"] < day]
        self.p, self.last = p, p["date"].max()
        now = p[p["date"].gt(self.last - pd.Timedelta(days=30))].drop_duplicates("instrument_id", keep="last")
        m = _cost_model(held_out.settings_for(STORE, base), live, pd.Timestamp(base.params.DATA_CUTOFF))
        c = m.estimate(now["instrument_id"], np.repeat(self.last, len(now)), 1e5)["central"].to_numpy()
        self.cost = pd.Series(c, now["fund"].to_numpy())

    def wide(self, metal: str, col: str) -> pd.DataFrame:
        return self.p[self.p["metal"].eq(metal)].pivot(index="date", columns="fund", values=col)

    def gaps(self, metal: str, price: dict[str, float]) -> pd.DataFrame | None:
        close, value = self.wide(metal, "close"), self.wide(metal, "traded_value").fillna(0)
        busy = value.tail(20).median().ge(FROZEN.floor) & (len(value) >= 20)
        now = pd.Series(price, dtype=float).reindex(close.columns)
        ratio = now / close.ffill(limit=5).iloc[-1]
        now = now.where(ratio.between(0.7, 1.4))
        return day_gaps(now, close.tail(FROZEN.usual_days), metal_in_unit(self.wide(metal, "nav")).iloc[-1], busy)  # fmt: skip


def record(settings: Settings) -> dict[str, str]:
    """Track record of the rule in one sentence per metal, from the tests."""
    t = pd.read_csv(settings.path("derived") / "afternoon" / "table.csv")
    t = t[t["test"].eq("E1") & t["cases"].eq("all")].set_index(["metal", "result"])
    g, n = t.loc[("gold", "now_same_20")], t.loc[("gold", "next_20")]
    s = int(t.loc[("silver", "now_20"), "episodes"])
    return {
        "gold": f"Tested with day files of 2010 to 2023: the other fund did better over 20 trading days in {int(g['better'])} of {int(g['episodes'])} episodes, by Rs {round(n['rupees'], -1):,.0f} (bought a day later) to Rs {round(g['rupees'], -1):,.0f} (same day) on Rs 1 lakh.",
        "silver": f"In silver this is not proven: only {s} episodes in the test years.",
    }


def say(metal: str, g: pd.DataFrame, picks: list[dict], rec: dict[str, str]) -> list[str]:
    """One text per dear fund, or one that says that nothing is dear."""
    m = MIRAE[metal]
    own = f"{m} {abs(g.at[m, 'dev']) / 100:.1f}% {'dearer' if g.at[m, 'dev'] >= 0 else 'less dear'} than usual against the others." if m in g.index else f"{m}: no figure (too little trading or no price)."  # fmt: skip
    if not picks:
        return [f"No {metal} ETF is dear against the others. {own}"]
    out = []
    for x in sorted(picks, key=lambda x: (x["fund"] != m, -x["dear"])):
        t = f"{x['fund']} is {x['dear'] / 100:.1f}% dearer than usual against the other {metal} ETFs."
        if x["other"]:
            t += f" Buy candidate instead: {x['other']}, {x['less_dear'] / 100:.1f}% less dear after costs. {rec[metal]}"
        else:
            t += " No other fund is clearly less dear."
        out.append(t + ("" if x["fund"] == m else f" {own}"))
    return out


def thin(minutes: pd.DataFrame, day: pd.Timestamp, least: float = 1e6) -> dict[str, float]:
    """Funds of which less than Rs 10 lakh changed hands between 1:15 and 2:15 PM, with that sum."""
    x = minutes[minutes["date"].eq(day) & minutes["hm"].ge(OLDEST) & minutes["hm"].lt(SIGNAL)]
    v = (x["volume"] * x["close"]).groupby(x["fund"]).sum()
    return v[v < least].to_dict()


def lines(store: Store, price: dict[str, float], at: str, source: str, day: pd.Timestamp, now: dt.datetime, extra: dict, rec: dict, code: str) -> pd.DataFrame:  # fmt: skip
    rows = []
    for metal, m in MIRAE.items():
        g = store.gaps(metal, price)
        base = {"date": str(day.date()), "written_at": now.strftime("%Y-%m-%d %I:%M:%S %p"), "in_time": now.time() < IN_TIME, "metal": metal, "price_at": at, "price_source": source,
                "mirae_fund": m, "mirae_price": price.get(m, np.nan), "mirae_price_nse": extra.get(m, {}).get("last", np.nan), "mirae_inav": extra.get(m, {}).get("inav", np.nan), "mirae_value_est": extra.get(m, {}).get("value_est", np.nan), "code": code, "disclaimer": DISCLAIMER}  # fmt: skip
        if g is None:
            rows.append(base | {"kind": "not possible", "funds": 0, "text": f"No answer for {metal}: fewer than {FROZEN.funds} funds with a price."})  # fmt: skip
            continue
        picks = pick(g, store.cost)
        base |= {
            "funds": len(g),
            "mirae_dearer_pct": round(g.at[m, "dev"] / 100, 2) if m in g.index else np.nan,
        }
        texts = say(metal, g, picks, rec)
        order = sorted(picks, key=lambda x: (x["fund"] != m, -x["dear"])) or [None]
        for x, t in zip(order, texts, strict=True):
            r = base | {"kind": "dear" if x else "nothing dear", "text": t}
            if x:
                r |= {"fund": x["fund"], "dearer_pct": round(x["dear"] / 100, 2), "price": price[x["fund"]]}
                if x["other"] in extra.get("thin", {}):
                    r["text"] += f" Careful: only Rs {extra['thin'][x['other']] / 1e5:.1f} lakh of {x['other']} traded in the hour before."  # fmt: skip
                if x["other"]:
                    r |= {"other": x["other"], "less_dear_pct": round(x["less_dear"] / 100, 2), "price_other": price[x["other"]]}  # fmt: skip
            rows.append(r)
    out = pd.DataFrame(rows).reindex(columns=COLUMNS)
    for t in out["text"]:
        assert_output_ok(f"{t} {DISCLAIMER}")
    return out


def not_possible(day: pd.Timestamp, now: dt.datetime, why: str, code: str) -> pd.DataFrame:
    r = [{"date": str(day.date()), "written_at": now.strftime("%Y-%m-%d %I:%M:%S %p"), "in_time": now.time() < IN_TIME, "metal": m, "kind": "not possible", "text": why, "code": code, "disclaimer": DISCLAIMER} for m in MIRAE]  # fmt: skip
    return pd.DataFrame(r).reindex(columns=COLUMNS)


def value_estimates(folder: Path, live: Settings, store: Store, day: pd.Timestamp) -> dict[str, float]:
    """Value of Mirae's two funds at 2:15 PM by the world price (T23.5)."""
    from esw.afternoon.value_now import nav_time, rupee_price
    from esw.ingest.yf_hours import WORLD

    f = folder / "world_5m.parquet"
    if not f.exists():
        return {}
    w = pd.read_parquet(f)
    w = w.assign(name=w["symbol"].map({v: k for k, v in WORLD.items()}))
    out = {}
    for metal, m in MIRAE.items():
        nav = store.wide(metal, "nav")[m].iloc[-1]
        at = pd.DatetimeIndex([nav_time(pd.DatetimeIndex([store.last]), metal)[0], (day + pd.Timedelta(hours=14, minutes=15)).tz_localize("Asia/Kolkata").tz_convert("UTC")])  # fmt: skip
        x = rupee_price(w, metal, at, "5min")
        out[m] = float(nav * x[1] / x[0])
    return out


def write(settings: Settings, rows: pd.DataFrame) -> int:
    """Adds the lines if the day has none yet."""
    p = log_file(settings)
    old = read_log(settings)
    if rows["date"].iloc[0] in set(old["date"]):
        return 0
    rows.to_csv(p, mode="a", header=not p.exists(), index=False, lineterminator="\n")
    return len(rows)


def typical_error(settings: Settings | None) -> dict[str, str]:
    """How far the value estimate was off in 2024 to 2026 (T23.5)."""
    f = settings.path("derived") / "afternoon" / "value_now.csv" if settings else None
    if f is None or not f.exists():
        return {}
    e = pd.read_csv(f).set_index(["metal", "period"])["err_nav middle"] / 100
    return {m: f" (usually off by {e[m, 'all']:.1f}%, in the storms {e[m, 'three storm months']:.1f}%)" for m in MIRAE}  # fmt: skip


def write_page(settings: Settings, last: pd.DataFrame, now_prices: pd.DataFrame | None = None) -> Path:
    """`outputs/forward_log/afternoon.md`: the last afternoon, for the phone."""
    d, at = last["date"].iloc[0], pd.Timestamp(last["written_at"].iloc[0])
    clock = f"{at:%d %b %Y}, {at.strftime('%I:%M %p').lstrip('0')}"
    said = "In time" if str(last["in_time"].iloc[0]) == "True" else "LATE, does not count"
    rows = [f"# Afternoon signal of {d}", "", f"Written {clock}. {said} (limit 2:45 PM). Prices of {last['price_at'].iloc[0] or 'no hour'}.", ""]  # fmt: skip
    rows += [f"- **{r.metal.capitalize()}:** {r.text}" for r in last.itertuples()]
    off = typical_error(settings)
    for r in last.drop_duplicates("metal").itertuples():
        p, n, i, e = (pd.to_numeric(v, errors="coerce") for v in (r.mirae_price, r.mirae_price_nse, r.mirae_inav, r.mirae_value_est))  # fmt: skip
        t = []
        if n > 0 and i > 0:
            t.append(
                f"{round(100 * (n / i - 1), 1) + 0:+.1f}% against NSE's live fund value when this was written"
            )
        if p > 0 and e > 0:
            t.append(f"{round(100 * (p / e - 1), 1) + 0:+.1f}% against our estimate of its value at 2:15 PM{off.get(r.metal, '')}")  # fmt: skip
        if t:
            rows.append(f"- {r.mirae_fund}: {'; '.join(t)}.")
    rows += ["", DISCLAIMER, ""]
    text = "\n".join(rows)
    assert_output_ok(text)
    p = log_file(settings).with_name("afternoon.md")
    p.write_text(text, encoding="utf-8", newline="\n")
    return p


def run(now: dt.datetime | None = None) -> dict:
    """One afternoon. Returns a small dictionary for the notification."""
    from zoneinfo import ZoneInfo

    from esw.ingest import yf_hours as yh
    from esw.ingest.nse_now import NsePage
    from esw.monitors.live import live_settings
    from esw.runlog import RunContext, git_commit

    clock = lambda: (now or dt.datetime.now(ZoneInfo("Asia/Kolkata"))).replace(tzinfo=None)  # noqa: E731
    s = get_settings()
    live, day = live_settings(s), pd.Timestamp(clock().date())
    days = trading_days(live)
    if day not in days or day < FIRST_DAY:
        return {"day": str(day.date()), "lines": 0, "say": "no trading today, or before the first live day"}
    if str(day.date()) in set(read_log(s)["date"]):
        return {"day": str(day.date()), "lines": 0, "say": "already written"}
    if clock().time() < OPEN:
        return {
            "day": str(day.date()),
            "lines": 0,
            "say": "too early: the prices of 2:15 PM do not exist yet",
        }
    problems, code = [], git_commit(s.root)[:12]
    with RunContext(phase="P23", purpose="live", slug="afternoon_live") as r:
        store = Store(live, s, day)
        before = days[days < day][-1]
        if store.last != before:
            rows = not_possible(day, clock(), f"Not possible: the prices and NAVs of {before.date()} are not here (last day {store.last.date()}).", code)  # fmt: skip
        else:
            res = yh.download(s, live, r.run_id, ("5m",), start=str((day - pd.Timedelta(days=9)).date()))
            folder, price, at = yh.raw_dir(s) / res["folder"], {}, ""
            f = folder / "etf_5m.parquet"
            if f.exists():
                price, at = prices_at(tidy_minutes(pd.read_parquet(f), live), day)
            source, extra, page = "Yahoo 5 minutes", {}, None
            if price:
                extra["thin"] = thin(tidy_minutes(pd.read_parquet(f), live), day)
            try:
                page = NsePage(s)
                if len(price) < 2 * FROZEN.funds:
                    a = page.all_funds()
                    if a["at"].iloc[0].normalize() == day:
                        source, at = "NSE page", a["at"].iloc[0].strftime("%I:%M %p").lstrip("0")
                        price = a.set_index("symbol")["last"].dropna().to_dict()
                for m in MIRAE.values():
                    extra[m] = page.fund(m)
            except Exception as e:  # noqa: BLE001 - the page is an addition; the signal does not depend on it
                problems.append(f"NSE page: {type(e).__name__}")
            try:
                for m, v in value_estimates(folder, live, store, day).items():
                    extra.setdefault(m, {})["value_est"] = round(v, 4)
            except Exception as e:  # noqa: BLE001
                problems.append(f"value estimate: {type(e).__name__}")
            rows = lines(store, price, at, source, day, clock(), extra, record(s), code) if price else not_possible(day, clock(), "Not possible: no prices of this afternoon.", code)  # fmt: skip
        n = write(s, rows)
        write_page(s, rows.astype(object).where(rows.notna(), ""))
        r.log_metrics({"lines": n, "problems": problems, "kinds": rows["kind"].tolist()})
    return {"day": str(day.date()), "lines": n, "say": " ".join(rows["text"]), "problems": problems, "in_time": bool(rows["in_time"].iloc[0])}  # fmt: skip


def tidy_minutes(x: pd.DataFrame, live: Settings) -> pd.DataFrame:
    """Complete 5-minute bars of one download with today's fund names."""
    from esw.ingest.yf_hours import BAR, symbols

    x = x[x["t"] + BAR["5m"] <= x["asked_at"]].merge(symbols(live)[["symbol", "ticker"]], on="symbol")
    t = x["t"].dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    return x.assign(date=t.dt.normalize(), hm=t.dt.strftime("%H:%M"), fund=x["ticker"])


if __name__ == "__main__":
    print(run())
