"""P13 T13.3: fair-NAV roll-forward and adjusted premium (Spec §4.15.3) -> `data/derived/waterfall/fairnav_daily.parquet`.

A fund's NAV and its closing price are often struck hours apart, so the raw premium contains whatever the metal did in
between. `fnav = NAV x (1 + m)`, with `m` the metal's move from the NAV strike to the ETF close, and
`prem_adj_bps = 1e4 x (close / fnav - 1)`. Which proxy works was tested on development data (US to 2019, India to 2023;
`notebooks/p13_exploration/fairnav_*.py`):

| funds | NAV struck at | `proxy` | `m` |
|---|---|---|---|
| GLD, GLDM, IAU (from Dec 2010) | London 15:00 | `comex_vs_lbma` | COMEX front / London price, over its own 20-day median |
| SLV | London 12:00 | `comex_vs_lbma` | same, silver |
| Indian gold, silver to Mar 2026 | London 10:30 (gold), 12:00 (silver) | `mcx_polls` | midday to late MCX poll, prorated |
| Indian gold, silver from Apr 2026 | domestic spot, hour not published (OQ-10) | `same_basis` | 0 |
| US and Indian equity controls | same close as the price | `same_clock` | 0 |
| US futures funds, IAU before Dec 2010 | futures settlement | none | null: our futures closes ARE the settlements |
| bonds, foreign equity | evaluated / foreign close | none | null: no free same-day price |

`prem_peer_bps` is a second, separate measure: the premium minus the same day's median premium of the other funds on the
same commodity. Funds with the same NAV clock share the clock error, so it cancels; but a gap that ALL peers share
cancels too, so it says "dear against its peers", not "dear".

Point in time: every input must be known by tau(t), 08:00 local on the next trading day. Rows whose NAV was published
later are null (`nav_late`), also as peers.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.features.pit import decision_times, trading_days
from esw.pricing.band import gap_state

CARRY_WIN, CARRY_MIN = 20, 10  # trailing median of futures / London price: the slow carry, not a clock effect
US_METAL = {"US:GLD": "gold", "US:GLDM": "gold", "US:IAU": "gold", "US:SLV": "silver"}
# IAU's premium ignores the London-to-COMEX move until Nov 2010 and follows it one for one from Dec 2010.
LBMA_FROM = {"US:IAU": pd.Timestamp("2010-12-01")}
IN_METAL = {"IN_GOLD": "gold", "IN_SILVER": "silver"}
STRIKE_LONDON = {"gold": 10.5, "silver": 12.0}  # LBMA Gold AM, LBMA Silver, local London hours
IN_CLOSE_H = 15.25  # centre of the last half hour, over which NSE averages the close
MIN_POLL_GAP_H = 1.0
PEERS = {
    "US:GLD": "us_gold", "US:IAU": "us_gold", "US:GLDM": "us_gold",
    "US:USO": "us_oil", "US:USL": "us_oil", "US:DBO": "us_oil", "US:BNO": "us_oil", "US:UGA": "us_oil",
}  # fmt: skip
MIN_PEERS = {"US": 2, "IN": 3}
OUT = [
    "instrument_id", "date", "group", "close", "nav", "prem_bps", "move_bps", "fnav", "prem_adj_bps",
    "proxy", "fnav_null_reason", "adj_b", "adj_s", "adj_z", "adj_lo", "adj_hi", "prem_peer_bps", "n_peers", "peer_null_reason",
]  # fmt: skip


# ---------------------------------------------------------------- pure functions


def carry_free_move(fut: pd.Series, bench: pd.Series, win: int = CARRY_WIN, mn: int = CARRY_MIN) -> pd.Series:
    """Move from the benchmark's time to the future's time: today's ratio over its median on the `win` days before."""
    r = (fut / bench.where(bench > 0)).dropna()
    return r / r.rolling(win, min_periods=mn).median().shift(1) - 1


