"""P09/P10: esw.features must never import esw.labels and vice versa; labels must not reuse pricing code."""

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src" / "esw"


def _imports(pkg: str) -> set[str]:
    out = set()
    for p in (SRC / pkg).rglob("*.py"):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                out |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module:
                out.add(n.module)
    return out


def test_features_do_not_import_labels():
    assert not any(m.startswith("esw.labels") for m in _imports("features"))


def test_labels_do_not_import_features_or_pricing():
    imp = _imports("labels")
    assert not any(m.startswith(("esw.features", "esw.pricing")) for m in imp)
