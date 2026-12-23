"""Command-line entry point: `python -m esw <command>` (or `esw <command>`).

Later phases add commands here (probe, ingest, curate, build, evaluate, daily, ...).
"""

from __future__ import annotations

import importlib
import platform
import shutil
import sys
from importlib.metadata import PackageNotFoundError, version

import typer

from esw import __version__
from esw.config import find_repo_root, get_settings, secret_status
from esw.paths import canonical_paths, ingest_log_path
from esw.runlog import RunContext, ensure_registry, git_commit

app = typer.Typer(
    add_completion=False, no_args_is_help=True, help="ETF Arbitrage-Stress Early Warning System"
)

# distribution name -> import name
CORE_PACKAGES = {
    "pandas": "pandas",
    "numpy": "numpy",
    "pyarrow": "pyarrow",
    "duckdb": "duckdb",
    "scipy": "scipy",
    "scikit-learn": "sklearn",
    "lightgbm": "lightgbm",
    "shap": "shap",
    "pandera": "pandera",
    "pydantic": "pydantic",
    "PyYAML": "yaml",
    "python-dotenv": "dotenv",
    "requests": "requests",
    "tenacity": "tenacity",
    "openpyxl": "openpyxl",
    "exchange_calendars": "exchange_calendars",
    "bidask": "bidask",
    "matplotlib": "matplotlib",
    "plotly": "plotly",
    "jinja2": "jinja2",
    "streamlit": "streamlit",
    "typer": "typer",
}


@app.command("version")
def version_cmd() -> None:
    """Print the package version and git commit."""
    root = find_repo_root()
    typer.echo(f"esw {__version__} (git {git_commit(root)})")


@app.command()
def paths() -> None:
    """Print the resolved canonical paths."""
    for name, p in canonical_paths().items():
        typer.echo(f"{name:12s} {p}")


@app.command()
def doctor(
    fix: bool = typer.Option(False, "--fix", help="Create missing canonical directories."),
    smoke_run: bool = typer.Option(False, "--smoke-run", help="Create a smoke-test run folder."),
) -> None:
    """Check the environment, dependencies, secrets (names only) and directories."""
    failures: list[str] = []
    typer.echo(f"Python     {sys.version.split()[0]} ({platform.platform()})")
    typer.echo(f"esw        {__version__}")
    typer.echo(f"git        {'found' if shutil.which('git') else 'MISSING'}")
    if not shutil.which("git"):
        failures.append("git not found")

    typer.echo("\nPackages:")
    for dist, mod in CORE_PACKAGES.items():
        try:
            importlib.import_module(mod)
            v = version(dist)
            typer.echo(f"  ok       {dist:20s} {v}")
        except (ImportError, PackageNotFoundError) as e:
            typer.echo(f"  MISSING  {dist:20s} {e}")
            failures.append(f"package {dist}")

    try:
        settings = get_settings()
        typer.echo("\nSettings:  config/settings.yaml loaded and validated")
    except Exception as e:  # noqa: BLE001 - report any settings failure
        typer.echo(f"\nSettings:  INVALID ({e})")
        raise typer.Exit(code=1) from e

    root = settings.root
    assert root is not None
    typer.echo(f".env       {'present' if (root / '.env').exists() else 'absent'}")
    for name, is_set in secret_status().items():
        typer.echo(f"  {name:16s} {'set' if is_set else 'not set'}")

    typer.echo("\nDirectories:")
    for name, p in canonical_paths(settings).items():
        if not p.exists() and fix:
            p.mkdir(parents=True, exist_ok=True)
        state = "ok" if p.exists() else "MISSING"
        if state != "ok":
            failures.append(f"dir {name}")
        typer.echo(f"  {state:8s} {name:12s} {p.relative_to(root)}")
    if fix:
        ensure_registry(settings.path("runs"))
        ingest_log_path(settings).touch(exist_ok=True)

    if smoke_run:
        with RunContext(phase="P00", purpose="smoke", slug="smoke", settings=settings) as run:
            run.notes = "Smoke test of RunContext created by `esw doctor --smoke-run`."
            run.log_metrics({"smoke": 1})
        typer.echo(f"\nSmoke run: {run.dir.relative_to(root)} ({run.status})")

    if failures:
        typer.echo(f"\nFAILED: {', '.join(failures)}")
        raise typer.Exit(code=1)
    typer.echo("\nAll checks passed.")


@app.command()
def probe(
    source_ids: list[str] = typer.Argument(None, help="Probe IDs to run (default: all)."),
    list_only: bool = typer.Option(False, "--list", help="List available probes and exit."),
) -> None:
    """P01: run small, polite probes of data sources and update reports/data/source_probe_matrix.csv."""
    from esw.ingest.probe import ProbeRunner, all_probe_ids, matrix_path, run_probes

    ids = all_probe_ids()
    if list_only:
        typer.echo(chr(10).join(ids))
        return
    chosen = source_ids or ids
    settings = get_settings()
    with RunContext(phase="P01", purpose="source probes", slug="probe", settings=settings) as run:
        runner = ProbeRunner(settings, run_id=run.run_id)
        rows = run_probes(chosen, runner)
        summary: dict[str, int] = {}
        for row in rows:
            summary[row.status] = summary.get(row.status, 0) + 1
        run.notes = f"Probes run: {', '.join(chosen)}"
        run.log_metrics(
            {"probes": len(chosen), "rows": len(rows), **{f"status_{k}": v for k, v in summary.items()}}
        )
    typer.echo(f"{len(rows)} rows written to {matrix_path(settings)}: {summary}")


