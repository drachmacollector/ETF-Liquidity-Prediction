"""P22 acceptance: every figure of the final texts comes from the stored tables, the summary has two pages, and every requirement has a
final state. Needs the desk tables (`esw desk`); without them the figure tests are skipped."""

import re
import shutil

import pandas as pd
import pytest

from esw.brief import desk
from esw.config import load_settings
from esw.final import build
from esw.final import ledger as lg
from esw.reporting.wording import has_disclaimer, scan

ST = load_settings()
OUT = ST.path("reports") / "final"
needs_tables = pytest.mark.skipif(
    not (desk.folder(ST) / "meta.json").exists(), reason="desk tables not on this machine"
)
DOCS = ["Summary_2page.html", "Technical_Report.md"]


@pytest.fixture(scope="module")
def led() -> lg.Ledger:
    return lg.build(ST)


@needs_tables
def test_ac_22_2_no_figure_is_typed_by_hand(led):
    texts = build.fill(led, OUT / "pictures")
    build.check(texts)
    assert set(texts) == set(DOCS) and all(len(build.used(t)) > 50 for t in texts.values())


@needs_tables
def test_ac_22_2_the_stored_list_is_up_to_date(led):
    """Printed figures of the stored texts are those of today's tables; only the live log moves on every evening."""
    t = pd.read_csv(OUT / "traceability.csv", dtype=str)
    assert set(t["document"]) == set(DOCS)
    for r in t.itertuples():
        if r.figure in led.figures and not r.figure.startswith("live_"):
            assert led.figures[r.figure].text == r.printed, r.figure
        else:
            assert r.figure in led.figures or r.figure in led.tables, r.figure


@needs_tables
def test_ac_22_2_every_source_exists():
    t = pd.read_csv(OUT / "traceability.csv", dtype=str)
    files = {f for s in t["source"] for f in s.split(" and ")}
    assert not [f for f in files if not (ST.root / f).exists()]


@needs_tables
def test_ac_22_2_the_tests_add_up(led):
    rows = build.tests_table(led)
    assert len(rows) == 16 and sum(r[3] == "**yes**" for r in rows) == led.figures["tests_met"].value


@pytest.mark.parametrize("doc", [*DOCS, "model_card.md", "data_card.md"])
def test_ac_22_3_wording_and_disclaimer(doc):
    t = (OUT / doc).read_text(encoding="utf-8")
    assert not scan(t) and has_disclaimer(t)
    words = re.sub(r"(?s)<(style|script)\b.*?</\1>|<[^>]+>", " ", t)
    assert not re.search(r"\b\d{2}:\d{2}\b(?! ?[AP]M)", words)  # times with AM and PM


def test_ac_22_3_the_summary_has_two_pages():
    assert len(re.findall(rb"/Type\s*/Page\b", (OUT / "Summary_2page.pdf").read_bytes())) == 2


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node and a browser")
def test_t27_5_nothing_of_the_summary_is_cut_off():
    from esw.final import pictures

    room = pictures.spare_mm(ST, OUT / "Summary_2page.html")
    assert len(room) == 2 and min(room) > 0, room


def test_ac_22_3_every_claim_names_source_and_limits():
    t = (OUT / "Technical_Report.md").read_text(encoding="utf-8")
    claims = re.findall(r"^\| (C\d+) \| (.+?) \| (.+?) \| (.+?) \| (.*?) ?\|$", t, re.M)
    assert [c[0] for c in claims] == [f"C{i}" for i in range(1, len(claims) + 1)] and len(claims) >= 15
    assert all("`" in c[3] for c in claims)


def test_ac_22_4_every_requirement_has_a_final_state():
    t = (ST.root / "docs" / "stakeholder" / "Requirements_Traceability.md").read_text(encoding="utf-8")
    final = t.split("## 4.")[1]
    state = dict(re.findall(r"^\| ([RPB]\d{2}) \| \*{0,2}(DELIVERED|CHANGED|NOT DELIVERED|POSTPONED)\b", final, re.M))  # fmt: skip
    want = [f"R{i:02d}" for i in range(1, 19)] + [f"P{i:02d}" for i in range(1, 9)] + [f"B{i:02d}" for i in range(1, 6)]  # fmt: skip
    assert [k for k in want if k not in state] == []
