"""The data the daily runs need, carried to and from GitHub's computers (docs/operations/CLOUD_MOVE.md, section 3).

`pack store FILE`   the fixed part, changes only after a new exam, `esw value build`, `esw desk --base` or an MCX export
`pack live FILE`    what every run makes new and the next one needs
`get FOLDER`        newest `store` and `live` file from the releases of the project, unpacked into the project
`put`               pack `live` and put it into the release; the new file first, then all but the newest KEEP are removed
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEEP = 4
PARTS = {
    "store": (
        "data/staged", "data/held_out/in_all", "data/derived/explain", "data/derived/value", "data/derived/afternoon", "data/derived/contra",
        "data/derived/oilgas", "data/derived/screen", "data/manual_drop/in_spot", "data/manual_drop/us_iss_globalx", "data/manual_drop/us_iss_uscf",
        "data/raw/_probes/us_iss_ishares/product_screener.json", "runs/20261223-092953_lockbox_in_all/explain",
    ),
    "live": (
        "data/live", "data/desk", "data/raw/in_yf_intraday", "data/raw/mkt_yf/oilgas_live", "data/raw/live/in_bhav", "data/raw/live/in_amfi_report",
        "data/raw/live/in_tbill_rbi",
    ),
}  # fmt: skip
NEVER = (".env", "transcript", "presentation")


def pack(part: str, out: Path, root: Path = ROOT) -> int:
    """All files of a part in one packed file. A missing folder is an error: half a store must never replace a whole one."""
    files = []
    for name in PARTS[part]:
        p = root / name
        got = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())
        if not got:
            raise FileNotFoundError(name)
        files += got
    bad = [f for f in files if any(w in f.name.lower() for w in NEVER)]
    if bad:
        raise ValueError(f"must not leave the laptop: {bad}")
    with tarfile.open(out, "w:gz", compresslevel=1) as t:
        for f in files:
            t.add(f, f.relative_to(root).as_posix())
    return len(files)


def unpack(file: Path, root: Path = ROOT) -> None:
    with tarfile.open(file) as t:
        t.extractall(root, filter="data")


def _gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=600)
    if r.returncode:
        raise RuntimeError(f"gh {args[0]} {args[1]}: {r.stderr[-300:]}")
    return r.stdout


def names(release: str) -> list[str]:
    """Files of a release, oldest first (the time is in the name)."""
    a = json.loads(_gh("release", "view", release, "--json", "assets"))["assets"]
    return sorted(
        x["name"] for x in a if x["name"].startswith(f"{release}-") and x["name"].endswith(".tar.gz")
    )


def get(folder: Path) -> list[str]:
    folder.mkdir(parents=True, exist_ok=True)
    got = []
    for part in PARTS:
        n = names(part)[-1]
        _gh("release", "download", part, "--pattern", n, "--dir", str(folder), "--clobber")
        unpack(folder / n)
        got.append(n)
    return got


def put(folder: Path) -> str:
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / f"live-{dt.datetime.now(dt.UTC):%Y%m%dT%H%M%SZ}.tar.gz"
    pack("live", f)
    _gh("release", "upload", "live", str(f))
    if f.name not in names("live"):
        raise RuntimeError("the new file did not arrive, the old ones stay")
    for old in names("live")[:-KEEP]:
        _gh("release", "delete-asset", "live", old, "--yes")
    return f.name


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    if what == "pack":
        print(pack(rest[0], Path(rest[1])), "files")
    elif what == "get":
        print(*get(Path(rest[0])))
    elif what == "put":
        print(put(Path(rest[0])))