@app.command("manual-register")
def manual_register() -> None:
    """Log every new file in data/manual_drop/ in the ingest log (status = manual)."""
    from esw.ingest.manual import register_manual_drops

    settings = get_settings()
    with RunContext(phase="P02", purpose="register manual drops", slug="manual", settings=settings) as run:
        recs = register_manual_drops(settings, run_id=run.run_id)
        run.log_metrics({"files_logged": len(recs)})
    for r in recs:
        typer.echo(
            f"{r['path']}: rows={r['rows_parsed']} {r['date_min']}..{r['date_max']} {r['error'] or ''}"
        )
    typer.echo(f"{len(recs)} new manual file(s) logged.")


reference_app = typer.Typer(no_args_is_help=True, help="P02 reference tables and calendars.")
app.add_typer(reference_app, name="reference")


@reference_app.command("validate")
def reference_validate() -> None:
    """Validate every reference table and the cross-table checks; write reports/data/reference_validation.md."""
    from esw.reference.validate import run_validation

    settings = get_settings()
    report = run_validation(settings)
    typer.echo(report.summary())
    if report.errors:
        raise typer.Exit(code=1)


@reference_app.command("build-calendars")
def reference_build_calendars() -> None:
    """Build data/curated/calendar.parquet (US canonical, India preliminary, foreign markets)."""
    from esw.reference.calendars import build_calendars

    settings = get_settings()
    with RunContext(phase="P02", purpose="build calendars", slug="calendars", settings=settings) as run:
        cal, path = build_calendars(settings)
        counts = cal.groupby("market")["is_trading"].sum().to_dict()
        run.log_metrics({f"trading_days_{k}": int(v) for k, v in counts.items()})
    typer.echo(f"{len(cal)} rows written to {path}")
    for k, v in counts.items():
        typer.echo(f"  {k}: {int(v)} trading days")


catalogue_app = typer.Typer(no_args_is_help=True, help="P03 incident and operational-event catalogue.")
app.add_typer(catalogue_app, name="catalogue")


@catalogue_app.command("validate")
def catalogue_validate() -> None:
    """Validate reference/incidents.csv, operational_events.csv and capacity_us.csv."""
    from esw.reference.catalogue import run_catalogue_validation

    rep = run_catalogue_validation(get_settings())
    for e in rep.errors:
        typer.echo(f"ERROR {e}")
    typer.echo(rep.summary())
    if rep.errors:
        raise typer.Exit(code=1)


@app.command("ingest-in-nav-history")
def ingest_in_nav_history_cmd(
    mirror: bool = typer.Option(
        False, "--mirror", help="Read pre-2010 daily reports from the public GitHub mirror instead of AMFI."
    ),
    skip_report: bool = typer.Option(False, "--skip-report", help="Do not fetch pre-2010 daily reports."),
) -> None:
    """I-003 / D-037: fetch NAVs of predecessor AMFI codes (reference/amfi_code_history.csv) and re-stage
    Indian NAV. AMFI API (2010+, upload times) and mfapi for the old codes; AMFI daily reports before 2010.
    Run `esw curate` and the `esw build` steps afterwards."""
    from esw.ingest import india

    settings = get_settings()
    hist = india.load("amfi_code_history", settings)
    current = set(india.amfi_codes(settings, predecessors=False))
    old = {int(c): i for c, i in zip(hist["amfi_scheme_code"], hist["instrument_id"], strict=True)}
    old = {c: i for c, i in old.items() if c not in current}
    with RunContext(
        phase="P05", purpose="predecessor AMFI codes", slug="ingest_in_nav_hist", settings=settings
    ) as run:
        api = india.fetch_amfi_nav(old, settings, run.run_id)
        mf = india.fetch_mfapi(old, settings, run.run_id)
        days = [] if skip_report else india.report_dates(settings)
        rep = india.fetch_amfi_report(days, settings, run.run_id, mirror=mirror) if days else {}
        a = india.stage_nav(india.amfi_codes(settings), settings)
        r = india.stage_amfi_report(settings) if days else None
        run.log_metrics(
            {
                "predecessor_codes": len(old),
                "amfi_api_windows_failed": sum(s.count("failed") for s in api.values()),
                "mfapi_failed": sum(1 for s in mf.values() if s == "failed"),
                "report_days": len(days),
                **{f"report_{k}": v for k, v in rep.items()},
                "staged_amfi_rows": len(a),
                "staged_report_rows": 0 if r is None else len(r),
            }
        )
    typer.echo(f"predecessor codes {sorted(old)}; report days {len(days)} {rep}; now run `esw curate`")


P12_PARTS = ("macro", "tbill", "cot", "mcx", "ibja", "teucrium")


