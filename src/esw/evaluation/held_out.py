"""P19: opening the held-out years on a capped copy of the data (I-017, D-061, D-063).

The normal store holds every day up to `DATA_CUTOFF`, also the Indian months the user has not opened. P19 never evaluates
on it. It works on a copy in `data/held_out/<name>/` that ends on the last opened day:

| opening | market | test years | data end | how the copy is made |
|---|---|---|---|---|
| `us` | US | 2020 to 2026 | 2026-11-16 | US rows of the normal store; Indian rows are left out entirely |
| `in_part1` | India | 2024, first half of 2025 | 2025-06-30 | curated tables cut at that day in every date column, all derived tables (prices, chain, labels, features, trades) built again from them |

`in_all` (D-066) holds all Indian held-out months, part 1 and part 2, in one run; it needs the added rules to be frozen.

Outcomes that would need a price after the last day therefore do not exist in the copy, instead of being hidden.
`rehearsal_us` and `rehearsal_in` do the same inside the development years, to test the whole path without opening anything.

`settings_for` returns settings whose paths point to the copy and whose development end is its last day. All guards stay on
and `frozen=True` is not used: a row after that day still raises. The trading calendar is not cut: which days are trading
days is published in advance, and contracts that expire later need it.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import IN_OPEN_END, LockboxError

FOLDER = "data/held_out"
INDIAN_SERIES = ("in_tbill91", "india_vix", "idx_nifty50")
INDIAN_FEATURES = ("f12_in_bill", "f12_policy_spread")  # in the US feature table; no card uses them there
# date columns that say until when a row holds: a later end is not known yet and is removed, not the row
UNTIL = {"effective_to", "valid_to", "delisting_date", "ended_known_at"}
NOT_CUT = {"calendar"}
# when we downloaded; expiry dates of listed contracts are known in advance
IGNORED_DATES = {"ingested_at", "detected_at", "expiry", "T1", "T2"}
TEXT_FROM = {"incident": "approx_onset", "capacity": "as_of"}
TEXT_UNTIL = {"incident": ("approx_end", "peak_date"), "operational_event": ("ended_at",)}


@dataclass(frozen=True)
class Opening:
    name: str
    market: str
    first_year: int
    end: str
    rehearsal: bool = False


OPENINGS = {
    o.name: o
    for o in (
        Opening("us", "US", 2020, "2026-11-16"),
        Opening("in_part1", "IN", 2024, "2025-06-30"),
        Opening("in_all", "IN", 2024, "2026-11-16"),
        Opening("rehearsal_us", "US", 2018, "2019-12-31", True),
        Opening("rehearsal_in", "IN", 2022, "2023-06-30", True),
    )
}


# ---------------------------------------------------------------- permission
def check_sign_off(settings: Settings, need_clean: bool = True) -> str:
    """The signed pre-registration must be the one recorded in the decision log, and code and settings committed."""
    from esw.evaluation.prereg import sha256

    pre = settings.path("config") / "pre_registration.md"
    log = (settings.path("records") / "DECISIONS.md").read_text(encoding="utf-8")
    m = re.search(r"MI-11: signed[\s\S]*?SHA-256 after sign-off: ([0-9a-f]{64})", log)
    if not m:
        raise LockboxError("MI-11 is not signed: the held-out years stay closed")
    found = sha256(pre)
    if found != m.group(1):
        raise LockboxError(f"{pre.name} changed after the sign-off ({found[:12]}, signed {m.group(1)[:12]})")
    if need_clean:
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", "src", "config", "reference"],
            cwd=settings.root, capture_output=True, text=True, check=True,
        ).stdout.strip()  # fmt: skip
        if dirty:
            raise LockboxError(f"commit src, config and reference first:\n{dirty}")
    return found


ADDED_CODE = tuple(
    f"src/esw/{f}.py"
    for f in (
        "evaluation/added_rules",
        "evaluation/lockbox_money",
        "evaluation/verdicts",
        "trading/carry_study",
    )
)


def check_added_rules(settings: Settings) -> str:
    """Part 2 opens only with the added rules as written and hashed in the decision log, and with their code unchanged."""
    from esw.evaluation.prereg import sha256, text_sha256

    p = settings.path("config") / "pre_registration_added_rules.md"
    log = (settings.path("records") / "DECISIONS.md").read_text(encoding="utf-8")
    m = re.search(r"Added rules frozen[\s\S]*?SHA-256: ([0-9a-f]{64})", log)
    if not m or sha256(p) != m.group(1):
        raise LockboxError(f"{p.name} is not frozen as recorded in the decision log")
    code = re.findall(r"`(src/[^`]+)`: `([0-9a-f]{64})`", p.read_text(encoding="utf-8"))
    missing = set(ADDED_CODE) - {f for f, _ in code}
    if missing:
        raise LockboxError(f"no hash recorded for {sorted(missing)}")
    for f, h in code:
        if text_sha256(settings.root / f) != h:
            raise LockboxError(f"{f} changed after the added rules were frozen")
    return m.group(1)


def earlier_runs(settings: Settings, slug: str) -> list[str]:
    """Run folders of this opening, also of failed or killed runs: a held-out year is opened once."""
    name = re.compile(rf"\d{{8}}-\d{{6}}_{slug}(_\d+)?")
    return sorted(p.name for p in settings.path("runs").iterdir() if name.fullmatch(p.name))


# ---------------------------------------------------------------- settings
def settings_for(name: str, base: Settings | None = None) -> Settings:
    """Settings of a capped copy. Everything the package reads or writes with them stays inside its folder, except the
    reference tables, the configuration and the run folders."""
    base, o = base or get_settings(), OPENINGS[name]
    end = pd.Timestamp(o.end)
    if o.market == "IN" and end > IN_OPEN_END:
        raise LockboxError(f"India is closed after {IN_OPEN_END:%Y-%m-%d} (D-063)")
    d, last, nxt = f"{FOLDER}/{name}", end.date(), (end + pd.Timedelta(days=1)).date()
    nowhere = {k: f"{d}/not_available" for k in ("data", "raw", "manual_drop", "staged")}
    paths = base.paths.model_copy(
        update=nowhere | {"curated": f"{d}/curated", "derived": f"{d}/derived", "reports": f"{d}/reports"}
    )
    p, v2 = {"DATA_CUTOFF": last}, {}
    if o.market == "US":
        p |= {"DEV_END": last, "LOCKBOX_START": nxt}
    else:
        v2 = {"INDIA_DEV_END": last, "INDIA_LOCKBOX_START": nxt}
    return base.model_copy(
        update={
            "paths": paths, "params": base.params.model_copy(update=p), "params_v2": base.params_v2.model_copy(update=v2),
            "sources": base.sources | {"held_out": {"name": name, "market": o.market, "first_year": o.first_year, "end": o.end}},
        }
    )  # fmt: skip


# ---------------------------------------------------------------- cutting tables
def _naive(s: pd.Series) -> pd.Series:
    return s.dt.tz_convert("UTC").dt.tz_localize(None) if getattr(s.dt, "tz", None) is not None else s


def date_columns(x: pd.DataFrame) -> list[str]:
    return [c for c in x if pd.api.types.is_datetime64_any_dtype(x[c]) and c not in IGNORED_DATES]


def cut(x: pd.DataFrame, table: str, end: pd.Timestamp) -> pd.DataFrame:
    """Rows that existed on `end`. `known_at` may be up to ten days later (a NAV or a weekly file of that day), except in
    tables without a `date`, where it is the date of the notice."""
    if table in NOT_CUT:
        return x
    keep, over = pd.Series(True, index=x.index), end + pd.Timedelta(days=1)
    for c in date_columns(x):
        if c in UNTIL:
            continue
        slack = pd.Timedelta(days=10) if c != "date" and "date" in x else pd.Timedelta(0)
        keep &= ~(_naive(x[c]) >= over + slack)
    if table in TEXT_FROM:
        keep &= ~(pd.to_datetime(x[TEXT_FROM[table]], errors="coerce", format="mixed") >= over)
    x = x[keep].copy()
    for c in UNTIL & set(x.columns):
        x.loc[_naive(x[c]) >= over, c] = pd.NaT
    for c in TEXT_UNTIL.get(table, ()):
        x.loc[
            pd.to_datetime(x[c], errors="coerce", utc=True, format="mixed") >= over.tz_localize("UTC"), c
        ] = None
    return x


def without_india(x: pd.DataFrame, table: str) -> pd.DataFrame:
    if table in NOT_CUT:
        return x
    if table in (
        "in_spot_polls",
        "spot_street",
        "duty",
        "band_regime",
        "layer1_daily",
        "targets_layer1",
        "waterfall_daily",
    ):
        return x.iloc[0:0]
    keep = pd.Series(True, index=x.index)
    if (
        "instrument_id" in x
        and not x["instrument_id"].dropna().astype(str).str.startswith(("L1:", "BAS:")).any()
    ):
        keep &= ~x["instrument_id"].fillna("").astype(str).str.startswith("IN:")
    if "instrument_ids" in x:
        keep &= ~x["instrument_ids"].fillna("").astype(str).str.contains("IN:")
    if "market" in x:
        keep &= x["market"].ne("IN")
    if "exchange" in x:
        keep &= ~x["exchange"].isin(["MCX", "NSE", "BSE"])
    if "underlying" in x:
        keep &= ~x["underlying"].fillna("").astype(str).str.startswith("mcx_")
    if "series_id" in x:
        keep &= ~x["series_id"].isin(INDIAN_SERIES)
    for c in set(INDIAN_FEATURES) & set(x.columns):
        x = x.assign(**{c: float("nan")})
    if table == "episodes_v2":
        keep &= ~x["instrument_id"].str.contains("L1:|mcx_")
    return x[keep]


# ---------------------------------------------------------------- building the copy
US_DERIVED = (
    "pricing/pricing_panel", "features/features_us", "basis/basis_daily", "waterfall/fairnav_daily", "labels/daily_labels",
    "labels/episodes", "labels/secondary_triggers", "labels/targets_v2", "labels/targets_basis", "labels/targets_layer1", "labels/episodes_v2",
)  # fmt: skip


def write_curated(base: Settings, s: Settings, o: Opening) -> None:
    end, out = pd.Timestamp(o.end), s.path("curated")
    out.mkdir(parents=True, exist_ok=True)
    for p in sorted(base.path("curated").glob("*.parquet")):
        x = cut(pd.read_parquet(p), p.stem, end)
        x = without_india(x, p.stem) if o.market == "US" else x
        x.reset_index(drop=True).to_parquet(out / p.name, index=False)
    (out / "DATA_CUTOFF.txt").write_text(f"{end.date()}\n", encoding="utf-8")


def _copy_us(base: Settings, s: Settings, o: Opening, variants: bool) -> None:
    names = list(US_DERIVED)
    if variants:
        d = base.path("derived") / "labels" / "variants"
        names += [
            f"labels/variants/{v.name}/{t}" for v in sorted(d.iterdir()) for t in ("daily_labels", "episodes")
        ]
    for n in names:
        x = pd.read_parquet(base.path("derived") / f"{n}.parquet")
        x = without_india(cut(x, n.split("/")[-1], pd.Timestamp(o.end)), n.split("/")[-1])
        p = s.path("derived") / f"{n}.parquet"
        p.parent.mkdir(parents=True, exist_ok=True)
        x.reset_index(drop=True).to_parquet(p, index=False)


def _build_india(s: Settings, variants: bool) -> None:
    """The project's own builders, in their usual order, on the cut curated tables."""
    from esw.basis.build import build_basis
    from esw.features.build import build_features
    from esw.labels.build import build_labels
    from esw.labels.build_v2 import build_targets_v2
    from esw.pricing.panel import build_panel
    from esw.trading.labels import build_trade_outcomes
    from esw.waterfall.build import build_layer1, build_waterfall
    from esw.waterfall.fairnav import build_fairnav

    inst = pd.read_parquet(s.path("curated") / "instrument.parquet")
    build_panel(s, inst[inst["include"] & inst["market"].eq("IN")]["instrument_id"].tolist())
    for f in (build_basis, build_layer1, build_waterfall, build_fairnav):
        f(s)
    build_labels(s, variants=variants)
    build_features(s, ("IN",))
    build_targets_v2(s)
    build_trade_outcomes(s, ("IN",))


