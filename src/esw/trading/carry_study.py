"""P16: does owning gold through the MCX future and T-bills really beat the gold ETF? (F11, D-048, H-CARRY)

Development period only. `carry_study` stress-tests `esw.trading.carry`, splits the gain into its causes, and checks
how well the planned held-out test can work.

**How the gain is measured.** The ETF closes at 15:30, the future settles in the evening. That adds up to one evening
of gold moves to every single day, which cancels the next day. Adding up days inside calendar months leaves the noise
of every month end in the figures and makes the interval far too wide. Here the running total of the daily excess is
averaged over each calendar month and the change between months is used (`monthly_steps`). Interval: blocks of three
neighbouring months (`interval`), since averaging links neighbours. Both choices use no fitted number.

A second, much quieter measure is the holding-cost advantage per roll (`esw.trading.carry.holding_cost_advantage`): the
T-bill interest plus the ETF's cost minus the premium of the next contract and the roll cost. `cost_interval` is its
95% range for few observations.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

from esw.config import Settings, get_settings
from esw.pricing.panel import _cur
from esw.reporting.wording import DISCLAIMER
from esw.trading.carry import (
    Case,
    _etf_against_future,
    _inputs,
    compare,
    fund_switch,
    holding_cost_advantage,
    study_end,
    summarise,
)

START = pd.Timestamp("2015-01-01")
FUNDS = ("GOLDBEES", "HDFCGOLD", "SBIGOLD", "GOLD1")
BLOCK = 3
VERSIONS = {"excess": "always future", "rule_excess": "cheaper route at each roll"}
CRORE = 1e7
LOT_10G = {"GOLD": 100, "GOLDM": 10}  # price is per 10 g; lots of 1 kg and 100 g

CASES: dict[str, dict] = {
    "headline": {},
    "low trading cost: 2 bps half-spread per leg": {"case": Case(future_half_bps=2)},
    "roll costs doubled": {"case": Case(roll_cost_mult=2)},
    "large orders: 15 bps half-spread per leg": {"case": Case(future_half_bps=15)},
    "very large orders: 25 bps half-spread per leg": {"case": Case(future_half_bps=25)},
    "margin 10%, earning nothing": {"case": Case(margin=0.10)},
    "margin 15%, earning nothing": {"case": Case(margin=0.15)},
    "margin 25%, earning nothing": {"case": Case(margin=0.25)},
    "cash earns T-bill minus 25 bps": {"case": Case(cash_haircut=0.0025)},
    "cash earns T-bill minus 50 bps": {"case": Case(cash_haircut=0.005)},
    "bills held to maturity (91-day ladder)": {"case": Case(cash_ladder=True)},
    "decision one more day late": {"case": Case(decision_lag=2)},
    "roll 3 days later": {"case": Case(roll_days=2)},
    "roll 3 days earlier": {"case": Case(roll_days=8)},
    "margin 15%, bill minus 50 bps, 15 bps half-spread": {
        "case": Case(margin=0.15, cash_haircut=0.005, future_half_bps=15)
    },
}


# ---------------------------------------------------------------- measurement
def monthly_steps(excess: pd.Series, start=START) -> pd.Series:
    """Change of the month-average running total of a daily excess return. The month before `start` is the base."""
    level = excess.dropna().cumsum()
    m = level.groupby(level.index.to_period("M")).mean().diff().dropna()
    return m[m.index >= pd.Timestamp(start).to_period("M")]


def block_means(v: np.ndarray, block: int, n_rep: int, seed: int) -> np.ndarray:
    """Means of `n_rep` circular block-bootstrap samples along the last axis of `v` (one series, or one per row)."""
    v = np.atleast_2d(np.asarray(v, float))
    n = v.shape[1]
    rng = np.random.default_rng(seed)
    first = rng.integers(0, n, (n_rep, -(-n // block)))
    ix = ((first[..., None] + np.arange(block)).reshape(n_rep, -1)[:, :n]) % n
    weight = np.zeros((n_rep, n))
    np.add.at(weight, (np.arange(n_rep)[:, None], ix), 1.0 / n)
    return (v @ weight.T).squeeze()


def interval(steps: pd.Series | np.ndarray, seed: int, block: int = BLOCK, n_rep: int = 2000) -> tuple:
    """95% interval of the yearly mean, in %."""
    b = block_means(np.asarray(steps, float), block, n_rep, seed) * 1200
    return float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))


def describe(steps: pd.Series, seed: int) -> dict:
    lo, hi = interval(steps, seed)
    y = steps.groupby(steps.index.year).sum()
    return {
        "months": len(steps), "pct_a_year": 1200 * steps.mean(), "lo": lo, "hi": hi,
        "years_ahead": f"{int((y > 0).sum())}/{len(y)}", "worst_12m": 100 * steps.rolling(12).sum().min(),
    }  # fmt: skip


def per_year(x: pd.DataFrame) -> float:
    """Yearly advantage in % of a table of holding periods."""
    return float(100 * x["advantage"].sum() / (x["days"].sum() / 365.25))


def cost_interval(adv: np.ndarray, seed: int, block: int = BLOCK, n_rep: int = 2000) -> np.ndarray:
    """Half-width of the 95% range of the mean per holding period (one series, or one per row): block-bootstrap
    standard error (corrected for the sample size) times Student's t with as many degrees of freedom as whole blocks.
    With 16 periods the plain bootstrap range is too narrow: it passes a zero gain 9 to 15 times in 100, not 2.5."""
    adv = np.atleast_2d(np.asarray(adv, float))
    n = adv.shape[1]
    se = np.atleast_2d(block_means(adv, block, n_rep, seed)).std(axis=1) * np.sqrt(n / (n - 1))
    return se * student.ppf(0.975, n // block)


def describe_cost(x: pd.DataFrame, seed: int) -> dict:
    per_pa = len(x) / (x["days"].sum() / 365.25)
    half = 100 * per_pa * float(cost_interval(x["advantage"].to_numpy(), seed)[0])
    m = per_year(x)
    y = x.groupby(x.index.year)["advantage"].sum()
    return {
        "periods": len(x), "pct_a_year": m, "lo": m - half, "hi": m + half,
        "years_ahead": f"{int((y > 0).sum())}/{len(y)}", "worst_6_rolls": 100 * x["advantage"].rolling(6).sum().min(),
    }  # fmt: skip


def cost_power(x: pd.DataFrame, periods: int, effects, seed: int, source_block: int = 6, n_sim: int = 2000):
    """As `power`, for the holding-cost advantage; source blocks of one year (six rolls)."""
    v = x["advantage"].to_numpy(float)
    v, per_pa = v - v.mean(), len(v) / (x["days"].sum() / 365.25)
    rng = np.random.default_rng(seed)
    first = rng.integers(0, len(v), (n_sim, -(-periods // source_block)))
    sims = v[((first[..., None] + np.arange(source_block)).reshape(n_sim, -1)[:, :periods]) % len(v)]
    half = 100 * per_pa * cost_interval(sims, seed + 1)
    mean = 100 * per_pa * sims.mean(axis=1)
    rows = [
        {"true_pct": e, "pass": float((mean + e > half).mean()), "half_width": float(half.mean())}
        for e in effects
    ]
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- jobs (one process each)
def _run(kw: dict, settings: Settings) -> pd.DataFrame:
    return compare(**({"metal": "gold", "ticker": "GOLDBEES", "settings": settings} | kw))


def _pool(jobs: dict[str, dict], settings: Settings) -> dict[str, pd.DataFrame]:
    with ProcessPoolExecutor(max_workers=6) as pool:
        futures = {k: pool.submit(_run, kw, settings) for k, kw in jobs.items()}
        return {k: f.result() for k, f in futures.items()}


def table(runs: dict[str, pd.DataFrame], seed: int, start=START) -> pd.DataFrame:
    rows = []
    for name, d in runs.items():
        for col, version in VERSIONS.items():
            rows.append({"case": name, "version": version} | describe(monthly_steps(d[col], start), seed))
    return pd.DataFrame(rows)


def periods(d: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Starting later, and leaving years out."""
    rows = []
    for col, version in VERSIONS.items():
        s = monthly_steps(d[col])
        y = s.index.year
        cuts = {f"from {k}": s[y >= k] for k in range(2016, 2023)}
        cuts |= {f"without {k}": s[y != k] for k in np.unique(y)}
        cuts["without 2015-2016"] = s[y > 2016]
        cuts["without 2017-2018 (the two best years)"] = s[(y < 2017) | (y > 2018)]
        rows += [{"case": k, "version": version} | describe(v, seed) for k, v in cuts.items()]
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- where the gain comes from
def decompose(settings: Settings, ticker: str = "GOLDBEES", start=START, end=None) -> pd.DataFrame:
    """Yearly points of the "always future" gain, per calendar year (month averages, December to December).

    curve     T-bill yield minus what the futures curve charges for holding gold
    margin    interest lost on the margin
    rolls     trading costs of the rolls
    fund_cost gold per ETF unit shrinking: import value of the metal against the NAV
    india     Indian gold rising against import cost, which the NAV follows (falls: negative)
    discount  the ETF price falling against its NAV (rises: negative)
    """
    end = study_end(settings, end=end)
    x = _inputs("gold", settings, end)
    f, d, m = x["f"], x["f"].index, x["margin"]
    days = np.r_[0.0, np.diff(d.to_numpy()) / np.timedelta64(1, "D")]
    bill = x["bill"] * days / 365
    lf = np.log(f["index"].ffill())
    l1 = pd.read_parquet(settings.path("derived") / "waterfall" / "layer1_daily.parquet")
    l1 = l1[l1["metal"].eq("gold") & (l1["date"] <= end)].set_index("date").reindex(d)
    spot, parity = np.log(l1["domestic_spot_inr"]), np.log(l1["parity_inr"])
    # ETF and NAV relative to the future, as levels
    etf = _etf_against_future(ticker, f, settings, end).cumsum()
    nav = _etf_against_future(ticker, f, settings, end, col="nav").cumsum()
    level = pd.DataFrame(
        {
            "bill": bill.cumsum(), "margin": -(m * bill).cumsum(),
            "rolls": -pd.Series(np.where(f["roll"], x["turn"] + 2 * x["half"], 0) / 1e4, index=d).cumsum(),
            "hold": lf - spot, "india": spot - parity, "fund_cost": parity - lf - nav, "discount": nav - etf,
        }
    )  # fmt: skip
    month = level.groupby(level.index.to_period("M")).mean()
    dec = month[month.index.month == 12]
    dec = dec[dec.index.year >= pd.Timestamp(start).year - 1]
    y = 100 * dec.diff().dropna(how="all")
    y.index = y.index.year
    y["curve"] = y["bill"] + y["hold"]
    parts = ["curve", "margin", "rolls", "fund_cost", "india", "discount"]
    y["total"] = y[parts].sum(axis=1)
    y["structural"] = y[["curve", "margin", "rolls", "fund_cost"]].sum(axis=1)
    out = y[[*parts, "total", "structural"]]
    return pd.concat([out, out.mean().to_frame("mean").T]).rename_axis("year")


