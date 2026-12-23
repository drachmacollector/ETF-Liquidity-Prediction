"""P18 T18.5: the appendix "Explainability rules" of the pre-registration, the terms of H-SIMPLE (OQ-40), and the opening of
the Indian held-out years in two parts (D-054).

Without the user's approval only a draft is written and the frozen file is not touched.
"""

from __future__ import annotations

import re
from pathlib import Path

from esw.config import Settings
from esw.evaluation.prereg import sha256, text_sha256
from esw.explain import analogues, forecasts, points, tags
from esw.reporting.wording import DISCLAIMER

CODE = [f"src/esw/explain/{n}" for n in ("templates.yaml", "reasons.py", "tags.py", "analogues.py", "points.py", "forecasts.py",
                                         "money.py", "narratives.py", "validate.py", "build.py")]  # fmt: skip
PART_1_END = "2025-06-30"
SIMPLE = (
    "| H-SIMPLE | Trading every Indian gap of 200 bps or more earns money after costs, without a model (B-BIG) | Both sides, on the terms of "
    "B3: same contracts, costs, interest, dates and 20 trading days, but no limit on the cost of the trade; Rs 1 lakh. The terms of P16 (1 kg "
    "contract, no interest, exit when half the gap has closed) are shown beside it | Lower end above 0 |"
)
EXPECT = (
    "H-SIMPLE: on the terms of B3 the development figure is +18 bps at Rs 1 lakh (-51 to 74, 157 trades) and 0 at Rs 10 lakh; on those of "
    "P16 it was +43 (10 to 75). We expect it to fail. H-SELECT uses the same B-BIG trades."
)
COMMITMENT = (
    "- With the opening in two parts (A3) this commitment stands for every rule, model and level frozen here. A new rule written after part 1 is "
    "an addition: it has its own name, is judged on part 2 only, and replaces no verdict."
)
OPENING_ONCE = "- **Opening (P18):** the US and the Indian held-out years are opened once, together."
OPENING_TWO = (
    f"- **Opening (P18):** the US years are opened once. The Indian years are opened in two parts: 2024-01-01 to {PART_1_END} first, the rest "
    "later, only after the user's written go-ahead. The verdict on every test uses all held-out months and the rules frozen here, whatever part "
    "1 shows. A rule changed after part 1 is a new rule: it is written down before part 2 is opened, judged on part 2 alone and shown "
    "beside the frozen one, never in its place."
)


def appendix(settings: Settings) -> str:
    code = "\n".join(f"  - `{f}`: `{text_sha256(settings.root / f)}`" for f in CODE)
    causes = "\n".join(f"  - {k}: {', '.join(f'`{i}`' for i in v)}" for k, v in tags.EVIDENCE.items())
    return f"""### E1. Reasons, records, cases
- Every signal shows: signal, up to three reasons, its record, the closest past case, the main risk. All sentences come from `templates.yaml`.
- Forecast cards: signals with the most points, one per group of signals; below {0.5} points only the first is shown.
- Records and past cases use only forecasts, trades and contracts that had ended before the day. Below {forecasts.MIN_CASES} forecasts or 5 trades or contracts, no figure.
- Closest past day of a gap: smallest sum of differences in points, same side, at least {points.GAP_DAYS} trading days back; also how many of the {points.NEAREST} closest closed.

### E2. Cause tags
- Not the points of the card, as first planned: the cards hold no signal for blocked units, and that rule agreed with 0 of 10 development incidents.
- Rarity of a cause: share of all earlier fund-days of the market (before 1 January of the year) on which its indicator was at least as high, times the number of its indicators. A documented stop of new units or unplanned market closing counts as {tags.FACT}. Tag: the rarest cause if at most {tags.LIMIT}, else none; second cause by the same limit.
- Indicators, chosen by reasoning before the comparison with the incident list:
{causes}

### E3. Closest incident
- Signature: strength of the evidence per cause, average of the last {analogues.DAYS} trading days; for an incident, its funds in its first {analogues.DAYS} trading days. Cosine distance, +{analogues.OTHER_SIDE} for the other side, +{analogues.OTHER_KIND} for another kind of fund. Only incidents the public knew before the day. Above {forecasts.LOOSE}: "not really similar".

### E4. H-EXPL on the held-out years
- Incidents: all in `reference/incidents.csv` marked for checking that began in the held-out years and whose funds have data (11 in the list). Listed cause against the tag over the first {analogues.DAYS} trading days, all its funds together.
- Mark to beat: always naming the most common listed cause among these same incidents (3 of 11). To pass, 7 of 11 must agree.
- Development: 5 of 10, against 4 of 10; not better than luck. **We expect H-EXPL to fail.** The tags are shown as a hint.
- Reported beside it: the 5 days before the incident, the first or second cause, the points rule, the largest-swing rule.

### E5. Code at the freeze (SHA-256, LF line ends)
{code}"""


