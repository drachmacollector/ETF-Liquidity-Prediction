"""P17 T17.7: Part B of the pre-registration, and the changes to Part A that P17 needs (D-055, D-056).

`build` fills the texts from the stored configuration files, runs and settings. Without the user's approval only
`config/pre_registration_part_b_draft.md` is written and the frozen file is not touched. With it, `apply` changes the named
rows of Part A, fills Part B, and returns the new SHA-256.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from esw.config import Settings
from esw.evaluation.prereg import sha256, text_sha256
from esw.reporting.wording import DISCLAIMER

CODE = [
    "src/esw/trading/gold_switch.py",
    "src/esw/trading/dear_etf.py",
    "src/esw/trading/buyers.py",
    "src/esw/models/inputs.py",
    "src/esw/models/scorecard.py",
    "src/esw/models/quantile.py",
    "src/esw/models/train.py",
]
ROWS = {
    "H-TRADE": "| H-TRADE | Selling an Indian gold or silver ETF that is dear, and buying the future instead, earns money after costs (rule "
    "in B3) | Average bps per trade after costs, against keeping the ETF; Rs 1 lakh, contract that fits the order; Rs 10 lakh "
    "beside it | Lower end above 0, with at least 20 trades |",
    "H-FUND": "| H-FUND | A gold fund saves money by the daily metal-or-future rule (B2) | % a year on the money that may switch, against "
    "metal at the Indian spot price (month averages, base Dec 2023); costs of B2; range from blocks of three months | Lower end "
    "above 0 |",
    "H-SELECT": "| H-SELECT | The rule of B3 picks better trades than the size of the gap alone | Average bps per trade after costs of "
    "H-TRADE minus that of B-BIG, both with the costs, contracts and interest of B3 | Lower end of the difference above 0 |",
}  # fmt: skip
SIGNAL = (
    "- **How the trade signal was set (P17):** the planned method (a model predicts the gain, the known cost is subtracted) was tried in "
    "244 versions and dropped, because its results fell apart under small changes (F33). The signal is the fixed rule of B3."
)
EXPECT = {
    "- H-FUND:": "- H-FUND: development figure of the new rule 2.2% a year from 2015 (1.3 to 3.2) and 1.5% from 2021 (0.4 to 2.7); careful "
    "figures 1.8% and 1.0%. If the true gain is 2% a year, the held-out months confirm it in about 70 of 100 cases; at 1%, in about 20.",
    "- H-TRADE and H-SIMPLE:": "- H-TRADE: development figure +73 bps at Rs 1 lakh (gold and silver, 71 trades; 21 to 117), only +18 on the 23 "
    "trades from 2021. A true gain of 80 bps would pass in about half of all cases. H-SIMPLE: as before, about 1 of 3 cases at 40 bps.",
}  # fmt: skip


def part_b(settings: Settings, models_run: Path) -> str:
    cfg = settings.path("config") / "model_configs"
    files = "\n".join(
        f"  - `config/model_configs/{p.name}`: `{text_sha256(p)}`" for p in sorted(cfg.glob("*.yaml"))
    )
    code = "\n".join(f"  - `{f}`: `{text_sha256(settings.root / f)}`" for f in CODE)
    v = settings.params_v2
    levels = pd.DataFrame(
        [
            {"market": m, "days ahead": h, "WATCH": v.THR_WATCH[m][h], "HIGH": v.THR_HIGH[m][h]}
            for m in ("IN", "US")
            for h in v.HORIZONS
        ]
    ).to_markdown(index=False)
    return f"""### B1. Forecasts
- **Scorecard for every question.** Signals in groups, points per group, one card for all three horizons, so a longer horizon never gets a lower chance. Trees (LightGBM) were tried for every question and never beat the card by the rule of §8.2; they are reported beside it.
- Development run `{models_run.name}`, report `reports/models/model_dev_report_v2.md`. 1,374 settings were tried.
- Signals, directions and settings per question (SHA-256, LF line ends):
{files}
- Points are not adjusted afterwards: calibration made the forecasts worse on the tuning years.
- **Breakdowns in India:** the best simple method (B3) is shown beside the card, because the card showed no gain on the confirmation years.
- One signal (`x_recent_close`, in the US, import-premium and futures cards) uses the outcomes of earlier gaps, also of the same year, but only once their whole window is over.
- Alert levels:

{levels}

- No forecast is used to pick trades: the chance that a gap closes did not go with the gain of a trade (F38).

### B2. Metal or futures? (H-FUND, `esw.trading.gold_switch`)
- Gap: T-bill interest to expiry minus the price of the MCX gold future over metal, average of 10 days, known the day before. Future: middle of the day's range. Metal: Indian spot price.
- Metal to future above the cost of one change in and one out; back below 0. Main costs: 5 bps half-spread per futures leg, 10 bps per purchase or sale of metal, charges of the cost schedule; exchange margin earns nothing.
- Contract change 5 trading days before expiry; a new position takes the first contract with more than 12 trading days left. Every change in five equal parts on five days.
- Reported beside it: always futures; all cases of `reports/trading/gold_switch_dev.md` section 3; holders of GOLDBEES, SBI and HDFC; silver.