def build_store(name: str, base: Settings | None = None, variants: bool = True) -> Settings:
    """Write the capped copy of an opening (replacing an earlier one) and check it."""
    from esw.trading.labels import build_trade_outcomes

    base, o = base or get_settings(), OPENINGS[name]
    s = settings_for(name, base)
    folder = (s.root / FOLDER / name).resolve()
    if folder.parent != (s.root / FOLDER).resolve():
        raise ValueError(folder)
    if folder.exists():
        shutil.rmtree(folder)
    write_curated(base, s, o)
    if o.market == "US":
        _copy_us(base, s, o, variants)
        build_trade_outcomes(s, ("US",))
    else:
        _build_india(s, variants)
    check_store(s)
    return s


def check_store(s: Settings) -> pd.DataFrame:
    """Last date in every date column of every table; raises if any lies after the last opened day (Indian rows anywhere in the
    US copy raise as well)."""
    o = OPENINGS[s.sources["held_out"]["name"]]
    end, rows = pd.Timestamp(o.end), []
    files = [p for k in ("curated", "derived") for p in sorted(s.path(k).rglob("*.parquet"))]
    if not files:
        raise LockboxError(f"{o.name}: no data copy")
    for p in files:
        if p.stem in NOT_CUT:
            continue
        x = pd.read_parquet(p)
        for c in date_columns(x):
            # `known_at` of the last day's rows may be a few days later
            slack = 10 if "date" in x and c != "date" else 0
            limit = end + pd.Timedelta(days=1 + slack)
            last = _naive(x[c]).max()
            rows.append(
                {"table": p.relative_to(s.root / FOLDER / o.name).as_posix(), "column": c, "last": last}
            )
            if pd.notna(last) and last >= limit:
                raise LockboxError(f"{p.name}.{c} reaches {last}, the last opened day is {end:%Y-%m-%d}")
        if (
            o.market == "US"
            and "instrument_id" in x
            and x["instrument_id"].astype(str).str.startswith("IN:").any()
        ):
            raise LockboxError(f"{p.name}: Indian rows in the US copy")
    return pd.DataFrame(rows)


def data_folder(s: Settings) -> Path:
    return s.root / FOLDER / s.sources["held_out"]["name"]