@app.command("ingest-p12")
def ingest_p12_cmd(
    part: str = typer.Option("all", "--part", help="all, or one of: " + ", ".join(P12_PARTS) + ", report"),
    refresh: bool = typer.Option(
        False, "--refresh", help="Download again (raw files are never overwritten)."
    ),
) -> None:
    """P12: rates, macro, positioning, MCX futures, street prices, Teucrium NAV; then run `esw curate`.
    Files already downloaded are kept. MCX exports are read from data/manual_drop/in_mcx_fut/."""
    from esw.ingest import cftc, ibja, market, mcx, p12_report, rates_in, us_issuers
    from esw.ingest.base import Fetcher

    if part not in (*P12_PARTS, "all", "report"):
        raise typer.BadParameter(f"unknown part {part}")
    settings = get_settings()
    if part == "report":
        p12_report.write_reports(settings)
        return
    new_series = ["ust3m", "sofr", "fedfunds", "tips10y", "breakeven10y", "wti_spot", "hh_spot"]
    with RunContext(phase="P12", purpose=f"ingest {part}", slug="ingest_p12", settings=settings) as run:

        def macro():
            market.fetch_series(new_series, settings, run.run_id, refresh)
            return sum(market.stage_series(settings, [*new_series, "silver_usd_navimpl"]).values())

        def mcx_part():
            mcx.fetch_samco(settings, run.run_id)
            mcx.fetch_mirror(settings, run.run_id, refresh)
            return len(mcx.stage_mcx(settings))

        def teucrium():
            us_issuers.fetch_teucrium(settings, Fetcher(settings, run.run_id), refresh)
            return us_issuers.stage_nav(settings, ["us_iss_teucrium"])["us_iss_teucrium"]

        def street():
            ibja.fetch(settings, run.run_id)
            return len(ibja.stage_ibja(settings)["rows"])

        jobs = {
            "macro": macro,
            "tbill": lambda: rates_in.fetch_and_stage(settings, run.run_id, refresh),
            "cot": lambda: cftc.fetch_and_stage(settings, run.run_id, refresh),
            "mcx": mcx_part,
            "ibja": street,
            "teucrium": teucrium,
        }
        rows = {k: f() for k, f in jobs.items() if part in ("all", k)}
        run.log_metrics({f"rows_{k}": v for k, v in rows.items()})
    typer.echo(f"staged rows: {rows}; now run `esw curate`")


@app.command("study")
def study_cmd(
    name: str = typer.Argument(
        ...,
        help="switching (ETF against ETF), hedged (ETF against MCX future), carry (own gold by future), "
        "gold-switch (metal or futures, daily rule) or money-rules (dear ETFs, buyers).",
    ),
    floor_lakh: float = typer.Option(10, help="Minimum median traded value per day, INR lakh."),
    metal: str = typer.Option("gold", help="gold or silver."),
) -> None:
    """After-cost trade studies on development data only (Indian metal ETFs). Exploratory, not the P20 backtest."""
    if name == "carry":
        from esw.trading.carry_study import carry_study

        st = get_settings()
        with RunContext(
            phase="P16", purpose="gold by future and T-bills, dev only", slug="study_carry", settings=st
        ) as r:
            res = carry_study(st, r.dir, st.path("reports") / "trading")
            r.log_metrics(res)
        typer.echo(res)
        return
    if name in ("gold-switch", "money-rules"):
        from esw.trading import gold_switch_study, money_rules

        mod = {"gold-switch": gold_switch_study, "money-rules": money_rules}[name]
        st = get_settings()
        slug = "study_" + name.replace("-", "_")
        with RunContext(phase="P17", purpose=f"{name} study, dev only", slug=slug, settings=st) as r:
            mod.run(st, r.dir)
        typer.echo(f"{r.dir.name}: report in reports/trading/")
        return
    from esw.trading import hedged, switching

    mod = {"switching": switching, "hedged": hedged}[name]
    settings = get_settings()
    with RunContext(
        phase="P13",
        purpose=f"exploratory {name} study, {metal}, dev only",
        slug=f"study_{name}_{metal}",
        settings=settings,
    ) as run:
        extra = {"symbol": metal.upper()} if name == "hedged" else {}
        o, s = mod.study(f"IN_{metal.upper()}", floor_inr=floor_lakh * 1e5, settings=settings, **extra)
        s.round(2).to_csv(run.dir / "summary.csv", index=False)
        o.to_parquet(run.dir / "predictions.parquet", index=False)
        run.log_metrics({"rows": len(o), "floor_lakh": floor_lakh, "last_date": str(o["date"].max().date())})
    typer.echo(s.round(1).to_string())


@app.command("curate")
def curate_cmd() -> None:
    """P07: build the curated point-in-time store in data/curated/ and the quality reports."""
    from esw.curate.build import build_all
    from esw.curate.report import write_reports

    settings = get_settings()
    with RunContext(phase="P07", purpose="curate", slug="curate", settings=settings) as run:
        res = build_all(settings)
        write_reports(settings, res)
        run.log_metrics({"data_cutoff": str(res["cutoff"].date()), "flags": len(res["flags"])})
    typer.echo(f"curated store built; DATA_CUTOFF {res['cutoff'].date()}")


@app.command("rebuild")
def rebuild_cmd(
    curated: bool = typer.Option(True, "--curated/--no-curated", help="Delete and rebuild data/curated."),
) -> None:
    """Delete and regenerate derived layers (P07: --curated)."""
    from esw.curate.build import rebuild

    if curated:
        res = rebuild(get_settings())
        typer.echo(f"rebuilt data/curated (DATA_CUTOFF {res['cutoff'].date()})")


