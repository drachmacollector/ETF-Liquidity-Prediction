"""P16 T16.6: writes Part A v2 of `config/pre_registration.md` from the recorded artefacts (settings, universe, counts,
development baseline run, gold study) and computes its SHA-256. Part A v1 (P11) is archived in `config/archive/` (D-031);
its generator is in git history.

All tables are read from the run folder and the settings. The expectations below the pass marks quote
`reports/trading/carry_dev.md` and the power check in `records/walkthroughs/P16_walkthrough.md`. Part B (P17) and the appendix (P18) stay placeholders.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

from esw.config import Settings
from esw.evaluation import splits
from esw.evaluation.tasks import TIER

PINNED = [
    "cost_schedule.csv",
    "spread_evidence.csv",
    "expiry_calendar.csv",
    "instruments_us.csv",
    "instruments_in.csv",
]
QUESTIONS = [
    ("rev", 5, "IN", "core"), ("rev", 1, "IN", "core"), ("rev", 3, "IN", "core"), ("rev", 5, "IN", "other"),
    ("rev", 5, "US", "core"), ("rev", 1, "US", "core"), ("rev", 5, "US", "other"), ("y", 5, "IN", "all"),
    ("y", 5, "US", "all"), ("lp_rev", 5, "IN", "metals"), ("bas_rev", 1, "IN", "mcx"), ("bas_rev", 1, "US", "comex"),
    ("dprem_e", 5, "IN", "core"), ("dprem_e", 5, "US", "core"),
]  # fmt: skip


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha256(path: Path) -> str:
    """Hash with LF line ends, so that it does not depend on the operating system."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _universe(settings: Settings, market: str) -> str:
    inst = pd.read_parquet(settings.path("curated") / "instrument.parquet")
    inst = inst[inst["include"] & (inst["market"] == market)]
    lines = []
    for g, x in sorted(inst.groupby("group"), key=lambda kv: (TIER[kv[0]] != "core", kv[0])):
        lines.append(f"  - {TIER[g]}: {g} ({len(x)}): {', '.join(sorted(x['ticker'].astype(str)))}")
    return "\n".join(lines)


def _counts(settings: Settings) -> str:
    c = pd.read_csv(settings.path("reports") / "labels" / "event_counts_v2.csv")
    c = c[c["horizon"].eq(5)]
    names = ["premium closes by half", "breakdown starts", "Indian premium (Layer 1) closes by half",
             "futures mispricing closes by half"]  # fmt: skip
    rows = []
    for t in names:
        x = c[c["target"].eq(t)]
        for g, y in x.groupby("group"):
            dev, lock = y[y["split"].str.endswith("dev")], y[y["split"].str.endswith("lockbox")]
            rows.append(
                {"question (5 days)": t, "group": g, "development rows": int(dev["rows"].sum()),
                 "development rate": f"{dev['rate'].iloc[0]:.1%}" if len(dev) else "",
                 "held-out rows": int(lock["rows"].sum())}
            )  # fmt: skip
    return pd.DataFrame(rows).to_markdown(index=False)


def _best(run: Path) -> tuple[str, dict]:
    b = pd.read_csv(run / "best.csv").set_index(["target", "horizon", "market", "pool", "metric"])
    s = pd.read_csv(run / "scores.csv")
    s = s[s["slice"].eq("all")].set_index(["target", "horizon", "market", "pool", "metric", "model"])
    rows, best = [], {}
    for q in QUESTIONS:
        r = {"target": f"{q[0]}_h{q[1]}", "market": q[2], "pool": q[3]}
        for m in ("pr_auc", "roc_auc", "brier", "pinball"):
            if (*q, m) in b.index:
                n = b.loc[(*q, m), "best"]
                v = s.loc[(*q, m, n)]
                best[(*q, m)] = (n, v["value"], v["low"], v["high"])
                r[m] = f"{n} {v['value']:.3f}"
        rows.append(r)
    return pd.DataFrame(rows).fillna("").to_markdown(index=False), best


