"""Unattended daily run of the forward log, started by the Windows task "ESW forward log" (see docs/operations/DAILY_LOG.md).

1. `esw monitors --refresh`: newest data, new lines in `outputs/forward_log/monitors.csv`.
2. Between 5:00 and 8:00 AM the last Indian day is checked again, because some NAVs come out after the evening run.
3. If lines were written: commit the log and its run records (nothing else) and push. Only on branch main, never by force.
4. Only then the brief, the dashboard tables and the scorecard are made (`esw daily --no-update`, 20 seconds) and the text
   version of the brief is committed. If that fails, the log is already safe.
5. The paper log of the contra trade (`esw.contra.paper`, D-092) gets the days whose MCX file has come. It can fail without harm.
6. The lines on US oil and gas ETFs (`esw.oilgas.live`, D-094) are added. They can fail without harm.
7. The risk screen with corrected chances (`esw.screen.live`, D-096) gets its lines. They can fail without harm.
8. Last of all, one scorecard over all five logs and the split of the US funds up to yesterday (`esw.brief.together`, P27). They can fail
   without harm.
9. A Windows notification says what happened, also when something failed. Details: `logs/daily_log.txt`.

On GitHub's computers (`ESW_CLOUD=1`, docs/operations/CLOUD_MOVE.md) the message goes into the summary of the run instead, and a run with
a problem ends as failed, so that GitHub sends a mail. `ESW_LOG_BRANCH` names the branch that is written to, normally `main`.
"""

from __future__ import annotations

import ast
import csv
import ctypes
import datetime as dt
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = Path("outputs") / "forward_log" / "monitors.csv"
SAVED = ("outputs/forward_log", "data/manifests/ingest_log.jsonl", "runs/registry.csv")
BRIEF = Path("outputs") / "forward_log" / "brief.md"  # the newest brief as text, readable on the phone
SAVED_BRIEF = ("outputs/forward_log/brief.md", "reports/forward", "runs/registry.csv")
SAVED_PAPER = (
    "outputs/forward_log/contra_paper.csv",
    "reports/forward/contra_paper_scorecard.md",
    "reports/forward/contra_paper_results.csv",
    "data/manifests/ingest_log.jsonl",
)
SAVED_SCREEN = (
    "outputs/forward_log/screen.csv",
    "reports/forward/screen_scorecard.md",
    "reports/forward/screen_results.csv",
)
SAVED_ALL = ("reports/forward/all_logs.md",)
SAVED_OILGAS = (
    "outputs/forward_log/oilgas.csv",
    "reports/forward/oilgas_scorecard.md",
    "reports/forward/oilgas_results.csv",
    "data/manifests/ingest_log.jsonl",
)
DISCLAIMER = "Model estimate for internal research. Not investment advice."
CLOUD = os.environ.get("ESW_CLOUD") == "1"
CHECK = 3  # exit code in the cloud: the logs are written, but somebody should look
BRANCH = os.environ.get("ESW_LOG_BRANCH", "main")
NORMAL = "no line yet for metal_or_future"  # every evening: MCX's file comes in the morning
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
QUIET_GIT = {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}  # never wait for a password window
TOAST = """
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
$x = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent('ToastText02')
$t = $x.GetElementsByTagName('text')
$t.Item(0).AppendChild($x.CreateTextNode($env:ESW_TITLE)) > $null
$t.Item(1).AppendChild($x.CreateTextNode($env:ESW_TEXT)) > $null
$id = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($id).Show([Windows.UI.Notifications.ToastNotification]::new($x))
"""


def call(args: list[str], root: Path = ROOT, timeout: int = 900, env: dict | None = None):
    return subprocess.run(
        args, cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
        creationflags=HIDDEN, env=os.environ | {"PYTHONIOENCODING": "utf-8"} | (env or {}),
    )  # fmt: skip


def note(text: str, root: Path = ROOT) -> None:
    p = root / "logs" / "daily_log.txt"
    p.parent.mkdir(exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now():%Y-%m-%d %I:%M:%S %p} {text}\n")