def _swap(text: str, pattern: str, new) -> str:
    out, n = re.subn(pattern, new, text, flags=re.M)
    if n != 1:
        raise ValueError(f"{n} matches for {pattern}")
    return out


def frozen_text(settings: Settings, two_parts: bool, approval: str) -> str:
    text = (settings.path("config") / "pre_registration.md").read_text(encoding="utf-8")
    if "### E1." in text:
        raise ValueError("the appendix is already frozen")
    text = _swap(text, r"^\| H-SIMPLE \|.*$", lambda _: SIMPLE)
    text = _swap(text, r"H-SIMPLE: as before, about 1 of 3 cases at 40 bps\.$", lambda _: EXPECT)
    opening = OPENING_TWO if two_parts else OPENING_ONCE
    text = _swap(text, r"^(- Until MI-11, models see .*)$", lambda m: f"{opening}\n{m.group(1)}")
    if two_parts:
        text = _swap(
            text,
            r'^(- "Results will be reported whatever they are\..*)$',
            lambda m: f"{m.group(1)}\n{COMMITMENT}",
        )
        text = _swap(
            text,
            r" Opened once, after MI-11, with `--frozen`;",
            lambda _: " Opened after MI-11, with `--frozen`, as set below;",
        )
    text = _swap(text, r"^## Appendix: Explainability rules \(P18\)\n\n⟨P18⟩$",
                 lambda _: f"## Appendix: Explainability rules (P18)\n\n{appendix(settings)}")  # fmt: skip
    return _swap(
        text, r"^\*\*Final hash \(D-P18-PREREG-EXPL\):\*\* ⟨P18⟩$",
        lambda _: f"### E6. Approval\n- User approval of this appendix, of the terms of H-SIMPLE and of the opening: {approval}\n\n"
        "**Final hash (D-P18-PREREG-EXPL):** recorded in `records/DECISIONS.md`.",
    )  # fmt: skip


def build(settings: Settings, two_parts: bool = True, approval: str = "") -> tuple[Path, str]:
    """Draft (no approval) or the frozen file; returns path and SHA-256."""
    cfg = settings.path("config")
    if approval:
        out, text = cfg / "pre_registration.md", frozen_text(settings, two_parts, approval)
    else:
        out = cfg / "pre_registration_appendix_draft.md"
        text = (
            f"# DRAFT: appendix P18 and two changes to Part A (waiting for the user's approval)\n\n*{DISCLAIMER}*\n\n## Changes to Part A\n\n"
            f"| ID | Claim | Measured on the held-out years | Pass |\n|---|---|---|---|\n{SIMPLE}\n\nExpectation, replaces the old line on H-SIMPLE: {EXPECT}\n\n"
            f"Opening, proposed (A3, and a line in A9):\n\n{OPENING_TWO}\n{COMMITMENT}\n\nOpening, if the user prefers one step:\n\n{OPENING_ONCE}\n\n"
            f"## Appendix: Explainability rules (P18)\n\n{appendix(settings)}\n"
        )
    out.write_text(text, encoding="utf-8", newline="\n")
    return out, sha256(out)
