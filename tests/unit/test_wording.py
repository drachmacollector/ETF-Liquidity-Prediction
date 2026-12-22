"""Spec §4.21: disclaimer and banned wording."""

import pytest

from esw.reporting import wording as w


def test_disclaimer_text():
    assert w.DISCLAIMER == "Model estimate for internal research. Not investment advice."
    assert w.has_disclaimer("<p>Model estimate for internal\n research. Not investment&nbsp;advice.</p>")
    assert not w.has_disclaimer("Not investment advice.")


@pytest.mark.parametrize(
    "text,rule",
    [
        ("Returns are Guaranteed.", "guaranteed"),
        ("a risk-free trade", "risk-free"),
        ("a risk free trade", "risk-free"),
        ("a risk&#8209;free trade", "risk-free"),
        ("<b>risk</b>-free", "risk-free"),
        ("an assured gain", "assured"),
        ("SURE\nPROFIT", "sure profit"),
        ("this will earn 25 bps", "return promise"),
        ("we promise high returns", "return promise"),
    ],
)
def test_banned_expressions_found(text, rule):
    assert rule in {h.rule for h in w.scan(text)}


@pytest.mark.parametrize(
    "text",
    [
        "Premium rich: sell/hedge candidate",
        "The premium will return to its usual level in 3 of 5 past cases.",
        "We measure the exposure; they were reassured.",
        "Futures rich vs fair value: carry candidate",
        w.DISCLAIMER,
    ],
)
def test_allowed_wording(text):
    assert w.scan(text) == []


def test_directional_text_needs_candidate():
    assert not w.directional_without_candidate("Discount cheap: buy candidate")
    assert w.directional_without_candidate("Discount cheap: buy now")
    assert not w.directional_without_candidate("Risk of a persistent dislocation within 5 days")


def test_assert_output_ok(tmp_path):
    w.assert_output_ok(f"Premium rich: sell/hedge candidate. {w.DISCLAIMER}")
    with pytest.raises(ValueError, match="disclaimer"):
        w.assert_output_ok("Premium rich: sell/hedge candidate.")
    with pytest.raises(ValueError, match="banned"):
        w.assert_output_ok(f"Assured. {w.DISCLAIMER}")
    good, bad = tmp_path / "a.md", tmp_path / "b.md"
    good.write_text("fine", encoding="utf-8")
    bad.write_text("guaranteed", encoding="utf-8")
    assert list(w.scan_files([good, bad])) == [bad]