def keep_awake(on: bool = True) -> bool:
    """Ask Windows not to fall asleep during the run: after a timed wake-up it would do so after two minutes. The screen may go off."""
    if sys.platform != "win32":
        return False
    continuous, system = 0x80000000, 0x00000001
    return bool(ctypes.windll.kernel32.SetThreadExecutionState(continuous | (system if on else 0)))


def wait_for_network(minutes: float = 5) -> bool:
    """After waking up the laptop needs a moment."""
    end = time.monotonic() + 60 * minutes
    while time.monotonic() < end:
        try:
            socket.create_connection(("github.com", 443), timeout=5).close()
            return True
        except OSError:
            time.sleep(10)
    return False


def result_of(output: str) -> dict:
    """`esw monitors` prints its result as a dictionary on the last line."""
    for line in reversed(output.strip().splitlines()):
        if line.startswith("{"):
            return ast.literal_eval(line)
    return {}


def monitors(*options: str) -> dict:
    r = call([sys.executable.replace("pythonw", "python"), "-W", "ignore", "-m", "esw", "monitors", *options])
    if r.returncode:
        note(f"esw monitors {' '.join(options)} failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
        raise RuntimeError("the run failed, see logs/daily_log.txt")
    return result_of(r.stdout)


def last_day(root: Path = ROOT, market: str = "IN") -> tuple[str, list[dict]]:
    """Last logged day of a market and its lines, newest revision of each."""
    with open(root / LOG, encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["market"] == market]
    day = max(r["asof_date"] for r in rows)
    newest = {(r["monitor"], r["id"]): r for r in rows if r["asof_date"] == day}
    return day, [r for r in newest.values() if not r["text"].startswith("Withdrawn")]


def summary(day: str, rows: list[dict]) -> str:
    """One or two sentences for the notification."""
    stage = {r["id"]: r["direction"] for r in rows if r["monitor"] == "market_alarm"}
    dear = sorted(r["name"] for r in rows if r["monitor"] == "premium_call")
    parts = [f"{day}: gold {stage.get('gold', 'missing')}, silver {stage.get('silver', 'missing')}."]
    parts.append("Dear funds: " + ", ".join(dear) + "." if dear else "No dear fund.")
    parts += [f"{r['name']} is 2% dear, candidate instead: {r['direction']}." for r in rows if r["monitor"] == "buy_other_fund"]  # fmt: skip
    return " ".join(parts)


def write_latest(root: Path = ROOT) -> Path:
    """`outputs/forward_log/latest.md`: the last day in five lines, for a look from the phone (docs/operations/PHONE_CHECK.md)."""
    day, rows = last_day(root)
    alarm = [r for r in rows if r["monitor"] == "market_alarm"]
    lines = [f"# Forward log: last Indian day {day}", ""]
    if alarm:
        when = dt.datetime.strptime(max(r["logged_at_utc"] for r in alarm), "%Y-%m-%dT%H:%M:%SZ")
        when += dt.timedelta(hours=5, minutes=30)
        late = any(r["backfilled"] == "True" for r in alarm)
        said = "LATE: after 8:00 AM of the next trading day, no evidence" if late else "ON TIME: before 8:00 AM of the next trading day"  # fmt: skip
        clock = when.strftime("%I:%M %p").lstrip("0")
        lines += [f"- Written {when:%d %b %Y}, {clock} India time. {said}."]
    else:
        lines += ["- The three signals of this day are MISSING."]
    lines += [f"- {summary(day, rows)}", f"- Last US day: {last_day(root, 'US')[0]}", "", DISCLAIMER, ""]
    p = root / LOG.parent / "latest.md"
    p.write_text("\n".join(lines), encoding="utf-8")
    return p


def save(day: str, root: Path = ROOT, what: str = "Forward log", saved=SAVED, runs: str = "monitors") -> str:
    """Commit the log and its run records, nothing else, and push. Returns a problem, or an empty string."""
    git = lambda *a: call(["git", *a], root, 180, QUIET_GIT)  # noqa: E731
    if git("branch", "--show-current").stdout.strip() != BRANCH:
        return f"not saved to GitHub: the project is not on branch {BRANCH}"
    paths = [p for p in saved if (root / p).exists()]
    paths += [f"runs/{p.name}" for p in (root / "runs").glob(f"*_{runs}") if p.is_dir() and any(p.iterdir())]
    git("add", "--", *paths)
    r = git("commit", "-m", f"{what}: {day}", "--", *paths)
    if r.returncode:
        note(f"commit: {r.stdout[-500:]} {r.stderr[-500:]}", root)
        return "commit failed"
    r = git("push", "origin", BRANCH)
    if r.returncode:
        note(f"push: {r.stderr[-500:]}", root)
        return "saved here, but the push to GitHub failed"
    return ""


def make_brief(root: Path = ROOT) -> str:
    """Desk tables, brief and scorecard of the last evening; the text version is committed. Returns a problem or ""."""
    python = sys.executable.replace("pythonw", "python")
    r = call([python, "-W", "ignore", "-m", "esw", "daily", "--no-update"], root, 600)
    if r.returncode:
        note(f"brief failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}", root)
        return "the brief was not made"
    texts = sorted((root / "outputs" / "briefs").glob("brief_IN_*.md"))
    (root / BRIEF).write_text(texts[-1].read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    problem = save(texts[-1].stem[-10:], root, "Daily brief", SAVED_BRIEF, "desk")
    meta = root / "data" / "desk" / "meta.json"
    ask = json.loads(meta.read_text(encoding="utf-8")).get("check", []) if meta.exists() else []
    return "; ".join([x for x in (problem, *ask) if x])


def paper_log(root: Path = ROOT) -> str:
    """The paper log of the contra trade (docs/operations/PAPER_LOG.md). Returns a problem or ""."""
    python = sys.executable.replace("pythonw", "python")
    r = call([python, "-W", "ignore", "-m", "esw.contra.paper"], root, 300)
    if r.returncode:
        note(f"paper log failed:\n{r.stdout[-1000:]}\n{r.stderr[-1500:]}", root)
        return "the paper log was not written"
    res = result_of(r.stdout)
    if not res.get("written"):
        return ""
    note(
        f"Paper log | {res['written']} lines for {', '.join(res['days'])}, {res['paper_trades']} paper trades.",
        root,
    )
    return save(res["days"][-1], root, "Paper log", SAVED_PAPER, "none")


def oilgas_log(root: Path = ROOT) -> str:
    """How far US oil and gas ETFs are expected to fall behind (docs/operations/OILGAS_LOG.md). Returns a problem or ""."""
    python = sys.executable.replace("pythonw", "python")
    r = call([python, "-W", "ignore", "-m", "esw.oilgas.live"], root, 300)
    if r.returncode:
        note(f"oil and gas log failed:\n{r.stdout[-1000:]}\n{r.stderr[-1500:]}", root)
        return "the oil and gas log was not written"
    res = result_of(r.stdout)
    if not res.get("written"):
        return ""
    note(f"Oil and gas log | {res['written']} lines for {res['day']}.", root)
    return save(res["day"], root, "Oil and gas log", SAVED_OILGAS, "none")


def screen_log(root: Path = ROOT) -> str:
    """The risk screen with corrected chances, on trial (docs/operations/SCREEN_LOG.md). Returns a problem or ""."""
    python = sys.executable.replace("pythonw", "python")
    r = call([python, "-W", "ignore", "-m", "esw.screen.live"], root, 300)
    if r.returncode:
        note(f"screen log failed:\n{r.stdout[-1000:]}\n{r.stderr[-1500:]}", root)
        return "the log of the corrected chances was not written"
    res = result_of(r.stdout)
    if res.get("day", "") < last_day(root)[0]:  # the desk tables are old because the brief failed
        return "no line of the corrected chances for the last evening"
    if not res.get("written"):
        return ""
    note(f"Screen log | {res['written']} lines for {res['day']}.", root)
    return save(res["day"], root, "Screen log", SAVED_SCREEN, "none")


def all_logs(root: Path = ROOT) -> str:
    """One scorecard over all five logs, and the split of US oil and gas ETFs up to yesterday (P27). Returns a problem or ""."""
    python = sys.executable.replace("pythonw", "python")
    r = call([python, "-W", "ignore", "-m", "esw.brief.together"], root, 300)
    if r.returncode:
        note(f"all logs failed:\n{r.stdout[-1000:]}\n{r.stderr[-1500:]}", root)
        return "the scorecard over all logs was not made"
    res = result_of(r.stdout)
    if res.get("problems"):
        note(f"All logs | {'; '.join(res['problems'])}", root)
    return save(res.get("day", ""), root, "All logs", SAVED_ALL, "none") if res.get("changed") else ""


def tell(title: str, text: str) -> None:
    note(f"{title} | {text}")
    if CLOUD:
        if p := os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(p, "a", encoding="utf-8") as f:
                f.write(f"**{title}**\n\n{text}\n\n{DISCLAIMER}\n")
        return
    try:
        call(
            ["powershell", "-NoProfile", "-Command", TOAST],
            timeout=60,
            env={"ESW_TITLE": title, "ESW_TEXT": text},
        )
    except (OSError, subprocess.SubprocessError) as e:
        note(f"no notification: {e}")


def main() -> int:
    note("start")
    keep_awake()  # ends by itself with this process
    try:
        if not wait_for_network():
            raise RuntimeError("no internet connection")
        res = monitors("--refresh")
        lines = res.get("lines_written", 0)
        if 5 <= dt.datetime.now().hour < 8:
            lines += monitors("--no-update", "--rerun", "--asof", last_day()[0]).get("lines_written", 0)
        day, rows = last_day()
        problems = [f"source failed: {k}" for k in res.get("failed", {})]
        if str(res.get("value_signals", "")).startswith("NOT LOGGED"):
            problems.append("the three signals were not logged, next run tries again")
        if res.get("missing"):
            problems.append("no line yet for " + ", ".join(res["missing"][-4:]))
        if lines:
            write_latest()
        if lines and (p := save(day)):
            problems.append(p)
        if lines or not (ROOT / BRIEF).exists():
            try:
                p = make_brief()
            except Exception as e:  # noqa: BLE001 - the log is saved; a failing brief is only reported
                p = f"the brief was not made ({type(e).__name__})"
            problems += [p] if p else []
        try:
            p = paper_log()
        except Exception as e:  # noqa: BLE001 - beside the evening log, never instead of it
            p = f"the paper log was not written ({type(e).__name__})"
        problems += [p] if p else []
        try:
            p = oilgas_log()
        except Exception as e:  # noqa: BLE001 - the same
            p = f"the oil and gas log was not written ({type(e).__name__})"
        problems += [p] if p else []
        try:
            p = screen_log()
        except Exception as e:  # noqa: BLE001 - the same
            p = f"the log of the corrected chances was not written ({type(e).__name__})"
        problems += [p] if p else []
        try:
            p = all_logs()
        except Exception as e:  # noqa: BLE001 - the same
            p = f"the scorecard over all logs was not made ({type(e).__name__})"
        problems += [p] if p else []
    except Exception as e:  # noqa: BLE001 - nobody watches this run: every failure must reach the notification
        tell("Forward log FAILED", f"{type(e).__name__}: {e}")
        return 1
    text = f"{lines} new lines. " + summary(day, rows) if lines else f"Nothing new, last day {day}."
    tell(
        "Forward log" if not problems else "Forward log: please check",
        text + (" Problem: " + "; ".join(problems) + "." if problems else ""),
    )
    return CHECK if CLOUD and any(not p.startswith(NORMAL) for p in problems) else 0


if __name__ == "__main__":
    sys.exit(main())
