"""Pictures of the dashboard for summary and report, and the PDF files. Uses the Chrome or Edge of this computer through
`scripts/page_shots.mjs` (Node), no extra package. The dashboard is started for this on a free port and stopped again."""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path

from esw.config import Settings

READY = "Not investment advice"  # last line of every page
# only the page itself: no sidebar, no margins; the text keeps the size it has on the screen
CSS = """[data-testid=stSidebar],[data-testid=stHeader],[data-testid=stExpandSidebarButton]{display:none!important}
.block-container{padding:20px 16px 40px!important;max-width:none!important}"""


def shots() -> list[dict]:
    """The pictures. `width` is the width of the page, so that the text stays readable in print."""

    def page(name: str, url: str, width: int, clip: dict, **more) -> dict:
        return {
            "url": url,
            "name": name,
            "width": width,
            "clip": {"trim": 0, "above": 8, "below": 4} | clip,
        } | more

    return [
        page("mirae_2026-01-21", "mirae?day=2026-01-21", 860, {"from": "Mirae's two funds", "to": "Line: price against NAV"}),
        page("risk_2025-10-14", "risk?day=2025-10-14", 780, {"from": "SILVERAG:", "to": "Why"}),
        page("risk_2025-10-14_points", "risk?day=2025-10-14", 900, {"from": "Why", "to": "The chance over the last"}),
        page("alarm_history", "alarm", 840, {"from": "Silver ETFs", "to": "Every time it was on"}),
        page("money_funds", "money", 960, {"from": "Which fund cost its buyers", "to": "Funds with at least"}),
        page("chain_gold_2026", "chain?day=2026-10-30", 800, {"from": "Gold in the world", "to": "On the way"}, click=["Fall of 2026"], css2=".stTable,table.plain{display:none!important}"),
    ]  # fmt: skip


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextmanager
def dashboard(root: Path):
    """The dashboard on a free port, stopped at the end."""
    port = _free_port()
    p = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app/streamlit_app.py", "--server.port", str(port)], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, "ESW_ROOT": str(root)})  # fmt: skip
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(f"http://localhost:{port}/_stcore/health", timeout=1).read()
                break
            except OSError:
                time.sleep(0.25)
        else:
            raise RuntimeError("the dashboard did not start")
        yield f"http://localhost:{port}/"
    finally:
        p.terminate()
        p.wait(10)


def _node(root: Path, spec: dict) -> None:
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node is not installed; it drives Chrome or Edge for pictures and PDF files")
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "jobs.json"
        f.write_text(json.dumps(spec), encoding="utf-8")
        r = subprocess.run([node, str(root / "scripts" / "page_shots.mjs"), str(f)], capture_output=True, text=True, encoding="utf-8", timeout=240)  # fmt: skip
    if r.returncode:
        raise RuntimeError(f"pictures failed:\n{r.stdout}\n{r.stderr}")


def take(settings: Settings, folder: Path) -> list[Path]:
    """All pictures of `shots`."""
    folder.mkdir(parents=True, exist_ok=True)
    jobs = []
    with dashboard(settings.root) as url:
        for s in shots():
            jobs.append({"url": url + s["url"], "out": str(folder / f"{s['name']}.png"), "wait": [READY], "streamlit": True, "scale": 2, "height": 5200,
                         "width": s["width"], "clip": s["clip"], "click": s.get("click", []), "css": CSS + s.get("css2", "")})  # fmt: skip
        _node(settings.root, {"parallel": 3, "jobs": jobs})
    return [Path(j["out"]) for j in jobs]


def spare_mm(settings: Settings, page: Path) -> list[float]:
    """Room between the last line and the foot line of every page of the summary, in mm. Below zero: something is printed over or cut off."""
    js = """[...document.querySelectorAll('section.page')].map(p => { const f = p.querySelector('footer').getBoundingClientRect().top;
      const e = [...p.children].filter(c => c.tagName !== 'FOOTER').map(c => c.getBoundingClientRect().bottom); return (f - Math.max(...e)) * 25.4 / 96; })"""  # fmt: skip
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "jobs.json"
        f.write_text(json.dumps({"jobs": [{"url": page.resolve().as_uri(), "out": str(Path(t) / "x.png"), "width": 900, "height": 2400, "scale": 1, "check": js}]}), encoding="utf-8")  # fmt: skip
        r = subprocess.run([shutil.which("node"), str(settings.root / "scripts" / "page_shots.mjs"), str(f)], capture_output=True, text=True, encoding="utf-8", timeout=120)  # fmt: skip
    return json.loads(next(x for x in r.stdout.splitlines() if "[" in x).split("x.png ", 1)[1])


def pdf(settings: Settings, pages: dict[Path, Path]) -> None:
    """HTML files -> PDF files, page size from the style of each file."""
    _node(settings.root, {"parallel": 3, "jobs": [{"url": a.resolve().as_uri(), "out": str(b), "pdf": True} for a, b in pages.items()]})  # fmt: skip