build_app = typer.Typer(
    no_args_is_help=True, help="Derived layers: pricing (P08), labels (P09), features (P10)."
)
app.add_typer(build_app, name="build")


@build_app.command("pricing")
def build_pricing() -> None:
    """P08: pricing panel and reports."""
    from esw.pricing.diagnostics import build_reports
    from esw.pricing.panel import build_panel

    settings = get_settings()
    with RunContext(phase="P08", purpose="build pricing panel", slug="pricing", settings=settings) as run:
        panel = build_panel(settings)
        rep = build_reports(settings)
        run.log_metrics({"rows": len(panel), "instruments": int(panel["instrument_id"].nunique())})
    typer.echo(rep["facts"].to_string(index=False))


@build_app.command("chain")
def build_chain_cmd() -> None:
    """P13: basis, Layer 1, gap waterfall and fair NAV (needs `esw curate` and `esw build pricing`)."""
    from esw.basis.build import build_basis
    from esw.waterfall.build import build_layer1, build_waterfall
    from esw.waterfall.fairnav import build_fairnav

    settings = get_settings()
    with RunContext(phase="P13", purpose="build the price chain", slug="chain", settings=settings) as run:
        n = {
            f.__name__.removeprefix("build_") + "_rows": len(f(settings))
            for f in (
                build_basis,
                build_layer1,
                build_waterfall,
                build_fairnav,
            )  # basis first: it feeds the waterfall
        }
        run.log_metrics(n)
    typer.echo(n)


@build_app.command("targets")
def build_targets_cmd() -> None:
    """P14: reversion, Layer-1, basis and composite targets, and trade outcomes (development period)."""
    from esw.labels.build_v2 import build_targets_v2
    from esw.trading.labels import build_trade_outcomes

    settings = get_settings()
    with RunContext(phase="P14", purpose="build targets v2", slug="targets_v2", settings=settings) as run:
        n = {f"{k}_rows": len(x) for k, x in build_targets_v2(settings).items()}
        n["trade_outcome_rows"] = len(build_trade_outcomes(settings))
        run.log_metrics(n)
    typer.echo(n)


@build_app.command("labels")
def build_labels_cmd(
    variant: str = typer.Option(
        "all", "--variant", help="default (primary labels only) or all (plus the §4.13 grid)."
    ),
) -> None:
    """P09: labels, episodes, secondary triggers, sensitivity variants, linking, event counts, label card."""
    from esw.labels.build import build_labels
    from esw.labels.report import (
        _cal,
        explain_unmatched,
        gate_result,
        label_card,
        plot_episodes,
        refine_anchors,
    )

    settings = get_settings()
    rep = settings.path("reports") / "labels"
    rep.mkdir(parents=True, exist_ok=True)
    with RunContext(phase="P09", purpose="build labels", slug="labels", settings=settings) as run:
        res = build_labels(settings, variants=(variant == "all"))
        cal = _cal(settings)
        inc = explain_unmatched(res["incidents"], res["daily"], settings, cal)
        anchors = refine_anchors(res["episodes"], settings, cal)
        res["counts"].to_csv(rep / "event_counts.csv", index=False)
        inc.to_csv(rep / "incident_linking.csv", index=False)
        anchors.to_csv(rep / "anchor_refinements.csv", index=False)
        if "variant_counts" in res:
            res["variant_counts"].to_csv(rep / "variant_event_counts.csv", index=False)
        import pandas as pd

        panel = pd.read_parquet(
            settings.path("derived") / "pricing" / "pricing_panel.parquet",
            columns=["instrument_id", "date", "prem_bps"],
        )
        figs = plot_episodes(res["episodes"], res["daily"], panel, rep / "figures", settings.params.SEED)
        from esw.labels.episodes import LabelParams

        card = label_card(
            settings,
            LabelParams.from_settings(settings.params),
            res["episodes"],
            res["daily"],
            res["triggers"],
            res["counts"],
            res.get("variant_counts"),
            inc,
            anchors,
            figs,
            run.run_id,
        )
        (rep / "label_card.md").write_text(card, encoding="utf-8")
        c = res["counts"].set_index("period")
        gate = gate_result(res["counts"])
        run.log_metrics(
            {
                **{f"onsets_{k.replace(' ', '_').lower()}": int(v) for k, v in c["onsets"].items()},
                **{f"gate_{k.replace(' ', '_').lower()}": bool(v) for k, v in gate.items()},
                "episodes": len(res["episodes"]),
                "anchors_refined": len(anchors),
            }
        )
    typer.echo(res["counts"].to_string(index=False))


@build_app.command("features")
def build_features_cmd(
    market: str = typer.Option("all", "--market", help="US, IN or all."),
) -> None:
    """P10: point-in-time feature panels, feature dictionary, availability matrix and EDA."""
    import pandas as pd

    from esw.features.build import build_features
    from esw.features.report import write_reports

    settings = get_settings()
    markets = ("US", "IN") if market.lower() == "all" else (market.upper(),)
    with RunContext(phase="P10", purpose="build features", slug="features", settings=settings) as run:
        res = build_features(settings, markets)
        metrics = {f"rows_{m}": len(f) for m, f in res.items()}
        if set(res) == {"US", "IN"}:
            cut = pd.Timestamp(settings.params.DATA_CUTOFF)
            # evaluation windows: US development folds test from 2010 (P11 T11.2) to DATA_CUTOFF; India 2010 on
            windows = {m: (pd.Timestamp("2010-01-01"), cut) for m in res}
            rep = write_reports(
                res, settings.path("reports") / "features", windows, settings.params.SEED, run.run_id
            )
            cov = rep["coverage"]
            metrics |= {
                "features_registered": len(rep["dictionary"]),
                "core_features": len(cov),
                "core_below_80pct": int((~cov["meets_80pct"]).sum()),
                "transfer_risk_cells": int(rep["scale_free"]["transfer_risk"].sum()),
            }
        run.log_metrics(metrics)
    typer.echo(metrics)


