"""The daily runs on GitHub's computers (P28): what is packed, where the message goes, how a run with a problem ends."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import cloud_store as cs  # noqa: E402
import daily_log as dl  # noqa: E402


def _tree(root: Path) -> None:
    for name in cs.PARTS["live"]:
        (root / name).mkdir(parents=True)
        (root / name / "a.txt").write_text(name, encoding="utf-8")


def test_pack_and_unpack_give_the_same_files(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    _tree(a)
    b.mkdir()
    assert cs.pack("live", tmp_path / "live.tar.gz", a) == len(cs.PARTS["live"])
    cs.unpack(tmp_path / "live.tar.gz", b)
    assert all((b / n / "a.txt").read_text(encoding="utf-8") == n for n in cs.PARTS["live"])


def test_half_a_store_is_never_packed(tmp_path):
    _tree(tmp_path)
    (tmp_path / "data/desk/a.txt").unlink()
    with pytest.raises(FileNotFoundError):
        cs.pack("live", tmp_path / "x.tar.gz", tmp_path)
    assert not (tmp_path / "x.tar.gz").exists()


def test_keys_and_stakeholder_files_are_refused(tmp_path):
    _tree(tmp_path)
    (tmp_path / "data/desk/.env").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        cs.pack("live", tmp_path / "x.tar.gz", tmp_path)


def test_old_files_go_only_after_the_new_one_arrived(tmp_path, monkeypatch):
    calls, there = [], [f"live-2026010{i}T000000Z.tar.gz" for i in range(1, 6)]
    monkeypatch.setattr(cs, "pack", lambda part, f: f.write_bytes(b"x"))
    monkeypatch.setattr(cs, "_gh", lambda *a: calls.append(a) or "")
    monkeypatch.setattr(cs, "names", lambda r: there)
    with pytest.raises(RuntimeError):
        cs.put(tmp_path)
    assert not [c for c in calls if c[1] == "delete-asset"]


@pytest.mark.parametrize(
    ("missing", "code"),
    [(["metal_or_future 2026-12-28"], 0), (["market_alarm 2026-12-28"], dl.CHECK)],
)
def test_a_problem_ends_the_cloud_run_as_failed(tmp_path, monkeypatch, missing, code):
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setattr(dl, "CLOUD", True)
    monkeypatch.setattr(dl, "note", lambda *a: None)
    monkeypatch.setattr(dl, "wait_for_network", lambda: True)
    monkeypatch.setattr(dl, "monitors", lambda *a: {"lines_written": 0, "failed": {}, "missing": missing})
    monkeypatch.setattr(dl, "last_day", lambda *a: ("2026-12-28", []))
    for f in ("paper_log", "oilgas_log", "screen_log", "all_logs", "make_brief"):
        monkeypatch.setattr(dl, f, lambda *a: "")
    assert dl.main() == code
    assert missing[0] in summary.read_text(encoding="utf-8")