# ---------------------------------------------------------------- can the held-out test work?
def power(
    steps: pd.Series, months: int, effects=(0.0, 1.0, 1.5, 2.0, 2.5, 3.0), block: int = BLOCK,
    n_sim: int = 2000, seed: int = 0, source_block: int = 12,
) -> pd.DataFrame:  # fmt: skip
    """Chance that the lower end of the 95% interval is above zero after `months`, for a true yearly gain.
    Test periods are drawn in one-year blocks from the development steps, centred on zero."""
    v = np.asarray(steps, float)
    v = v - v.mean()
    rng = np.random.default_rng(seed)
    first = rng.integers(0, len(v), (n_sim, -(-months // source_block)))
    ix = (first[..., None] + np.arange(source_block)).reshape(n_sim, -1)[:, :months] % len(v)
    sims = v[ix]
    b = 1200 * block_means(sims, block, 2000, seed + 1)
    lo, hi = np.quantile(b, [0.025, 0.975], axis=1)
    return pd.DataFrame(
        [
            {"true_pct": e, "pass": float((lo + e > 0).mean()), "half_width": float((hi - lo).mean() / 2)}
            for e in effects
        ]
    )


def windows(steps: pd.Series, months: int, seed: int) -> dict:
    """Every stretch of `months` in the development period, tested as the held-out years will be."""
    v = steps.to_numpy(float)
    w = np.lib.stride_tricks.sliding_window_view(v, months)
    b = 1200 * block_means(w, BLOCK, 2000, seed)
    return {
        "stretches": len(w), "worst_pct": float(1200 * w.mean(1).min()),
        "positive": float((w.mean(1) > 0).mean()), "pass": float((np.quantile(b, 0.025, axis=1) > 0).mean()),
    }  # fmt: skip


def raw_steps(excess: pd.Series, start=START) -> pd.Series:
    """Plain monthly sums of the daily excess: the noisier way of P14."""
    m = excess.dropna().groupby(excess.dropna().index.to_period("M")).sum()
    return m[m.index >= pd.Timestamp(start).to_period("M")]


# ---------------------------------------------------------------- tax and size
def after_tax(yearly: pd.DataFrame, future_tax: float, etf_tax: float) -> dict:
    """Illustration. `yearly`: simple returns `future_route` and `etf` per year. The futures route pays `future_tax`
    on each year's gain (losses are carried forward); the ETF pays `etf_tax` on the whole gain at the end."""
    wealth, carried = 1.0, 0.0
    for r in yearly["future_route"]:
        gain = wealth * r
        taxable = max(gain - carried, 0.0)
        carried = max(carried - gain, 0.0)
        wealth += gain - future_tax * taxable
    etf = float((1 + yearly["etf"]).prod())
    etf -= etf_tax * max(etf - 1, 0)
    n = len(yearly)
    a, b = wealth ** (1 / n) - 1, etf ** (1 / n) - 1
    return {"future_pct": 100 * a, "etf_pct": 100 * b, "difference": 100 * (a - b)}


def break_even_tax(yearly: pd.DataFrame, etf_tax: float) -> float:
    """Yearly tax rate on the futures route at which both routes end equal."""
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if after_tax(yearly, mid, etf_tax)["difference"] > 0 else (lo, mid)
    return lo


COST = "holding-cost advantage per roll"


def holding_ends(settings: Settings) -> int:
    """Completed holding periods in the held-out years, from the expiry calendar (dates only, no prices)."""
    e = pd.read_csv(settings.path("reference") / "expiry_calendar.csv", parse_dates=["expiry_date"])
    e = e[e["exchange"].eq("MCX") & e["symbol"].eq("GOLD")]["expiry_date"]
    lo, hi = settings.params_v2.INDIA_LOCKBOX_START, settings.params.DATA_CUTOFF
    return (
        int(e.between(pd.Timestamp(lo) + pd.Timedelta(days=8), pd.Timestamp(hi) + pd.Timedelta(days=8)).sum())
        - 1
    )


TAX_CASES = [
    ("a fund that pays no tax itself", 0.0, 0.0),
    ("a company taxed at 25% either way", 0.25, 0.25),
    ("a person: 30% a year against 12.5% at the end", 0.30, 0.125),
    ("a person: 30% a year against 20% at the end", 0.30, 0.20),
]


def capacity(settings: Settings, sizes_crore=(10, 100, 1000)) -> pd.DataFrame:
    """Position sizes against the trading and open interest of MCX gold, by year (medians)."""
    f = _cur(settings, "futures_daily")
    f = f[f["symbol"].isin(LOT_10G) & (f["date"] <= study_end(settings)) & (f["date"] >= "2015-05-01")]
    k = f["symbol"].map(LOT_10G) * f["settle"] / CRORE
    f = f.assign(value=f["volume"] * k, oi=f["open_interest"] * k)
    day = f.groupby(["symbol", "date"])[["value", "oi"]].sum().reset_index()
    day["year"] = day["date"].dt.year
    out = day.groupby(["symbol", "year"])[["value", "oi"]].median().reset_index()
    for s in sizes_crore:
        out[f"{s}_cr_share_of_oi"] = s / out["oi"]
        out[f"{s}_cr_share_of_a_day"] = s / out["value"]
    return out


def fund_table(settings: Settings) -> pd.DataFrame:
    """H-FUND: a gold fund that holds metal or futures, for several costs and starting years."""
    rows = []
    for half, metal in ((5, 10), (5, 25), (2, 10), (15, 10)):
        x = fund_switch("gold", settings, metal, case=Case(future_half_bps=half))
        for col, version in (("excess", "always futures"), ("rule_excess", "only when quoted cheaper")):
            for y in (2015, 2018, 2021):
                r = describe(monthly_steps(x[col], f"{y}-01-01"), settings.params.SEED)
                used = x["use_future"].loc[f"{y}" :].astype(float).mean() if col == "rule_excess" else 1.0
                rows.append(
                    {"future_half_spread_bps": half, "metal_cost_bps": metal, "from": y, "version": version,
                     "time_in_futures": f"{used:.0%}"} | r
                )  # fmt: skip
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- report
def _md(t: pd.DataFrame, digits: int = 1) -> str:
    return t.round(digits).to_markdown(index=False)


def _pct(t: pd.DataFrame, cols) -> pd.DataFrame:
    return t.assign(**{c: t[c].map("{:.0%}".format) for c in cols})


def carry_study(settings: Settings | None = None, run_dir=None, reports_dir=None) -> dict:
    """Run everything, write `carry_dev.md` and `.csv` to `reports_dir` (default reports/trading) and copies of the
    tables to `run_dir`. Returns the headline figures for the run registry."""
    settings = settings or get_settings()
    seed = settings.params.SEED
    out = Path(reports_dir) if reports_dir else settings.path("reports") / "trading"
    out.mkdir(parents=True, exist_ok=True)
    funds = {f"price of {t}": {"ticker": t} for t in FUNDS}
    funds["average of the four funds"] = {"ticker": FUNDS}
    funds["NAV of GOLDBEES"] = {"etf_col": "nav"}
    funds["average NAV of the four funds"] = {"ticker": FUNDS, "etf_col": "nav"}
    jobs = funds | CASES | {"silver": {"metal": "silver", "ticker": "SILVERBEES"}}
    runs = _pool(jobs, settings)
    assert max(d.index.max() for d in runs.values()) <= study_end(settings)
    head = runs["headline"]
    bench = table({k: runs[k] for k in funds}, seed)
    stress = table({k: runs[k] for k in CASES}, seed)
    cuts = periods(head, seed)
    old = pd.DataFrame(
        [{"version": v} | summarise(head.loc[START:, c], settings) for c, v in VERSIONS.items()]
    )
    parts = decompose(settings)

    held = pd.date_range(settings.params_v2.INDIA_LOCKBOX_START, settings.params.DATA_CUTOFF, freq="ME")
    months = len(held)  # whole months, dates only
    pw, win = [], []
    ways = {
        "GOLDBEES price, always future": monthly_steps(head["excess"]),
        "GOLDBEES price, cheaper route": monthly_steps(head["rule_excess"]),
        "average of four funds, always future": monthly_steps(runs["average of the four funds"]["excess"]),
        "GOLDBEES NAV, always future": monthly_steps(runs["NAV of GOLDBEES"]["excess"]),
    }
    for k, s in ways.items():
        pw.append(power(s, months, seed=seed).assign(measure=k))
        win.append({"measure": k} | windows(s, months, seed))
    raw = power(raw_steps(head["excess"]), months, block=1, seed=seed)
    pw.append(raw.assign(measure="P14 way (plain months), GOLDBEES price, always future"))
    adv = holding_cost_advantage("gold", settings, start="2014-11-01")
    ends = holding_ends(settings)
    pw.append(cost_power(adv, ends, raw["true_pct"], seed).assign(measure=COST))
    costs = {"headline": adv}
    for k in ("low trading cost: 2 bps half-spread per leg", "roll costs doubled",
              "large orders: 15 bps half-spread per leg", "margin 15%, earning nothing",
              "cash earns T-bill minus 50 bps", "margin 15%, bill minus 50 bps, 15 bps half-spread"):  # fmt: skip
        costs[k] = holding_cost_advantage("gold", settings, case=CASES[k]["case"], start="2014-11-01")
    costs["without counting the ETF's yearly cost"] = holding_cost_advantage(
        "gold", settings, 0.0, start="2014-11-01"
    )
    for k in (2018, 2020, 2021):
        costs[f"from {k}"] = adv[adv.index.year >= k]
    cost = pd.DataFrame([{"case": k} | describe_cost(v, seed) for k, v in costs.items()])
    c0 = cost.iloc[0]
    pw, win = pd.concat(pw), pd.DataFrame(win)
    wide = pw.pivot(index="measure", columns="true_pct", values="pass")
    wide.columns = [f"true gain {c:g}%" for c in wide]
    wide.insert(0, "half_width_pct", pw.groupby("measure")["half_width"].first())
    wide = wide.reset_index()

    d = head.loc[START:]
    yearly = pd.DataFrame(
        {"future_route": (1 + d["ret"]).groupby(d.index.year).prod() - 1,
         "etf": (1 + d["etf"]).groupby(d.index.year).prod() - 1}
    )  # fmt: skip
    tax = pd.DataFrame([{"investor": n} | after_tax(yearly, a, b) for n, a, b in TAX_CASES])
    be = break_even_tax(yearly, 0.125)
    cap = capacity(settings)
    silver = table({"silver, SILVERBEES": runs["silver"]}, seed, "2022-03-01")

    m = parts.loc["mean"]
    noise = float(np.sqrt(max(-d["excess"].cov(d["excess"].shift(1)), 0)))
    rolls_pa = float(d["roll_cost"].gt(0).sum() / (len(d) / 248))
    h = stress[stress["case"].eq("headline")].set_index("version")
    a, r = h.loc["always future"], h.loc["cheaper route at each roll"]
    be_roll = a["pct_a_year"] * 100 / (2 * rolls_pa)
    pass2 = pw[pw["true_pct"].eq(2.0)].set_index("measure")["pass"]
    size0 = pw[pw["true_pct"].eq(0.0)].set_index("measure")["pass"]
    main = "GOLDBEES price, always future"
    recent = cap[cap["year"].eq(cap["year"].max())].set_index("symbol")
    by_year = pd.DataFrame(
        {v: 100 * monthly_steps(head[c]).groupby(lambda p: p.year).sum() for c, v in VERSIONS.items()}
    ).rename_axis("year")

    text = [
        "# Owning gold through the future and T-bills instead of the ETF: stress test",
        "",
        f"*{DISCLAIMER}* Development data only ({START:%b %Y} to {d.index.max():%b %Y}). Built by `esw study carry`. "
        "Percent a year, after trading costs, before tax unless stated.",
        "",
        "## 1. In short",
        "",
        f"- The future with the cash in T-bills beat GOLDBEES by **{a['pct_a_year']:.1f}% a year** "
        f"({a['lo']:.1f} to {a['hi']:.1f}), ahead in {a['years_ahead'].replace('/', ' of ')} years.",
        f"- About **{m['structural']:.1f} points** have lasting causes: the futures curve charges less than the T-bill "
        "yield, and the ETF has a yearly cost. The rest is drift of prices that need not repeat "
        f"({m['total'] - m['structural']:+.1f}).",
        f"- Choosing the cheaper route at each roll gave {r['pct_a_year']:.1f}% ({r['lo']:.1f} to {r['hi']:.1f}). "
        "Against the NAV it was no better than always holding the future, so its lead is partly luck with the ETF's "
        "premium.",
        f"- **Tax decides who can use it.** For a person taxed at 30% a year on futures the gain disappears: the yearly "
        f"tax rate at which both routes are equal is about {be:.0%} on these years.",
        f"- Counted from quoted prices at the rolls alone, the future was {c0['pct_a_year']:.1f}% a year cheaper to hold "
        f"({c0['lo']:.1f} to {c0['hi']:.1f}).",
        f"- **The held-out years are short.** A true gain of 2% a year would be confirmed in {pass2[main]:.0%} of cases "
        f"from fund prices, and in {pass2[COST]:.0%} from the holding cost. Section 7 proposes the second as the main "
        "test.",
        "- Weak spots: trading costs at the roll, a large margin that earns nothing, and years in which the "
        "futures curve rose as fast as T-bills (2019, 2021). The saving has shrunk: "
        f"{cost.set_index('case').loc['from 2021', 'pct_a_year']:.1f}% a year from 2021 on.",
        "",
        "## 2. Against which gold fund?",
        "",
        _md(bench),
        "",
        "`lo`, `hi`: 95% range. `worst_12m`: worst 12 months in a row, in %. Year by year against GOLDBEES:",
        "",
        by_year.round(1).T.to_markdown(),
        "",
        "## 3. Where the gain comes from (always future, against GOLDBEES)",
        "",
        _md(parts.reset_index()),
        "",
        "- `curve`: T-bill yield minus the yearly charge in the futures curve. `margin`: interest lost on the margin. "
        "`rolls`: roll costs. `fund_cost`: the fund's running cost. `structural` is the sum of these four.",
        "- `india`: Indian gold moving against import cost. `discount`: the ETF price moving against its NAV. Together "
        "they are the drift of the ETF price against gold in India. They can turn round.",
        f"- **Without any such drift the gain would have been about {m['structural']:.1f}% a year.** Single years are "
        "noisy because the spot price and the future are taken hours apart.",
        "",
        "## 4. Can it be broken?",
        "",
        _md(stress),
        "",
        f"- Break-even: the future would have to cost about {be_roll:.0f} bps per leg more at every roll before the gain "
        f"is gone ({rolls_pa:.0f} rolls a year, two legs).",
        "- \"Roll 3 days later\" falls inside MCX's delivery period, so it is not a usable improvement.",
        "- The 5 bps half-spread is an assumption with no measured source; the traded contract moves in steps of Re 1 "
        "(about 0.2 bps). A real quote for the calendar spread would settle the largest cost item.",
        "- The exchange's minimum margin (5 to 7%) is used in the headline. Brokers ask for more, and a buffer for daily "
        "losses is needed; see the 15% and 25% rows.",
        "",
        "Other periods:",
        "",
        _md(cuts),
        "",
        "### The same question from quoted prices only",
        "",
        "Holding-cost advantage: T-bill interest on the cash plus the ETF's yearly cost (0.8%, assumed), minus the price "
        "step to the next contract and the roll cost. Both contracts are quoted at the same moment, so there is no clock "
        "noise and no ETF premium in it.",
        "",
        _md(cost),
        "",
        "## 5. Checks of the method",
        "",
        "- **One timing slip found and fixed.** The rule's switch was booked from the morning of the roll day, although "
        "it is traded at that day's close. It now earns from the next day. Effect on the rule: from 2.4 to "
        f"{old.loc[1, 'mean_pct']:.1f}% a year; \"always future\" is unchanged.",
        "- The T-bill yield and the curve are those of the day before. RBI's auction yield is simple interest on the "
        "price paid (365-day year), which is how it is used.",
        "- Rolls use the prices of both contracts on the same day; the jump between contracts is never booked. The held "
        "contract traded on every day since 2015.",
        f"- **Clock noise.** ETF close and futures settlement are hours apart: about {1e4 * noise:.0f} bps of noise on a "
        "single day, cancelled the next. Plain monthly sums keep it at every month end, and give "
        f"{old.loc[0, 'mean_pct']:.1f}% ({old.loc[0, 'lo']:.1f} to {old.loc[0, 'hi']:.1f}). Month averages remove most of "
        "it.",
        "",
        "## 6. Can the held-out years prove it?",
        "",
        f"Chance that the lower end of the 95% range is above zero after {months} months, from simulated periods built "
        "out of development years:",
        "",
        _md(_pct(wide, wide.columns[2:]), 2),
        "",
        f"With no true gain at all the tests would pass in {size0[main]:.0%} (fund price) and {size0[COST]:.0%} (holding "
        "cost) of cases; 2.5% is intended.",
        "",
        "Every stretch of the same length inside the development period:",
        "",
        _md(_pct(win, ["positive", "pass"])),
        "",
        "## 7. Proposed test (H-CARRY)",
        "",
        "- **Primary.** The holding-cost advantage of the MCX gold future over a gold ETF, percent a year, for every "
        f"holding period that starts in the held-out years ({ends} periods). ETF cost 0.8%, exchange margin earning "
        "nothing, 5 bps half-spread and charges per leg. Range: mean plus or minus Student's t (as many degrees of "
        "freedom as whole blocks of three rolls) times the block-bootstrap standard error.",
        "- **Pass:** the lower end of the range is above zero, **and** the gain measured against the traded price of "
        "GOLDBEES (month averages, base December 2023) is above zero as a point figure. The second condition makes sure "
        "that the saving showed up in real prices.",
        "- **Secondary, reported without pass or fail:** the gain against GOLDBEES with its own range; the cheaper-route "
        "rule; the average of four funds; the NAV of GOLDBEES; costs doubled; 15% margin.",
        "- If the first condition fails with a positive figure, the result is \"not confirmed\", not \"wrong\".",
        "",
        "## 8. After tax (illustration, rates are assumptions)",
        "",
        _md(tax),
        "",
        f"Yearly simulation on {len(yearly)} years in which gold rose a lot, which is why a yearly tax on futures gains "
        "weighs so much against a tax paid once at the end.",
        "",
        "## 9. How much money fits?",
        "",
        _md(cap.rename(columns={"value": "traded_a_day_crore", "oi": "open_interest_crore"}), 3),
        "",
        f"In {int(cap['year'].max())}, MCX's 1 kg contract had about Rs {recent.loc['GOLD', 'oi']:,.0f} crore outstanding "
        f"and Rs {recent.loc['GOLD', 'value']:,.0f} crore traded a day. Rs 10 crore is nothing, Rs 100 crore is easy, and "
        f"Rs 1,000 crore is {1000 / recent.loc['GOLD', 'oi']:.0%} of the outstanding contracts: rolls spread over days, "
        "and the exchange's position limits have to be checked.",
        "",
        "## 10. Silver (description only)",
        "",
        _md(silver),
        "",
        "Under two years of data. The silver curve charges more than the T-bill yield, so the future is the dear way to "
        "own silver.",
        "",
        "## 11. A gold fund: metal or futures? (H-FUND)",
        "",
        "The fund holds metal and swaps it for the future with T-bills only when the future was quoted cheaper the day "
        "before. Percent a year on the money that may switch, against metal at the Indian spot price; every change is "
        "paid at that day's prices. The fund's own expense is not counted.",
        "",
        _md(fund_table(settings), 2),
        "",
        "Clear over the whole period, weak in recent years: from 2021 the gain cannot be told apart from zero.",
        "",
    ]  # fmt: skip
    (out / "carry_dev.md").write_text("\n".join(text), encoding="utf-8", newline="\n")
    allcsv = pd.concat(
        [bench.assign(table="funds"), stress.assign(table="stress"), cuts.assign(table="periods"),
         silver.assign(table="silver"), cost.assign(table="holding_cost", version="always future")]
    )  # fmt: skip
    allcsv.round(3).to_csv(out / "carry_dev.csv", index=False)
    if run_dir is not None:
        for n, t in {
            "summary": allcsv, "decomposition": parts.reset_index(), "power": pw, "windows": win, "holding_cost": cost, "tax": tax,
            "capacity": cap,
        }.items():  # fmt: skip
            t.to_csv(Path(run_dir) / f"{n}.csv", index=False)
    return {
        "always_pct": round(float(a["pct_a_year"]), 2), "always_lo": round(float(a["lo"]), 2),
        "always_hi": round(float(a["hi"]), 2), "rule_pct": round(float(r["pct_a_year"]), 2),
        "structural_pct": round(float(m["structural"]), 2), "holding_cost_pct": round(float(c0["pct_a_year"]), 2),
        "holding_cost_lo": round(float(c0["lo"]), 2), "holding_cost_hi": round(float(c0["hi"]), 2),
        "power_price_2pct": round(float(pass2[main]), 3), "power_holding_cost_2pct": round(float(pass2[COST]), 3),
        "last_date": str(d.index.max().date()),
    }  # fmt: skip