report_app = typer.Typer(no_args_is_help=True, help="Reports on development data.")
app.add_typer(report_app, name="report")


@report_app.command("chain")
def report_chain_cmd() -> None:
    """P13: waterfall, basis and fair-NAV reports (needs `esw build chain` and `esw build labels`)."""
    from esw.basis.report import basis_report
    from esw.waterfall.fairnav import fairnav_report
    from esw.waterfall.report import waterfall_report

    settings = get_settings()
    with RunContext(
        phase="P13", purpose="price chain reports", slug="report_chain", settings=settings
    ) as run:
        facts = [waterfall_report(settings), basis_report(settings)]
        fairnav_report(settings)
        run.log_metrics(
            {"known_facts": sum(len(f) for f in facts), "met": int(sum(f["ok"].sum() for f in facts))}
        )
    for f in facts:
        typer.echo(f.round(1).to_string(index=False))


@report_app.command("targets")
def report_targets_cmd() -> None:
    """P14: gates and target card (needs `esw build targets`)."""
    from esw.labels.card_v2 import target_card

    settings = get_settings()
    with RunContext(phase="P14", purpose="target card v2", slug="target_card", settings=settings) as run:
        g = target_card(settings)["gates"]
        run.log_metrics({"gates": len(g), "gates_passed": int(g["passed"].sum())})
    typer.echo(g.to_string(index=False))


@report_app.command("evidence")
def report_evidence_cmd() -> None:
    """P15: how much each feature says about the outcomes, development data."""
    from esw.evaluation.evidence import evidence_report

    settings = get_settings()
    with RunContext(phase="P15", purpose="feature evidence", slug="evidence", settings=settings) as run:
        res = evidence_report(settings)
        run.log_metrics({f"survive_{i}": int(x["survives"].sum()) for i, x in enumerate(res.values())})
    for k, x in res.items():
        typer.echo(f"{k}\n{x.head(12).round(3).to_string(index=False)}")


@report_app.command("lockbox")
def report_lockbox_cmd(
    us_run: str = typer.Option(..., "--us-run", help="Run ID of `esw evaluate lockbox --market US`."),
    in_run: str = typer.Option(..., "--in-run", help="Run ID of `esw evaluate lockbox --market IN`."),
    replays: bool = typer.Option(True, "--replays/--no-replays", help="Also the day-by-day replays."),
) -> None:
    """P19: annex with every table and figure of the two lockbox runs, and the replays. Computes no new result."""
    from esw.reporting.lockbox_annex import write

    st = get_settings()
    runs = {"US": st.path("runs") / us_run, "IN": st.path("runs") / in_run}
    typer.echo(write(runs, st.path("reports") / "evaluation", "January 2024"))
    if not replays:
        return
    import pandas as pd

    from esw.evaluation import held_out
    from esw.reporting.replays import write_all

    done = []
    for market, name in (("US", "us"), ("IN", in_run.split("_lockbox_")[1])):
        s, o = held_out.settings_for(name, st), held_out.OPENINGS[name]
        dirs = [runs[market], st.path("derived") / "explain"]  # the days before the first test year
        out = st.path("reports") / "replays"
        done.append(write_all(market, s, dirs, f"{o.first_year}-01-01", o.end, out).assign(market=market))
    t = pd.concat(done, ignore_index=True)
    t["file"] = t["file"].map(lambda f: f and str(f).replace("\\", "/").rsplit("/", 1)[-1])
    t.to_csv(st.path("reports") / "replays" / "index.csv", index=False)
    typer.echo(t.to_string(index=False))


@app.command("monitors")
def monitors_cmd(
    asof: str = typer.Option("", "--asof", help="One day (YYYY-MM-DD); empty = every day not logged yet."),
    update: bool = typer.Option(True, "--update/--no-update", help="Download the newest data first."),
    rerun: bool = typer.Option(
        False, "--rerun", help="Also re-check logged days; changes are added as revisions."
    ),
    refresh: bool = typer.Option(
        False, "--refresh", help="Download again even if there are files of today already."
    ),
) -> None:
    """P13: update the live store and append the rule-based monitors to the forward log. Commit the log afterwards."""
    from esw.monitors.live import update_live
    from esw.monitors.log import run_all, run_monitors

    settings = get_settings()
    with RunContext(phase="P13", purpose="monitors", slug="monitors", settings=settings) as run:
        info = update_live(settings, run.run_id, refresh) if update else {}
        res = run_monitors(asof, settings, rerun) if asof else run_all(settings, rerun)
        run.log_metrics(
            {"failed_sources": str(info.get("failed", "")), **{k: str(v) for k, v in res.items()}}
        )
    typer.echo({**{k: info[k] for k in ("failed", "split_candidates") if k in info}, **res})