### B3. The ETF you hold is dear (H-TRADE, `esw.trading.dear_etf`)
- Premium positive and at least 200 bps above its usual level; fund trades at least Rs 10 lakh a day (middle value of 20 days); one ETF trade of the order size costs at most 30 bps that day.
- At the next close sell the ETF and buy the near future; back after 20 trading days; one open trade per fund. No early exit.
- Rs 1 lakh: 8 g gold and 1 kg silver contracts, 10 bps half-spread. Rs 10 lakh: 100 g gold and 5 kg silver, 5 bps.
- The money from the sale earns the T-bill yield, except 7% margin. Before tax.
- The other side (buy a cheap ETF, sell the future) is reported, not used.

### B4. Buyers (`esw.trading.buyers`; reported, not tested)
- Cheapest fund: lowest premium plus trading cost there and back, among funds that trade at least Rs 10 lakh a day, against GOLDBEES, held 20, 60 and 250 days.
- Waiting 5 and 20 days when a fund is 100, 200 or 300 bps dear, measured against gold in India.

### B5. Refits
- Held-out years: the cards are refitted at the start of each calendar year on all earlier rows of the market (A3), with the same signals, directions and settings. Groups and points come from the refit; alert levels stay fixed. The rules of B2 to B4 have nothing to refit.
- Daily use (P21): cards refitted once a year in January.

### B6. Code at the freeze (SHA-256, LF line ends)
{code}

### B7. How much was tried
- Money rules: about 3,400 combinations of settings, prices and costs (`reports/models/trials_money.csv`). Forecasts: 1,374 (`reports/models/trials_forecasts.csv`). The confirmation years were visible while we worked. Development figures are therefore flattering; the held-out years decide."""


def amend_part_a(text: str) -> str:
    """Part A with the rows and lines changed by P17; raises if one of them is not found exactly once."""

    def swap(t: str, pattern: str, new: str) -> str:
        out, n = re.subn(pattern, lambda _: new, t, flags=re.M)
        if n != 1:
            raise ValueError(f"{n} matches for {pattern}")
        return out

    for k, row in ROWS.items():
        text = swap(text, rf"^\| {k} \|.*$", row)
    text = swap(text, r"^- \*\*How P17 sets the trade signal:\*\*.*$", SIGNAL)
    for k, line in EXPECT.items():
        text = swap(text, rf"^{re.escape(k)}.*$", line)
    text = swap(text, r"^- Trades of Indian funds against the future on the development years, bps per trade:$",
                "- Trades of Indian funds against the future on the development years, bps per trade (1 kg contract, no interest on the "
                "sale money, so not directly comparable with B3):")  # fmt: skip
    return swap(
        text, r"^\*\*Part A hash \(D-P16-PREREG-A\):\*\*.*$",
        "**Part A** was frozen in P16 (D-P16-PREREG-A) and changed in P17 before any held-out year was opened: H-TRADE, H-FUND, H-SELECT, the "
        "trade signal in A4 and their expectations (D-055, D-056).",
    )  # fmt: skip


def frozen_text(settings: Settings, models_run: Path, approval: str) -> str:
    text = amend_part_a((settings.path("config") / "pre_registration.md").read_text(encoding="utf-8"))
    head, rest = text.split("## Part B: Frozen model specification (P17)\n\n⟨P17⟩\n", 1)
    rest = rest.replace(
        "**Part A+B hash (D-P17-PREREG-B):** ⟨P17⟩",
        f"### B8. Approval\n- User approval of Part B and of the changes to Part A: {approval}\n\n"
        "**Part A+B hash (D-P17-PREREG-B):** recorded in `records/DECISIONS.md`.",
    )
    return f"{head}## Part B: Frozen model specification (P17)\n\n{part_b(settings, models_run)}\n{rest}"


def build(settings: Settings, models_run: Path, approval: str = "") -> tuple[Path, str]:
    """Draft (no approval) or the frozen file; returns path and SHA-256."""
    cfg = settings.path("config")
    if approval:
        out = cfg / "pre_registration.md"
        text = frozen_text(settings, models_run, approval)
    else:
        out = cfg / "pre_registration_part_b_draft.md"
        changes = "\n".join([*ROWS.values()])
        text = (
            f"# DRAFT: Part B and the changes to Part A (waiting for the user's approval)\n\n*{DISCLAIMER}*\n\n"
            "## Changes to Part A\n\n| ID | Claim | Measured on the held-out years | Pass |\n|---|---|---|---|\n"
            f"{changes}\n\n{SIGNAL}\n"
            + "\n".join(EXPECT.values())
            + f"\n\n## Part B\n\n{part_b(settings, models_run)}\n"
        )
    out.write_text(text, encoding="utf-8", newline="\n")
    return out, sha256(out)