def _trades(run: Path, settings: Settings) -> tuple[str, pd.DataFrame]:
    v2 = settings.params_v2
    t = pd.read_csv(run / "trades.csv")
    t = t[t["market"].eq("IN") & t["family"].eq("ETF against future") & t["part"].eq("all")]
    t = t[t["hold_max"].eq(v2.HOLD_MAIN) & t["exit_exec_lag"].eq(v2.EXIT_EXEC_LAG)]
    size = {"small_1L": "Rs 1 lakh", "central_10L": "Rs 10 lakh"}
    x = pd.DataFrame(
        {"rule": t["rule"], "order": t["size"].map(size), "trades": t["trades"], "before costs": t["gross_bps"].round(1),
         "after costs": t["net_bps"].round(1), "low": t["low"].round(1), "high": t["high"].round(1)}
    )  # fmt: skip
    return x.to_markdown(index=False), t.set_index(["rule", "size"])


def write_part_a(
    settings: Settings, baseline_run: Path, out: Path, approval: str, draft: bool = False
) -> str:
    """`approval`: how and when the user approved D-039, D-040 and the points of section A9; required for the final text."""
    s, v = settings.params, settings.params_v2
    best_md, best = _best(baseline_run)
    trades_md, _ = _trades(baseline_run, settings)
    rev = best[("rev", 5, "IN", "core", "pr_auc")]
    brk = {m: best[("y", 5, m, "all", "pr_auc")][0] for m in ("IN", "US")}
    ref = settings.path("reference")
    pins = "\n".join(f"  - `reference/{f}`: `{text_sha256(ref / f)}`" for f in PINNED)
    annex = text_sha256(settings.path("config") / "b_rule_annex.md")
    us, ind = splits.MARKET_FOLDS["US"], splits.MARKET_FOLDS["IN"]
    lock_last = pd.Timestamp(s.DATA_CUTOFF).year
    text = f"""# Pre-Registration: ETF Arbitrage-Stress Early Warning System, commodity-first direction

{"> **DRAFT, not frozen. Waiting for the user's approval.**" if draft else "> Part A is frozen. Any later change needs a logged decision and a new hash, and is impossible after sign-off (MI-11)."}
>
> Written in P16 by `esw prereg` (Part A v2; v1 of P11 is archived in `config/archive/`, D-031). Part B follows in P17,
> the explainability appendix in P18, sign-off (MI-11) before any held-out year is opened. Model estimate for internal
> research. Not investment advice.

## Part A: Data, questions, procedures, measures, pass marks (P16)

### A1. Data and universe
- `DATA_CUTOFF`: {s.DATA_CUTOFF}
- Funds, by tier and group (System Specification §5.1). US:
{_universe(settings, "US")}
- India:
{_universe(settings, "IN")}
- Excluded funds and reasons: `reference/instruments_*.csv`, column `exclude_reason`.
- Futures: MCX gold and silver (all contracts from May 2015; before that the nearest contract only: gold from Jul 2013, silver from Jan 2014), COMEX gold and silver (front month), NYMEX oil and gas. **NYMEX is description only:** its spot prices are published about ten days late, so a 1 to 5 day forecast would be over before it could be made.
- Reference files (SHA-256, LF line ends):
{pins}

### A2. Questions
- **Unusual premium** (`E`): |z| at least {v.ELEV_Z:g}, outside the range of the last year, and at least {v.ELEV_MIN_BPS:g} bps from normal (§4.17.1). **Closes** (`rev_h`): at least {v.REV_FRAC:.0%} of the distance to normal is gone within h trading days, h in {v.HORIZONS}. Main horizon: 5 days.
- **Lasting breakdown** (`y_h`): label parameters `ABS_FLOOR_BPS` {s.ABS_FLOOR_BPS}, `K_MULT` {s.K_MULT}, `PERSIST_MIN` {s.PERSIST_MIN}, `GAP_BRIDGE` {s.GAP_BRIDGE}, `BASE_WIN/MIN` {s.BASE_WIN}/{s.BASE_MIN}, `SCALE_WIN/MIN` {s.SCALE_WIN}/{s.SCALE_MIN}, `SCALE_FLOOR_BPS` {s.SCALE_FLOOR_BPS}, `FREEZE_MAX` {s.FREEZE_MAX}, `COOLDOWN` {s.COOLDOWN}. With creation and subscription stops: `y_comp_h`, shown beside it.
- **Indian premium over import cost** (`lp_rev_h`) and **futures mispricing** (`bas_rev_h`): the same rule on those gaps; never across a contract change; the last {v.EXPIRY_EXCL_DAYS} days before expiry are left out; futures pooled by exchange (D-050).
- **Change in bps** (`dprem_h`): 10%, 50% and 90% points.
- **Trades** (§4.19, with the corrections of D-040):
  - Main trade: an Indian gold or silver ETF against the near MCX future. ETF dear: sell ETF, buy future (needs units already held). ETF cheap: buy ETF, sell future.
  - Signal on day t, entry at the close of t+{v.ENTRY_LAG}. Exit **one close after** half the gap has closed, or after {v.HOLD_MAIN} trading days.
  - Only if the premium itself and its distance from normal point to the same side, and the fund trades at least Rs 10 lakh a day (middle value of 20 days). One open trade per fund and side.
  - Profit is measured in traded prices, after taxes, fees, measured ETF trading costs, futures spread, contract changes, margin and funding. Order size Rs 1 lakh (measured costs); Rs 10 lakh is shown beside it (extrapolated costs).
  - Also reported, not tested: shorter holding times {v.HOLD_MAX} and 10 days; pairs of ETFs; futures mispricing; buyers who wait; US funds at the lowest plausible cost.
- **Owning gold through the future** (`esw.trading.carry`): the near MCX gold future, rolled {v.ROLL_DAYS} trading days before expiry, with the cash in 91-day T-bills, against holding a gold ETF. *Holding-cost advantage* of one contract period = T-bill interest on the cash + the ETF's yearly cost (0.8%, assumed) - price step to the next contract - cost of changing contracts (5 bps half-spread and charges per leg). Exchange margin earns nothing.
- Counts at the freeze (held-out years: counts only):

{_counts(settings)}

### A3. Periods and procedure
- US development: test years {us[1][0]} to {us[1][-1]} (tuning to {us[2][-1]}, confirmation after). India development: test years {ind[1][0]} to {ind[1][-1]} (tuning to {ind[2][-1]}, confirmation after).
- **Held out:** US {s.LOCKBOX_START} to {s.DATA_CUTOFF}; India {v.INDIA_LOCKBOX_START} to {s.DATA_CUTOFF}. Opened once, after MI-11, with `--frozen`; yearly refits (US 2020 to {lock_last}, India 2024 to {lock_last}) with frozen settings, each on all earlier rows of the market.
- Until MI-11, models see US rows to {s.DEV_END} and Indian rows to {v.INDIA_DEV_END} only, also when both markets are pooled.
- Training stops {s.EMBARGO} trading days before a test year, and earlier if a row's outcome reaches into the test year. This covers trades held for {v.HOLD_MAIN} days (window {v.ENTRY_LAG + v.HOLD_MAIN} days). Calibration: last 20% of training dates.
- Left out: days on which the fund was confirmed locked at its price band; days without a usable outcome.

### A4. Measures
- Yes or no questions: PR-AUC (main), ROC-AUC, Brier skill against the best simple method, log loss, calibration error and slope. Breakdowns also: share warned, warning time, false alerts.
- Changes: pinball loss and its skill; share of outcomes inside the 10 to 90% range.
- Trades: average bps per trade after costs (main), share won, middle value, total, worst fall, trades per year, result with costs doubled, result before costs.
- Ranges: 95%, {s.BOOT_N} draws of whole calendar months, seed {s.SEED}, the same draws for methods that are compared. For the holding-cost advantage: Student's t (as many degrees of freedom as whole blocks of three contract periods) times the block-bootstrap standard error.
- Alert limits per fund: HIGH at most {s.ALERT_BUDGET_HIGH:g} alert day a quarter, WATCH at most {s.ALERT_BUDGET_WATCH:g} a month. These, and all cost assumptions without a source, are ours: Mirae cannot be asked before the second presentation (MI-14, D-043).
- **How P17 sets the trade signal:** a model predicts the gain before trading costs; the cost known on the signal day is subtracted; a trade is made if at least M bps are left. M is taken from 0, 25, 50, 75, 100: the value with the highest total profit after costs on the tuning years {ind[2][0]} to {ind[2][-1]} among those with at least 30 trades. The confirmation years do not change M.

### A5. Simple methods to beat (development years, run `{baseline_run.name}`)
- B0 average of past years; B1 "alert when the gap is already big"; B2 table by size and age of the gap; B3 small model on 10 signals; B-RULE points for four signals (`config/b_rule_annex.md`, SHA-256 `{annex}`, written before any outcome was computed, D-039); B-PERS no change; B-AR a fixed share of the gap closes.
- Trades: B-ALWAYS every unusual gap; B-BIG gaps of 200 bps or more; B-EDGE expected gain from the size of the gap alone, against the known cost.
- Best per question, fixed here:

{best_md}

- Trades of Indian funds against the future on the development years, bps per trade:

{trades_md}

The 200 bps limit and the {v.HOLD_MAIN} days were chosen on these same years, so B-BIG is not an independent result there.

### A6. Pass marks

**Main tests.** They decide what the project may claim. Each is judged on its 95% range; the range corrected for three tests (98.3%) is shown beside it.

| ID | Claim | Measured on the held-out years | Pass |
|---|---|---|---|
| H-CARRY | The MCX gold future with T-bills is a cheaper way to own gold than a gold ETF | Holding-cost advantage, % a year, all contract periods that start in the Indian held-out years | Lower end above 0 **and** the gain against the traded price of GOLDBEES (month averages, base Dec 2023) above 0 as a point figure |
| H-TRADE | The signals of Part B earn money after costs | Average bps per trade after costs, Indian gold and silver ETFs against the future, Rs 1 lakh, up to {v.HOLD_MAIN} days | Lower end above 0, with at least 20 trades |
| H-REV | The model tells which unusual Indian premiums will close | PR-AUC for `rev_5`, Indian gold and silver, minus that of {rev[0]} (development: {rev[1]:.3f}) | Lower end of the paired difference above 0 |

**Other tests.** Reported with the same care; they support or limit the main claims.

| ID | Claim | Measured on the held-out years | Pass |
|---|---|---|---|
| H-SIMPLE | Trading every Indian gap of 200 bps or more earns money after costs, without a model (B-BIG) | As H-TRADE | Lower end above 0 |
| H-FUND | A gold fund saves money by holding the future with T-bills instead of metal, only when the future is quoted cheaper (`esw.trading.carry.fund_switch`) | % a year on the money that may switch, against metal at the Indian spot price (month averages, base Dec 2023); 5 bps half-spread, 10 bps for each metal purchase or sale; range from blocks of three months | Lower end above 0 |
| H-SELECT | The model picks better trades than the size of the gap alone | Total profit after costs of the Part B signals minus that of B-EDGE, same days and funds | Lower end of the paired difference above 0 |
| H-DPREM | The model forecasts the change of an unusual premium | Pinball skill for `dprem_5`, Indian gold and silver, unusual days, against B-AR (harder than "no change") | Lower end above 0 |
| H-BRK | The model warns of lasting breakdowns better than the best simple method | PR-AUC for `y_5` minus that of {brk["IN"]} (India) and {brk["US"]} (US); share warned at the HIGH limit shown beside it | Lower end above 0, per market |
| H-WHERE | Premiums of commodity ETFs are more predictable than those of other Indian ETFs | ROC-AUC for `rev_5`, India: gold and silver minus all other funds. ROC-AUC because it does not depend on how often gaps close | Lower end above 0 |
| H-L1 | The premium of Indian metal over import cost is predictable | ROC-AUC for `lp_rev_5` | Lower end above 0.50 |
| H-BASIS | A futures mispricing that closes the next day can be told apart | ROC-AUC for `bas_rev_1`, minus that of B0, MCX and COMEX separately | Lower end above 0, and ROC-AUC above 0.50 |
| H-EXPL | Root-cause tags agree with the incident catalogue | Share of agreement against always naming the most common cause | One-sided p below 0.05 |
| H-CASE | Oct 2025 Indian silver, Feb 2026 metals, Apr 2020 oil fund | Description only | none |

**What we expect, stated in advance.**
- H-CARRY: development figure 1.8% a year (0.9 to 2.7), only 0.8% from 2021. If the true gain is 2% a year, the 34 held-out months confirm it in about 57 of 100 cases; at 1%, in about 31. A positive figure with a range that includes 0 means "not confirmed", not "wrong".
- H-FUND: development figure 1.75% a year from 2015 (0.6 to 2.9), but only 0.9% from 2018 and 0.2% from 2021, both with 0 inside the range. We expect a small positive figure that may well not pass.
- H-TRADE and H-SIMPLE: with about 35 to 55 trades the range will be about 55 bps wide on each side. A true gain of 40 bps would pass in about 1 of 3 cases.
- H-REV for US funds is not tested: 99.7% of unusual gaps close within 5 days, so there is nothing to tell apart. US results are reported as description.
- H-WHERE: on development data the simple methods rank other Indian funds *better* (0.79) than gold and silver (0.65). We expect this claim to fail.
- H-L1 and H-BASIS: the simple methods found next to nothing on development data. The one exception, 0.63 for MCX, only says that silver gaps close faster than gold ones, which B0 already knows.

### A7. Also reported, whatever the outcome
- Without March 2020 (US); without Oct 2025 and Feb 2026 (India); before and after the NAV change of 1 Apr 2026 and the price-band change of 7 Sep 2026.
- Premium without the clock effect; incidents with suspect timing removed; the 27 label variants; horizons 1 and 3; results by fund group, side, year and size of the fund.
- Trades: Rs 10 lakh; costs doubled; the high cost case; exit as first planned (D-040); only funds costing 10 bps or less; a holder who switches once and pays one sale and one purchase.
- H-CARRY: gain against GOLDBEES with its own range; average of GOLDBEES, HDFC, SBI and Kotak; against the NAV; the rule that picks the cheaper route at each contract change; contract costs doubled; 15 bps half-spread; 15% margin; without the ETF's yearly cost; for H-FUND, always using futures, 25 bps metal cost and 2 and 15 bps half-spread (a gold ETF may hold futures up to 50% of its assets, `reports/trading/futures_route_rules_tax_margin.md`); after tax for a person, a company and a fund; silver.

### A8. What was already seen (D-033)
- Indian values from 2024 on that were looked at before this freeze, never for a modelling choice: silver ETF premiums of 9 to 16 Oct 2025; the MAFANG premium of Apr 2026; the NAV-basis report (Apr 2025 to Nov 2026); locked days of 1 Feb 2026; counts and the 20 largest episodes of the P09 label build; single NAV, SIVR and MCX rows while checking file formats; ETF spreads of Dec 2026; the live monitors from 17 Nov 2026 on (after `DATA_CUTOFF`); margin rules and temporary margins of 2025 and 2026. Results for Oct 2025 silver and Feb 2026 metals are therefore description, not evidence.
- The work was done by an AI model whose training includes public news about these years. It cannot be shown that this had no influence. The live record kept since Nov 2026 has no such weakness and will carry more weight as it grows.
- The incident catalogue's causes were labelled and reviewed by AI at the user's request (D-036), which weakens H-EXPL.
- Choices made after seeing development results: the {v.HOLD_MAIN}-day holding time, the Rs 1 lakh order, the 200 bps limit, the holding-cost measure, and dropping US trades and pairs of ETFs. Only the held-out years can confirm them.
- The {v.HOLD_MAIN} days were chosen by the user knowing that B-EDGE earned more in total at 10 days (+31 bps on 152 trades) and more per trade at 5 days (+49 bps on 63 trades) than at 20 (+19 bps on 193 trades), while the other rules earned more the longer they held.

### A9. Approval and commitments
- User approval of D-039, D-040, the holding time and order size of the main trade, H-CARRY as a main test, and the wording of H-WHERE and H-BASIS: {approval}
- "Results will be reported whatever they are. No model, signal, target, threshold, trade definition or cost assumption will be changed after a held-out year is opened. Any analysis not listed here is reported as exploratory."

**Part A hash (D-P16-PREREG-A):** recorded in `records/DECISIONS.md`; a file cannot hold its own hash.

## Part B: Frozen model specification (P17)

⟨P17⟩

**Part A+B hash (D-P17-PREREG-B):** ⟨P17⟩

## Appendix: Explainability rules (P18)

⟨P18⟩

**Final hash (D-P18-PREREG-EXPL):** ⟨P18⟩

## Sign-off (MI-11)

- User: ⟨name⟩, ⟨date⟩: "I have read this pre-registration (hash ⟨first 12 characters⟩) and authorise opening the US and India lockboxes."
"""
    if out.exists() and "### B1." in out.read_text(encoding="utf-8"):
        raise ValueError(
            f"{out.name} already holds the frozen Part B (D-P17-PREREG-B); it is not overwritten"
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    return sha256(out)