evaluate_app = typer.Typer(no_args_is_help=True, help="Evaluation harness (P11 baselines; P14/P15 later).")
app.add_typer(evaluate_app, name="evaluate")


@evaluate_app.command("baselines")
def evaluate_baselines_cmd() -> None:
    """P11 T11.7: baselines B0-B3 on all US development folds (rows <= DEV_END only)."""
    from esw.evaluation.report import run

    settings = get_settings()
    with RunContext(
        phase="P11", purpose="baselines on development folds", slug="baselines_dev", settings=settings
    ) as r:
        res = run(settings, r.dir, settings.path("reports") / "evaluation", r.run_id)
        prob = res["prob"].set_index(["metric", "baseline"])["value"]
        r.log_metrics(
            {
                "oof_rows": len(res["oof"]),
                "oof_pos": int(res["oof"]["y"].sum()),
                "oof_max_date": str(res["oof"]["date"].max().date()),
                "b3_C": res["info"]["b3_C"],
                **{f"pr_auc_{b}": float(prob["pr_auc"][b]) for b in ("B0", "B1", "B2", "B3")},
                **{f"best_{k}": v for k, v in res["best"].items()},
            }
        )
    typer.echo(res["best"])


@evaluate_app.command("baselines-v2")
def evaluate_baselines_v2_cmd() -> None:
    """P16 T16.5: all baselines on every v2 target and trade, development years of both markets."""
    from esw.evaluation.baselines_run_v2 import run
    from esw.evaluation.report_v2 import write_report

    settings = get_settings()
    with RunContext(
        phase="P16", purpose="baselines v2 on development folds", slug="baselines_dev_v2", settings=settings
    ) as r:
        tab = run(settings, r.dir)
        write_report(settings, r.dir, settings.path("reports") / "evaluation")
        last = {i["task"]: i["last_date"] for i in tab["info"]}
        r.log_metrics(
            {
                "tasks": len(last),
                "score_rows": len(tab["scores"]),
                "trade_rows": len(tab["trades"]),
                "last_date_US": max(v for k, v in last.items() if "|US|" in k),
                "last_date_IN": max(v for k, v in last.items() if "|IN|" in k),
            }
        )
    typer.echo(tab["best"][tab["best"]["horizon"].eq(5)].to_string(index=False))


@evaluate_app.command("capped-store")
def evaluate_capped_store_cmd(
    name: str = typer.Argument(..., help="us, in_part1, in_all, rehearsal_us or rehearsal_in."),
    variants: bool = typer.Option(
        True, "--variants/--no-variants", help="Also the 27 versions of the breakdown label."
    ),
) -> None:
    """P19: build the data copy that ends on the last opened day (`data/held_out/<name>/`). Shows no result."""
    from esw.evaluation import held_out

    settings = get_settings()
    if not held_out.OPENINGS[name].rehearsal:
        held_out.check_sign_off(settings, need_clean=False)
    if name == "in_all":
        held_out.check_added_rules(settings)
    with RunContext(
        phase="P19", purpose=f"capped data copy {name}", slug=f"store_{name}", settings=settings
    ) as r:
        t = held_out.check_store(held_out.build_store(name, settings, variants))
        t.to_csv(r.dir / "last_dates.csv", index=False)
        r.log_metrics({"tables": int(t["table"].nunique()), "last_day": held_out.OPENINGS[name].end})
    typer.echo(f"{name}: {t['table'].nunique()} tables, none after {held_out.OPENINGS[name].end}")


@evaluate_app.command("lockbox")
def evaluate_lockbox_cmd(
    market: str = typer.Option(..., "--market", help="US or IN (all Indian held-out months, D-066)."),
    frozen: bool = typer.Option(False, "--frozen", help="Open the held-out years. Once per market."),
    rehearse: str = typer.Option("", "--rehearse", help="dev or store: the same code on development years."),
    again: str = typer.Option(
        "", "--again", help="Logged reason (issue number) for a second run after a crash or bug."
    ),
    us_run: str = typer.Option(
        "", "--us-run", help="Run ID of the US run, for the list of incidents (India)."
    ),
) -> None:
    """P19: the frozen system on the held-out years: forecasts, money rules, explanations, verdicts."""
    from esw.config import use_settings
    from esw.evaluation import held_out, lockbox

    base, market = get_settings(), market.upper()
    if rehearse:
        name = "dev" if rehearse == "dev" else f"rehearsal_{market.lower()}"
        settings, slug, notes = base, f"rehearsal_{rehearse}_{market.lower()}", "Development years only."
    elif not frozen:
        raise typer.BadParameter("the held-out years open only with --frozen (or use --rehearse)")
    else:
        name = {"US": "us", "IN": "in_all"}[market]
        slug = f"lockbox_{name}"
        signed = held_out.check_sign_off(base)
        extra = (
            f" Added rules checked: {held_out.check_added_rules(base)} (D-065)." if name == "in_all" else ""
        )
        earlier = held_out.earlier_runs(base, slug)
        if earlier and not again:
            raise typer.BadParameter(
                f"already opened in {earlier}; a second run needs --again with a logged reason"
            )
        o = held_out.OPENINGS[name]
        notes = (
            f"Pre-registration checked: SHA-256 {signed} equals the signed hash (D-063). Test years {o.first_year} to {o.end}, "
            f"data copy ends {o.end}. {('Run again: ' + again) if again else 'First and only run.'}{extra}"
        )
    if name != "dev":
        settings = held_out.settings_for(name, base)
        held_out.check_store(settings)
        use_settings(settings)
    with RunContext(phase="P19", purpose=f"lockbox {name} {market}", slug=slug, settings=settings, notes=notes,
                    data_cutoff=str(settings.params.DATA_CUTOFF)) as r:  # fmt: skip
        tab = lockbox.run(name, market, settings, r.dir, base.path("runs") / us_run if us_run else None)
        v = tab["verdicts"]
        r.log_metrics({f"{x.test}_{x.market}": round(float(x.diff), 4) for x in v.itertuples()})
        if frozen and not rehearse:
            r.log_metrics({"signed_hash_after_run": held_out.check_sign_off(base, need_clean=False)})
    typer.echo(
        v[["test", "market", "rows", "events", "value", "reference", "diff", "lo", "hi", "holds"]].to_string(
            index=False
        )
    )