def poll_pairs(polls: pd.DataFrame, split_h: float = IN_CLOSE_H) -> pd.DataFrame:
    """Per metal and day: last poll before the ETF close and first poll after it (`mid`, `late`, hours `h_mid`,
    `h_late`), and `frozen` where both only repeat the previous day's last poll (D-045)."""
    p = polls[["metal", "date", "polled_at_ist", "price_inr"]].copy()
    p["h"] = p["polled_at_ist"].dt.hour + p["polled_at_ist"].dt.minute / 60
    p = p.sort_values(["metal", "date", "h"])
    k = ["metal", "date"]
    a = p[p["h"] < split_h].groupby(k)[["price_inr", "h"]].last().set_axis(["mid", "h_mid"], axis=1)
    b = p[p["h"] >= split_h].groupby(k)[["price_inr", "h"]].first().set_axis(["late", "h_late"], axis=1)
    out = pd.concat([a, b], axis=1).sort_index()
    last = out["late"].fillna(out["mid"]).groupby(level="metal").shift()
    out["frozen"] = out["mid"].eq(last) & out["late"].eq(last)
    return out.reset_index()


def strike_hour_ist(dates: pd.Series, metal: str) -> np.ndarray:
    """IST hour of the London fixing: 15:00 / 16:00 for gold, 16:30 / 17:30 for silver (summer / winter)."""
    d = pd.DatetimeIndex(dates).tz_localize("Europe/London") + pd.Timedelta(hours=12)
    summer = np.array([x.total_seconds() > 0 for x in d.map(lambda x: x.dst())], dtype=bool)
    return STRIKE_LONDON[metal] + 5.5 - summer.astype(float)


def poll_move(pairs: pd.DataFrame, strike_h: np.ndarray, close_h: float = IN_CLOSE_H) -> pd.Series:
    """Move from the NAV strike to the ETF close, at the average speed between the two polls. A strike after the
    late poll counts as at the late poll."""
    gap = pairs["h_late"] - pairs["h_mid"]
    speed = np.log(pairs["late"] / pairs["mid"]) / gap.where(gap >= MIN_POLL_GAP_H)
    hours = close_h - np.minimum(strike_h, pairs["h_late"])
    return np.expm1(speed * hours).where(~pairs["frozen"].fillna(False).astype(bool))


