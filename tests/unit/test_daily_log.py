"""The unattended daily run: reads the result, tells it in plain words, and commits only the log."""

import ctypes
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("daily_log", Path("scripts/daily_log.py"))
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)

HEAD = "asof_date,market,monitor,id,name,direction,text\n"


def _git(root, *a):
    return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repo(tmp_path):
    root, far = tmp_path / "work", tmp_path / "far.git"
    (root / "outputs/forward_log").mkdir(parents=True)
    (root / "runs/x_monitors").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(far)], check=True)
    _git(root, "init", "-q", "-b", "main")
    for k, v in (("user.name", "t"), ("user.email", "t@example.com"), ("commit.gpgsign", "false")):
        _git(root, "config", k, v)
    _git(root, "remote", "add", "origin", str(far))
    (root / dl.LOG).write_text(HEAD, encoding="utf-8")
    (root / "work.py").write_text("a = 1\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "start")
    _git(root, "push", "-q", "origin", "main")
    return root


def test_only_the_log_is_committed_and_pushed(repo):
    (repo / dl.LOG).write_text(HEAD + "2026-12-24,IN,run_summary,IN:ALL,All,,x\n", encoding="utf-8")
    (repo / "runs/x_monitors/README.md").write_text("run", encoding="utf-8")
    (repo / "work.py").write_text("a = 2\n", encoding="utf-8")
    _git(repo, "add", "work.py")  # somebody is in the middle of other work
    assert dl.save("2026-12-24", repo) == ""
    files = _git(repo, "show", "--name-only", "--format=%s", "origin/main").split("\n")
    assert files[0] == "Forward log: 2026-12-24"
    assert set(files[2:]) - {""} == {"outputs/forward_log/monitors.csv", "runs/x_monitors/README.md"}
    assert "work.py" in _git(repo, "diff", "--cached", "--name-only")  # still waiting, untouched


def test_nothing_is_saved_on_another_branch(repo):
    _git(repo, "checkout", "-qb", "other")
    (repo / dl.LOG).write_text(HEAD + "x\n", encoding="utf-8")
    assert "not on branch main" in dl.save("2026-12-24", repo)
    assert _git(repo, "log", "--oneline").count("\n") == 1


def test_a_failed_push_is_reported(repo):
    _git(repo, "remote", "set-url", "origin", str(repo / "nowhere"))
    (repo / dl.LOG).write_text(HEAD + "x\n", encoding="utf-8")
    assert "push" in dl.save("2026-12-24", repo)


def test_result_and_summary(repo):
    assert dl.result_of("noise\n{'failed': {}, 'lines_written': 3}\n")["lines_written"] == 3
    assert dl.result_of("no result") == {}
    rows = ["2026-12-24,IN,market_alarm,gold,G,calm,x", "2026-12-24,IN,market_alarm,silver,S,calm,x", "2026-12-24,IN,market_alarm,silver,S,PRESSURE,x",
            "2026-12-24,IN,premium_call,a,SILVERAG,dear,x", "2026-12-24,IN,premium_call,b,TATSILV,dear,Withdrawn: x", "2026-12-23,IN,premium_call,c,OLD,dear,x"]  # fmt: skip
    (repo / dl.LOG).write_text(HEAD + "\n".join(rows) + "\n", encoding="utf-8")
    assert dl.summary(*dl.last_day(repo)) == "2026-12-24: gold calm, silver PRESSURE. Dear funds: SILVERAG."


@pytest.mark.parametrize("late,word", [("False", "ON TIME"), ("True", "LATE")])
def test_status_for_the_phone(repo, late, word):
    head = "asof_date,market,monitor,id,name,direction,text,logged_at_utc,backfilled\n"
    rows = [
        f"2026-12-24,IN,market_alarm,{m},M,calm,x,2026-12-24T18:03:00Z,{late}" for m in ("gold", "silver")
    ]
    (repo / dl.LOG).write_text(head + "\n".join([*rows, "2026-12-23,US,run_summary,US:ALL,A,,x,,False"]) + "\n", encoding="utf-8")  # fmt: skip
    text = dl.write_latest(repo).read_text(encoding="utf-8")
    assert "last Indian day 2026-12-24" in text and "Written 24 Dec 2026, 11:33 PM India time" in text
    assert (
        word in text
        and "gold calm, silver calm" in text
        and "Last US day: 2026-12-23" in text
        and dl.DISCLAIMER in text
    )


def test_status_says_when_the_signals_are_missing(repo):
    (repo / dl.LOG).write_text(HEAD + "2026-12-24,IN,run_summary,IN:ALL,A,,x\n2026-12-23,US,run_summary,US:ALL,A,,x\n", encoding="utf-8")  # fmt: skip
    assert "MISSING" in dl.write_latest(repo).read_text(encoding="utf-8")


def test_the_brief_is_committed_apart_from_the_log(repo, monkeypatch):
    real = dl.call

    def fake(args, root=repo, timeout=900, env=None):
        if args[0] == "git":
            return real(args, root, timeout, env)
        p = root / "outputs" / "briefs"
        p.mkdir(parents=True, exist_ok=True)
        (p / "brief_IN_2026-12-23.md").write_text("old\n", encoding="utf-8")
        (p / "brief_IN_2026-12-24.md").write_text("new\n", encoding="utf-8")
        return dl.subprocess.CompletedProcess(args, 0, "", "")

    monkeypatch.setattr(dl, "call", fake)
    assert dl.make_brief(repo) == ""
    assert (repo / dl.BRIEF).read_text(encoding="utf-8") == "new\n"
    log = real(["git", "log", "-1", "--name-only", "--format=%s"], repo).stdout.split("\n")
    assert log[0] == "Daily brief: 2026-12-24" and "outputs/forward_log/brief.md" in log
    assert not any("monitors.csv" in x for x in log)


def test_a_failing_brief_is_a_problem_not_a_crash(repo, monkeypatch):
    monkeypatch.setattr(dl, "call", lambda a, *k, **q: dl.subprocess.CompletedProcess(a, 1, "", "boom"))
    assert "not made" in dl.make_brief(repo)
    assert not (repo / dl.BRIEF).exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_the_laptop_stays_awake_during_the_run():
    """After a timed wake-up Windows would go back to sleep after two minutes; a run takes about five."""
    state = ctypes.windll.kernel32.SetThreadExecutionState
    assert dl.keep_awake()
    assert (
        state(0x80000000) & 0x00000001
    )  # returns the state before: "system required" was set; now it is cleared
    assert not state(0x80000000) & 0x00000001


def test_the_scorecard_over_all_logs_is_saved_only_when_it_changed(repo, monkeypatch):
    real, out = dl.call, {"text": ""}

    def fake(args, root=repo, timeout=900, env=None):
        return real(args, root, timeout, env) if args[0] == "git" else dl.subprocess.CompletedProcess(args, 0, out["text"], "")  # fmt: skip

    monkeypatch.setattr(dl, "call", fake)
    p = repo / dl.SAVED_ALL[0]
    p.parent.mkdir(parents=True)
    p.write_text("one\n", encoding="utf-8")
    out["text"] = "{'day': '2026-12-24', 'changed': False, 'problems': []}\n"
    assert dl.all_logs(repo) == "" and "all_logs.md" not in _git(repo, "log", "--name-only")
    out["text"] = "{'day': '2026-12-24', 'changed': True, 'problems': []}\n"
    assert dl.all_logs(repo) == "" and "All logs: 2026-12-24" in _git(repo, "log", "--name-only")
    monkeypatch.setattr(dl, "call", lambda a, *k, **q: dl.subprocess.CompletedProcess(a, 1, "", "boom"))
    assert "not made" in dl.all_logs(repo)
