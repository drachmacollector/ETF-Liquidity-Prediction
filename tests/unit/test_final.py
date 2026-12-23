"""P22: the check that no figure is typed by hand, and the small helpers of the final documents."""

import pandas as pd
import pytest

from esw.final import build
from esw.final import ledger as lg


def marked(name: str, text: str) -> str:
    return f"{build.A}{name}{build.B}{text}{build.C}"


def test_a_typed_number_is_found():
    assert build.untraced("94% of all calls came down")
    assert build.untraced("<p>Rs 2,900 crore</p>") and build.untraced('<img alt="5.4% dearer">')
    assert not build.untraced(f"{marked('right_five', '94%')} of all calls came down")


@pytest.mark.parametrize("text", [
    "from 1 to 15 October 2025", "on 10, 13 and 14 October 2025", "2014 to 2023", "at 8:00 AM", "on Rs 1 lakh", "1, 3 and 5 days", "## 6.2 The alarm",
    "run `20261223-122552_value`", "D-072", "the 15th", "<svg><text>12</text></svg>", "page 1 of 2", "`a/b_1.csv` 12:30 PM",
])  # fmt: skip
def test_dates_names_and_units_are_allowed(text):
    assert not build.untraced(text)


def test_marks_may_be_nested_and_leave_no_trace():
    t = f"a {marked('table', 'x ' + marked('one', '7') + ' 8')} b"
    assert not build.untraced(t) and build.used(t) == ["table", "one"]
    assert build.clean(t) == "a x 7 8 b"


def test_figures_are_unique_and_need_a_value():
    led = lg.Ledger()
    led.add("a", 1.0, "1", "f.csv", "row 1")
    with pytest.raises(ValueError, match="twice"):
        led.add("a", 2.0, "2", "f.csv", "row 1")
    with pytest.raises(ValueError, match="no value"):
        led.add("b", float("nan"), "", "f.csv", "row 1")


def test_numbers_are_printed_plainly():
    assert (lg.gain(989.24), lg.gain(-340.7), lg.gain(4.8)) == ("+Rs 990", "-Rs 340", "+Rs 0")
    assert (lg.signed(-0.04), lg.signed(0.88, 1, "%"), lg.pct(-20.91)) == ("0.0", "+0.9%", "20.9%")


def test_traceability_names_every_place():
    led = lg.Ledger()
    led.add("a", 0.943, "94%", "f.csv", "row 1", "note")
    led.table("t", pd.DataFrame(), "g.csv")
    text = f"# One\n{marked('a', '94%')}\n## Two\n{marked('a', '94%')} {marked('t', '| 1 |')}\n"
    x = build.traceability(led, {"r.md": text}).set_index("figure")
    assert (
        x.at["a", "where"] == "One | Two" and x.at["a", "exact"] == "0.943" and x.at["t", "source"] == "g.csv"
    )