models_app = typer.Typer(no_args_is_help=True, help="Forecast models (P17).")
app.add_typer(models_app, name="models")


@models_app.command("dev")
def models_dev_cmd(
    baseline_run: str = typer.Option(
        "20261222-165043_baselines_dev_v2", "--baseline-run", help="Run ID of `esw evaluate baselines-v2`."
    ),
) -> None:
    """P17: scorecards and challengers on the development folds of both markets, and their report."""
    from esw.models.report import write_report
    from esw.models.train import run

    settings = get_settings()
    with RunContext(
        phase="P17", purpose="forecast models on development folds", slug="models_dev", settings=settings
    ) as r:
        tab = run(settings, r.dir, settings.path("runs") / baseline_run)
        out = write_report(settings, r.dir, settings.path("reports") / "models", r.run_id)
        a = tab["against"]
        a = a[a["metric"].eq("pr_auc") & a["period"].eq("all") & a["horizon"].eq(5)]
        r.log_metrics(
            {
                "baseline_run": baseline_run,
                **{f"last_date_{m}": g["last_date"].max() for m, g in tab["info"].groupby("market")},
                **{f"pr_auc_{x.target}_{x.market}_{x.pool}": round(x.value, 4) for x in a.itertuples()},
            }
        )
    typer.echo(a[["target", "market", "pool", "reference", "value", "low", "high"]].to_string(index=False))
    typer.echo(out)


@app.command("prereg")
def prereg_cmd(
    baseline_run: str = typer.Option(..., "--baseline-run", help="Run ID of `esw evaluate baselines-v2`."),
    approval: str = typer.Option(
        "", "--approval", help="The user's approval; without it only a draft is written."
    ),
) -> None:
    """P16 T16.6: write Part A v2 of the pre-registration and print its SHA-256."""
    from esw.evaluation.prereg import write_part_a

    settings = get_settings()
    draft = not approval
    out = settings.path("config") / ("pre_registration_draft.md" if draft else "pre_registration.md")
    run_dir = settings.path("runs") / baseline_run
    h = write_part_a(settings, run_dir, out, approval or "pending", draft)
    typer.echo(f"{out}")
    typer.echo(f"SHA-256 {h}")


@app.command("prereg-b")
def prereg_b_cmd(
    models_run: str = typer.Option(..., "--models-run", help="Run ID of `esw models dev`."),
    approval: str = typer.Option("", "--approval", help="The user's approval; without it only a draft."),
) -> None:
    """P17 T17.7: draft or freeze Part B of the pre-registration and print the SHA-256."""
    from esw.evaluation.prereg_b import build

    st = get_settings()
    path, h = build(st, st.path("runs") / models_run, approval)
    typer.echo(f"{path}\nSHA-256 {h}")


@app.command("prereg-expl")
def prereg_expl_cmd(
    approval: str = typer.Option("", "--approval", help="The user's approval; without it only a draft."),
    two_parts: bool = typer.Option(
        True, "--two-parts/--one-part", help="Open the Indian held-out years in two parts."
    ),
) -> None:
    """P18 T18.5: draft or freeze the appendix of the pre-registration and print the SHA-256."""
    from esw.evaluation.prereg_expl import build

    path, h = build(get_settings(), two_parts, approval)
    typer.echo(f"{path}\nSHA-256 {h}")


explain_app = typer.Typer(
    no_args_is_help=True, help="Reasons, records, past cases and risks of every signal (P18)."
)
app.add_typer(explain_app, name="explain")


@explain_app.command("dev")
def explain_dev_cmd(
    models_run: str = typer.Option(
        "20261222-193050_models_dev", "--models-run", help="The frozen forecast run."
    ),
    reuse_points: bool = typer.Option(False, "--reuse-points", help="Skip the refit of the frozen cards."),
) -> None:
    """P18: explain every signal of the development years and check the cause tags against the incident list."""
    from esw.explain.build import run
    from esw.explain.reasons import template_hash
    from esw.explain.report import write_report

    settings = get_settings()
    with RunContext(
        phase="P18", purpose="explanations on development data", slug="explain_dev", settings=settings
    ) as r:
        tab = run(settings, settings.path("runs") / models_run, reuse_points)
        out = write_report(tab, settings, r.run_id)
        for k in ("agreement", "closest"):
            tab[k].to_csv(r.dir / f"{k}.csv", index=False)
        a = tab["agreement"].iloc[0]
        r.log_metrics(
            {"models_run": models_run, "templates": template_hash(), "incidents": int(a["incidents"]), "tags_agree": int(a["agree"]),
             "last_date_US": str(tab["y_US_all"]["date"].max().date()), "last_date_IN": str(tab["waterfall"]["date"].max().date())}
        )  # fmt: skip
    typer.echo(out)


