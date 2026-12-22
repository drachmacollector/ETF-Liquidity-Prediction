"""P09/P10/P14: esw.features must never import esw.labels or the trade outcomes (esw.trading), and vice versa;
labels must not reuse pricing code. The packages features read from must not import outcomes either."""

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "esw"


def _imports(pkg: str) -> set[str]:
    out = set()
    for p in (SRC / pkg).rglob("*.py"):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                out |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                base = n.module or ""
                if n.level:  # relative import: resolve against the file's package
                    parts = ["esw", *p.relative_to(SRC).parts[:-1]]
                    base = ".".join([*parts[: len(parts) - n.level + 1], *([base] if base else [])])
                out |= {base} | {f"{base}.{a.name}" for a in n.names}  # `from esw import labels`
    return out


def test_features_do_not_import_labels():
    assert not any(m.startswith("esw.labels") for m in _imports("features"))


@pytest.mark.parametrize("pkg", ["features", "pricing", "waterfall", "basis"])  # the last two arrive in P13
def test_inputs_of_features_do_not_import_outcomes(pkg):
    assert not any(m.startswith(("esw.labels", "esw.trading", "esw.evaluation")) for m in _imports(pkg))


def test_guard_sees_every_import_form(tmp_path, monkeypatch):
    (tmp_path / "features").mkdir()
    monkeypatch.setitem(globals(), "SRC", tmp_path)
    for text in ("import esw.trading.trades", "from esw import trading", "from ..trading import trades"):
        (tmp_path / "features" / "x.py").write_text(text, encoding="utf-8")
        assert any(m.startswith("esw.trading") for m in _imports("features")), text


def test_labels_do_not_import_features_or_pricing():
    imp = _imports("labels")
    assert not any(m.startswith(("esw.features", "esw.pricing")) for m in imp)


def test_trading_does_not_import_features():
    assert not any(m.startswith("esw.features") for m in _imports("trading"))