def peer_premium(
    prem: pd.Series, date: pd.Series, family: pd.Series, usable: pd.Series, min_peers: pd.Series
) -> pd.DataFrame:
    """Premium minus the median premium of the OTHER usable funds of the family on the day."""
    out = pd.DataFrame({"prem_peer_bps": np.nan, "n_peers": 0.0}, index=prem.index)
    for fam in family.dropna().unique():
        ix = prem.index[family.eq(fam) & usable & prem.notna()]
        if ix.empty:
            continue
        m = pd.DataFrame({"d": date.loc[ix], "p": prem.loc[ix]}).sort_values(["d", "p"])
        g = m.groupby("d")["p"]
        n, r = g.transform("size").to_numpy(), g.cumcount().to_numpy()
        start = np.arange(len(m)) - r
        v, k = m["p"].to_numpy(), n - 1  # k others, sorted; skip own rank r

        def other(j, v=v, start=start, r=r, n=n):
            j = j + (j >= r)
            return v[start + np.clip(j, 0, n - 1)]

        med = np.where(k > 0, (other((k - 1) // 2) + other(k // 2)) / 2, np.nan)
        out.loc[m.index, "n_peers"] = k
        out.loc[m.index, "prem_peer_bps"] = np.where(k > 0, v - med, np.nan)
    out.loc[out["n_peers"] < min_peers, "prem_peer_bps"] = np.nan
    return out


def proxy_of(instrument_id: pd.Series, group: pd.Series, nav_basis: pd.Series, date: pd.Series) -> pd.Series:
    """Proxy name per row; a reason starting with `no_` where there is none."""
    lbma = instrument_id.isin(list(US_METAL)) & date.ge(
        pd.to_datetime(instrument_id.map(LBMA_FROM)).fillna(pd.Timestamp(0))
    )
    metal_in = group.isin(list(IN_METAL))
    return pd.Series(
        np.select(
            [
                lbma,
                metal_in & nav_basis.eq("in_domestic_spot"),
                metal_in,
                nav_basis.isin(["us_close_16et", "in_close"]),
                instrument_id.isin(list(US_METAL)) | group.eq("US_COMM_FUT"),
            ],
            ["comex_vs_lbma", "same_basis", "mcx_polls", "same_clock", "no_price_after_settlement"],
            default="no_same_day_price",
        ),
        index=instrument_id.index,
    )


# ---------------------------------------------------------------- data


def _known(df: pd.DataFrame, tau: pd.DataFrame, on: str = "date") -> pd.DataFrame:
    """Rows of `df` known by the decision time of their own date."""
    d = df.merge(tau, on=on, how="left")
    return d[d["known_at"] <= d["tau"]].drop(columns="tau")


def _us_moves(settings: Settings) -> pd.DataFrame:
    ids = [f"{m}_usd_{k}" for m in ("gold", "silver") for k in ("fut", "navimpl")]
    s = pd.read_parquet(
        settings.path("curated") / "series_daily.parquet",
        columns=["series_id", "date", "value", "known_at"],
        filters=[("series_id", "in", ids)],
    )
    days = pd.Series(s["date"].unique())
    tau = pd.DataFrame({"date": days, "tau": decision_times(days, "US", trading_days("US", settings))})
    w = _known(s, tau).pivot(index="date", columns="series_id", values="value")
    out = [
        carry_free_move(w[f"{m}_usd_fut"], w[f"{m}_usd_navimpl"]).rename("move").reset_index().assign(metal=m)
        for m in ("gold", "silver")
    ]
    return pd.concat(out, ignore_index=True)


def _in_moves(settings: Settings) -> pd.DataFrame:
    polls = pd.read_parquet(settings.path("curated") / "in_spot_polls.parquet")
    days = pd.Series(polls["date"].unique())
    tau = pd.DataFrame({"date": days, "tau": decision_times(days, "IN", trading_days("IN", settings))})
    pairs = poll_pairs(_known(polls, tau))
    out = []
    for metal, g in pairs.groupby("metal"):
        out.append(g[["metal", "date"]].assign(move=poll_move(g, strike_hour_ist(g["date"], metal))))
    return pd.concat(out, ignore_index=True)


def build_fairnav(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    cols = ["instrument_id", "date", "market", "group", "close", "nav", "prem_bps", "valid", "nav_basis"]
    d = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet", columns=[*cols, "volume"]
    )
    k = ["instrument_id", "date"]
    known = pd.read_parquet(settings.path("curated") / "nav_daily.parquet", columns=[*k, "known_at"])
    d = d.merge(known, on=k, how="left")
    d["tau"] = pd.concat(
        [decision_times(g["date"], m, trading_days(m, settings)) for m, g in d.groupby("market")]
    )
    late = d["known_at"].isna() | (d["known_at"] > d["tau"])

    d["proxy"] = proxy_of(d["instrument_id"], d["group"], d["nav_basis"], d["date"])
    d["metal"] = d["instrument_id"].map(US_METAL).fillna(d["group"].map(IN_METAL))
    us, ind = _us_moves(settings), _in_moves(settings)
    for m in (us, ind):
        m["date"] = m["date"].astype(d["date"].dtype)
    moves = pd.concat([us.assign(proxy="comex_vs_lbma"), ind.assign(proxy="mcx_polls")], ignore_index=True)
    d = d.merge(moves, on=["proxy", "metal", "date"], how="left")
    d.loc[d["proxy"].isin(["same_basis", "same_clock"]), "move"] = 0.0
    d["fnav_null_reason"] = np.select(
        [~d["valid"], late, d["proxy"].str.startswith("no_"), d["move"].isna()],
        ["no_premium", "nav_late", d["proxy"], "proxy_input_missing"],
        default="",
    )
    ok = d["fnav_null_reason"].eq("")
    d["move_bps"] = 1e4 * d["move"].where(ok)
    d["fnav"] = d["nav"] * (1 + d["move"].where(ok))
    d["prem_adj_bps"] = 1e4 * (d["close"] / d["fnav"] - 1)

    fam = d["instrument_id"].map(PEERS).fillna(d["group"].where(d["group"].isin(list(IN_METAL))))
    fam = fam.mask(d["instrument_id"].isin(list(LBMA_FROM)) & d["proxy"].ne("comex_vs_lbma"))
    usable = d["valid"] & ~late & d["volume"].fillna(0).gt(0)
    d = d.join(peer_premium(d["prem_bps"], d["date"], fam, usable, d["market"].map(MIN_PEERS)))
    d["peer_null_reason"] = np.select(
        [fam.isna(), ~d["valid"], late, ~usable, d["prem_peer_bps"].isna()],
        ["no_peer_group", "no_premium", "nav_late", "no_trades", "too_few_peers"],
        default="",
    )
    d["proxy"] = d["proxy"].where(~d["proxy"].str.startswith("no_"), "")
    d = d.sort_values(k).reset_index(drop=True)
    st = [
        gap_state(g["prem_adj_bps"], g["prem_adj_bps"].notna(), settings.params).add_prefix("adj_")
        for _, g in d.groupby("instrument_id", sort=False)
        if g["prem_adj_bps"].notna().any()
    ]
    out = d.join(pd.concat(st))[OUT]
    path = settings.path("derived") / "waterfall" / "fairnav_daily.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(path, index=False)
    return out


# ---------------------------------------------------------------- report (development periods only)


def _dev(d: pd.DataFrame, settings: Settings, col: str = "date") -> pd.DataFrame:
    us = d["instrument_id"].str.startswith("US:")
    end = np.where(
        us, np.datetime64(settings.params.DEV_END), np.datetime64(settings.params_v2.INDIA_DEV_END)
    )
    return d[d[col].to_numpy() <= end]


def episode_check(ep: pd.DataFrame, daily: pd.DataFrame, col: str) -> pd.DataFrame:
    """Per episode: does the dislocation disappear when `col` replaces the premium? Same rule as `timing_suspect`
    (§4.10): at least half of the measured dislocation days fall below the threshold. `verdict` is `not measured`
    where `col` exists on less than half of them."""
    x = daily[daily["DD"] & daily["episode_id"].notna()].copy()
    x["have"] = x[col].notna()
    x["calm"] = (x[col] - x["b_lab_bps"]).abs() < x["thr_bps"]
    g = x.groupby("episode_id").agg(days=("DD", "size"), have=("have", "sum"), calm=("calm", "sum"))
    e = ep.merge(g, left_on="episode_id", right_index=True, how="left")
    e["verdict"] = np.where(e["calm"] >= e["have"] / 2, "disappears", "stays")
    e.loc[~(e["have"] >= e["days"] / 2), "verdict"] = "not measured"
    return e


FAMILY = {
    "US:GLD": "US gold (GLD, IAU, GLDM)", "US:IAU": "US gold (GLD, IAU, GLDM)", "US:GLDM": "US gold (GLD, IAU, GLDM)",
    "US:SLV": "US silver (SLV)", "US:USO": "US oil funds", "US:USL": "US oil funds", "US:DBO": "US oil funds",
    "US:BNO": "US oil funds", "US:UGA": "US oil funds", "IN_GOLD": "Indian gold", "IN_SILVER": "Indian silver",
}  # fmt: skip


def _noise(d: pd.DataFrame, col: str, base: str = "prem_bps") -> pd.DataFrame:
    """Raw against corrected premium on the same days: median size and daily noise (sd after 1% trimming)."""
    x = d.dropna(subset=[col, base])
    trim = lambda s: s.clip(s.quantile(0.01), s.quantile(0.99)).std()  # noqa: E731
    g = x.groupby("family")
    t = pd.DataFrame(
        {
            "fund-days": g.size(),
            "typical size before": g[base].agg(lambda s: s.abs().median()),
            "after": g[col].agg(lambda s: s.abs().median()),
            "spread (sd) before": g[base].agg(trim),
            "sd after": g[col].agg(trim),
        }
    )
    t["sd change %"] = 100 * (t["sd after"] / t["spread (sd) before"] - 1)
    return t.round(0).astype(int)


def fairnav_report(settings: Settings | None = None) -> str:
    settings = settings or get_settings()
    der = settings.path("derived")
    f = _dev(pd.read_parquet(der / "waterfall" / "fairnav_daily.parquet"), settings)
    f = f.assign(family=f["instrument_id"].map(FAMILY).fillna(f["group"].map(FAMILY)))
    f = f[f["prem_bps"].notna()]
    ok = f["prem_adj_bps"].notna()
    cov = f.assign(adj=ok, peer=f["prem_peer_bps"].notna()).groupby("group")
    cov = pd.DataFrame(
        {
            "fund-days with a premium": cov.size(),
            "fair NAV %": (100 * cov["adj"].mean()).round(0).astype(int),
            "peer premium %": (100 * cov["peer"].mean()).round(0).astype(int),
            "main reason when missing": f[~ok]
            .groupby("group")["fnav_null_reason"]
            .agg(lambda s: s.value_counts().index[0]),
        }
    ).fillna("")
    moved = f[f["proxy"].isin(["comex_vs_lbma", "mcx_polls"])]
    adj, peer = _noise(moved, "prem_adj_bps"), _noise(f, "prem_peer_bps")

    ep = pd.read_parquet(der / "labels" / "episodes.parquet")
    ep = _dev(_dev(ep, settings, "onset"), settings, "end")  # the whole episode inside development
    lab = pd.read_parquet(der / "labels" / "daily_labels.parquet")
    lab = lab[lab["episode_id"].isin(set(ep["episode_id"]))]
    lab = lab.merge(
        f[["instrument_id", "date", "prem_bps", "prem_adj_bps", "prem_peer_bps"]],
        on=["instrument_id", "date"],
    )
    ep = ep[~ep["group"].isin(["US_CTRL", "IN_CTRL", "IN_DEBT"])]  # same clock: nothing to correct
    kind = ep["timing_suspect"].map({True: "clock suspected", False: "not suspected"})
    ep = ep.assign(kind=kind)
    order = ["disappears", "stays", "not measured"]
    tabs, shown = {}, {}
    for col in ("prem_adj_bps", "prem_peer_bps"):
        e = episode_check(ep, lab, col)
        shown[col] = e
        t = pd.crosstab([e["group"], e["kind"]], e["verdict"]).reindex(columns=order, fill_value=0)
        tabs[col] = t[t[["disappears", "stays"]].sum(axis=1) > 0]
    e = shown["prem_adj_bps"]
    m = e[e["verdict"].ne("not measured")]
    sus, oth = m[m["timing_suspect"]], m[~m["timing_suspect"]]
    n = lambda x: int(x["verdict"].eq("disappears").sum())  # noqa: E731
    metals = lambda x: x["group"].eq("US_COMM_PHYS")  # noqa: E731
    top = lab[lab["DD"]].copy()
    top["i"] = top["prem_bps"].abs()
    top = top.sort_values("i").groupby("episode_id").last()[["prem_bps", "prem_adj_bps"]]
    us = m[metals(m)].merge(top, left_on="episode_id", right_index=True).sort_values("onset")
    us = pd.DataFrame(
        {
            "fund": us["instrument_id"].str[3:],
            "from": us["onset"].dt.strftime("%d %b %Y"),
            "to": us["end"].dt.strftime("%d %b %Y"),
            "P09 suspected the clock": us["timing_suspect"].map({True: "yes", False: "no"}),
            "worst premium, bps": us["prem_bps"].round(0).astype(int),
            "same day, adjusted": us["prem_adj_bps"].round(0).astype(int),
            "verdict": us["verdict"],
        }
    )
    ung = shown["prem_adj_bps"].query("instrument_id == 'US:UNG'").sort_values("peak_prem_bps").tail(1)
    ung_txt = "".join(
        f"The largest, UNG from {r.onset:%d %b %Y} (peak {r.peak_prem_bps / 100:.0f}%), is a futures fund: no fair NAV is "
        "computed, so the episode is untouched."
        for r in ung.itertuples()
    )
    lines = [
        "# Fair NAV: how much of the premium is only a clock difference? (P13)",
        "",
        "Model estimate for internal research. Not investment advice.",
        "",
        "Development data only: US to 2019, India to 2023.",
        "",
        "## The idea",
        "",
        "A fund's NAV and its market price are often struck hours apart. Example: SLV's NAV uses the London silver price of "
        "noon London, but the ETF trades until 4 pm New York, nine hours later. If silver rises 2% in between, the ETF "
        "looks 2% dear although nothing is wrong. The fair NAV moves the official NAV forward (or back) to the time of the "
        "ETF's close, using a price of the same metal. The adjusted premium compares the ETF with that.",
        "",
        "## Result",
        "",
        f"- **Episodes P09 suspected to be clock effects:** the correction could be tested on {len(sus)}; "
        f"{n(sus)} disappear. In US gold and silver: {n(sus[metals(sus)])} of {len(sus[metals(sus)])}. "
        f"In Indian gold and silver: {n(sus[~metals(sus)])} of {len(sus[~metals(sus)])}.",
        f"- **Episodes not suspected:** {len(oth)} tested, {n(oth)} disappears. {ung_txt}",
        "- **US gold and silver: the correction works.** It removes a large part of the daily noise (first table).",
        "- **India: it changes little.** The Indian NAV is struck within an hour of the ETF close for gold and about one to "
        "two hours after it for silver, so there is little to correct. Indian gaps that last for days are not clock effects.",
        "",
        "### Premium before and after the fair NAV (bps, same days)",
        "",
        adj.to_markdown(),
        "",
        "`typical size` = median absolute premium. `sd` = standard deviation with the extreme 1% on each side capped.",
        "",
        "### Dislocation episodes under the adjusted premium",
        "",
        "An episode disappears when at least half of its days fall below the P09 threshold.",
        "",
        tabs["prem_adj_bps"].reset_index().to_markdown(index=False),
        "",
        "Funds missing from this table have no fair NAV, or share one clock for NAV and price (equity controls), so nothing "
        "can change. In India P09 suspected a clock effect "
        "because the price matched the next day's NAV better. The hours explain none of it: in those cases the NAV came "
        "to the price a day later.",
        "",
        "The US gold and silver episodes one by one. Silver on 19 March 2008 looked 7% cheap and was not cheap at all. The "
        "crash of May 2011 stays: about half of that gap was real, or moved after the futures close.",
        "",
        us.to_markdown(index=False),
        "",
        "## Which funds have a fair NAV",
        "",
        cov.to_markdown(),
        "",
        "- **US futures funds (oil, gas, grains): none.** Their NAV uses the futures settlement at 2:30 pm New York. The "
        "futures closes we have are those same settlements (two sources agree within 0.1% on 98% of days or more), so "
        "nothing shows the move up to 4 pm.",
        "- **IAU before December 2010: none.** Until then its NAV followed the COMEX settlement; the change to the London price "
        "shows clearly in the data.",
        "- **Bond and foreign equity funds: none.** No free same-day price exists.",
        "- **Indian funds from April 2026** are valued on the domestic exchange price. The hour is not published, so no clock "
        "correction is made; this was fixed without looking at results from that period.",
        "",
        "## A second measure: dear or cheap against its peers",
        "",
        "Funds on the same commodity share the same clock error. Subtracting the median premium of the other funds removes "
        "it, without needing any futures price.",
        "",
        peer.to_markdown(),
        "",
        "**Read with care:** it also removes a gap that all funds share. In 2015 and 2016 most Indian gold ETFs stood 2 to 3% "
        'below NAV together, and this measure shows almost none of that. It answers "which fund is dear", not "is the '
        'market dear".',
        "",
        "Episodes under the peer measure:",
        "",
        tabs["prem_peer_bps"].reset_index().to_markdown(index=False),
        "",
        "## Limits",
        "",
        "- COMEX closes are taken at about 1:30 pm New York, the ETF at 4 pm, so some US clock noise stays.",
        "- For India the metal is assumed to move at a steady speed between the midday and the late-afternoon MCX price.",
        "- The official premium stays the basis of all labels; the adjusted one is a feature and a robustness check.",
        "",
    ]
    text = "\n".join(lines)
    out = settings.path("reports") / "pricing" / "fairnav_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return text