value_app = typer.Typer(no_args_is_help=True, help="What the system is worth to Mirae (P20).")
app.add_typer(value_app, name="value")
VALUE_RUNS = ("20261222-193050_models_dev", "20261223-092953_lockbox_in_all")


@value_app.command("build")
def value_build_cmd(
    refit: bool = typer.Option(
        True, "--refit/--no-refit", help="Fit the breakdown cards of all years again (about 20 s)."
    ),
) -> None:
    """P20: premium call, market alarm, rupees overpaid and price chain: tables, pictures, one page and annex."""
    from esw.value import report, study

    settings = get_settings()
    with RunContext(phase="P20", purpose="business value", slug="value", settings=settings) as r:
        t = study.run(settings, [settings.path("runs") / n for n in VALUE_RUNS], refit)
        out = report.write(t, settings, r.dir, r.run_id)
        f = report.facts(t)
        r.log_metrics(
            {k: f[k] for k in ("calls", "events", "right", "mirae_calls", "overpaid", "given")}
            | {"alarm_false": int(f["ours"]["false"]), "same_as_exam": float(t["checks"]["value"].iloc[0])}
        )
    typer.echo(out)


@value_app.command("chain")
def value_chain_cmd(fund: str, start: str, end: str, picture: str = typer.Option("", "--picture")) -> None:
    """Why did this ETF move differently from the world price between two dates? For example: GOLDBEES 2026-01-29 2026-10-30."""
    from pathlib import Path

    from esw.evaluation import held_out
    from esw.value import price_chain as ch

    c = ch.between(ch.load(held_out.settings_for("in_all", get_settings()), fund), start, end)
    typer.echo(f"{fund}, {c['from']:%d %b %Y} to {c['to']:%d %b %Y}")
    for n, v in c["points"].items():
        typer.echo(f"{ch.NAMES[n].replace(chr(10), ' '):36s}{v:+8.2f}")
    typer.echo(f"{'ETF price, %':36s}{c['etf']:+8.2f}")
    if picture:
        ch.picture(c, f"{fund}, {c['from']:%d %b %Y} to {c['to']:%d %b %Y}", Path(picture))


# ---------------------------------------------------------------- P21: brief, dashboard, scorecard
@app.command("desk")
def desk_cmd(
    base: bool = typer.Option(False, "--base", help="Also rebuild the research part (up to DATA_CUTOFF)."),
) -> None:
    """P21: tables behind the brief and the dashboard (`data/desk/`) from the research and the live store. Downloads nothing."""
    from esw.brief import desk

    settings = get_settings()
    with RunContext(phase="P21", purpose="desk tables", slug="desk", settings=settings) as run:
        meta = desk.build(settings, base)
        run.log_metrics(meta)
    typer.echo(meta)


@app.command("brief")
def brief_cmd(
    day: str = typer.Option("", "--day", help="Evening (YYYY-MM-DD); empty = the last one."),
    since: str = typer.Option(
        "", "--since", help="Start of the second price chain; empty = end of last year."
    ),
    out: str = typer.Option("", "--out", help="Folder; empty = outputs/briefs and outputs/signals."),
) -> None:
    """P21: one-page brief, signal sheet and signal table of an evening, from the desk tables (`esw desk`)."""
    from pathlib import Path

    from esw.brief import desk, render

    settings = get_settings()
    files = render.write(desk.load(settings), day or None, since or None, settings, Path(out) if out else None)  # fmt: skip
    for p in files.values():
        typer.echo(p)


@app.command("daily")
def daily_cmd(
    update: bool = typer.Option(
        True, "--update/--no-update", help="Download the newest data and write the log first."
    ),  # fmt: skip
) -> None:
    """P21: everything of an evening: newest data and forward log, desk tables, brief, scorecard. The Windows task does the
    same through `scripts/daily_log.py`; do not start this while the task runs."""
    if update:
        monitors_cmd(asof="", update=True, rerun=False, refresh=True)
    desk_cmd(base=False)
    brief_cmd(day="", since="", out="")
    report_forward_cmd()


@report_app.command("forward")
def report_forward_cmd() -> None:
    """P21: how the lines of the live log did -> `reports/forward/scorecard.md`."""
    from esw.brief import desk, scorecard

    settings = get_settings()
    path, _ = scorecard.write(desk.load(settings), settings)
    typer.echo(path)


@report_app.command("final")
def report_final_cmd(
    pictures: bool = typer.Option(True, "--pictures/--no-pictures", help="Take the pictures of the dashboard again (25 s; needs Node and Chrome or Edge)."),
    pdf: bool = typer.Option(True, "--pdf/--no-pdf", help="Also print the PDF files."),
) -> None:  # fmt: skip
    """P22: two-page summary and final report with the figures of today -> `reports/final/`."""
    from esw.final import build

    for p in build.write(get_settings(), pictures, pdf).values():
        typer.echo(p)


if __name__ == "__main__":
    app()
