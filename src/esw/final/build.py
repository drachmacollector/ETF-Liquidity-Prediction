"""Fills the texts of P22 with the figures of the ledger and writes them to `reports/final/`.

| template | result |
|---|---|
| `summary.html.j2` | `Summary_2page.html`, `.pdf` |
| `report.md.j2` | `Technical_Report.md`, `.html`, `.pdf` |

A figure is asked for with `n("name")`, a table is put between `traced("name")` markers. While a text is filled, invisible
marks show which digits came from the ledger. Every other digit must be a date, a code name or a unit; otherwise the build
stops. So no figure can be typed by hand."""

from __future__ import annotations

import base64
import re
from pathlib import Path

import numpy as np
import pandas as pd
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markdown_it import MarkdownIt
from markupsafe import Markup

from esw.brief import evening as ev
from esw.config import Settings, get_settings
from esw.final import ledger as lg
from esw.final import pictures
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.value import price_chain as ch

HERE = Path(__file__).parent
A, B, C = "\ue000", "\ue001", "\ue002"  # private characters: begin, end of the name, end of the figure
MARK = re.compile(f"{A}[^{B}]*{B}|{C}")
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
PLAIN = re.compile("|".join([
    rf"\b\d{{1,2}}(?:(?:,| and| to) \d{{1,2}})* {MONTH}(?: \d{{4}})?", rf"\b{MONTH} \d{{4}}", r"\b(?:19|20)\d{2}(?:-\d{2}(?:-\d{2})?)?\b",  # dates
    r"\b\d{1,2}:\d{2} [AP]M\b", r"\bRs 1 lakh\b", r"\bRs 10 lakh\b", r"\bRs 100(?: crore)?\b",  # clock, units
    r"\b[A-Z][A-Za-z]{0,7}-?\d{1,3}\b", r"\b[a-z0-9_./-]*(?:_|/)[a-z0-9_./-]*\b", r"\bsha-?256\b", r"\b\d{8}-\d{6}_\w+",  # code names, files, runs
    r"^#{1,4} \d+(?:\.\d+)?\.? ", r"^\d+\. ", r"\bsections? \d+(?:\.\d+)?", r"\bpage \d of \d\b", r"\b\d{1,2}(?:st|nd|rd|th)\b", r"\b1, 3 (?:and|or) 5\b", r"\bDOI\b", r"\b[0-9a-f]{12}\b",  # numbering, horizons, hashes
]), re.M)  # fmt: skip


def clean(text: str) -> str:
    return MARK.sub("", text)


def used(text: str) -> list[str]:
    """Names of all figures and tables, in the order of the text."""
    return re.findall(f"{A}([^{B}]*){B}", text)


def untraced(text: str) -> list[str]:
    """Numbers that did not come from the ledger and are no date, code name or unit."""
    out, depth, i = [], 0, 0
    for m in MARK.finditer(text):  # keep only what stands outside all marks
        if depth == 0:
            out.append(text[i : m.start()])
        depth += -1 if m.group(0) == C else 1
        i = m.end()
    out.append(text[i:])
    t = "\u00a4".join(out)  # a sign for the figure, so that the words around it do not grow together
    t += " ".join(re.findall(r'(?:alt|aria-label|title)="([^"]*)"', t))  # words that only some readers see
    t = re.sub(r"(?s)<(style|script|svg)\b.*?</\1>|<!--.*?-->|<[^>]*>|```.*?```|`[^`]*`|\]\([^)]*\)", " ", t)
    t = PLAIN.sub(" ", t)
    return [t[max(0, m.start() - 30) : m.end() + 15].replace("\n", " ") for m in re.finditer(r"\d[\d,.]*", t)]


class Text:
    """One document while it is filled."""

    def __init__(self, led: lg.Ledger, html: bool):
        self.led, self.html = led, html

    def n(self, name: str) -> Markup:
        return Markup(f"{A}{name}{B}{self.led.figures[name].text}{C}")

    def table(self, name: str) -> pd.DataFrame:
        return self.led.tables[name][0]

    def traced(self, name: str, caller) -> Markup:
        if name not in self.led.tables and name not in self.led.figures:
            raise KeyError(name)
        return Markup(f"{A}{name}{B}{caller()}{C}")


OUTCOME = {"right": "right, a break followed", "false": "false", "same day": "break on the same day", "after a break": "only after a break", "open": "still open"}  # fmt: skip
QUESTIONS = [  # test, market, question; the main tests first
    (
        "H-CARRY",
        "IN",
        "Main test: is gold through the future, with the cash in T-bills, better than a gold ETF?",
    ),
    ("H-TRADE", "IN", "Main test: you hold a dear ETF, does changing to the future for 20 trading days pay?"),
    ("H-REV", "IN", "Main test: do we tell better than a simple table which gaps close within five days?"),
    (
        "H-DPREM",
        "IN",
        "Do we say better than a simple method how much an unusual gap changes? (joint error of a low, a middle and a high forecast)",
    ),
    (
        "H-BRK",
        "IN",
        "Do we warn of lasting breakdowns in India better than the simple method that was best before 2024?",
    ),
    ("H-BRK", "US", "The same in the US"),
    ("H-BASIS", "IN", "Can we tell which MCX mispricing closes the next day?"),
    ("H-BASIS", "US", "The same for COMEX"),
    ("H-SIMPLE", "IN", "Does trading every 2% gap pay?"),
    ("H-SELECT", "IN", "Does our rule pick better trades than every 2% gap?"),
    ("H-FUND", "IN", "Does the daily metal-or-future rule beat holding metal?"),
    ("H-WHERE", "IN", "Are gold and silver ETFs easier to forecast than other Indian funds?"),
    ("H-L1", "IN", "Can we forecast the price in India against import cost?"),
    ("H-EXPL", "both", "Do our cause tags match the list of incidents?"),
    ("H-FUND-2", "added", "Added: does the calmer gold rule beat holding metal, from July 2025 on?"),
    ("H-TRADE-2", "added", "Added: does the dear-ETF trade pay in gold alone, from July 2025 on?"),
]


def tests_table(led: lg.Ledger) -> list[list[str]]:
    """The tests fixed beforehand, one row each: name, question, result with range, met or not."""
    v = led.tables["verdicts"][0].set_index(["test", "market"])
    a = led.tables["added"][0].query("judged == True").set_index("test")
    rs = lambda x: lg.gain(10 * x)  # noqa: E731
    out = []
    for test, market, question in QUESTIONS:
        r = a.loc[test] if market == "added" else v.loc[(test, market)]
        x = r["value"] if market == "added" else r["diff"]
        if test in ("H-CARRY", "H-FUND", "H-FUND-2"):
            text = f"{lg.signed(x)}% a year ({lg.signed(r['lo'])} to {lg.signed(r['hi'])})"
        elif test in ("H-TRADE", "H-SIMPLE", "H-SELECT", "H-TRADE-2"):
            text = f"{rs(x)} a trade on Rs 1 lakh ({rs(r['lo'])} to {rs(r['hi'])})"
        elif test == "H-DPREM":
            text = f"error {lg.share(x)} smaller ({lg.share(r['lo'])} to {lg.share(r['hi'])})"
        elif test == "H-EXPL":
            text = f"{r['events']:.0f} of {r['rows']:.0f} right"
        else:
            text = f"{r['value']:.3f} against {r['reference']:.3f}, difference {lg.signed(r['diff'], 3)} ({lg.signed(r['lo'], 3)} to {lg.signed(r['hi'], 3)})"
        out.append([f"{test}{' ' + market if test in ('H-BRK', 'H-BASIS') else ''}", question, text, "**yes**" if r["holds"] in (True, "True") else "no"])  # fmt: skip
    if (
        len(out) != led.figures["tests_all"].value
        or sum(r[3] == "**yes**" for r in out) != led.figures["tests_met"].value
    ):
        raise ValueError("the table of tests does not match the stored verdicts")
    return out


def chain_rows(t: pd.DataFrame) -> list[list[str]]:
    """Price chain per period, rounded so that the printed links add up to the printed total."""
    rows = []
    for _, r in t.iterrows():
        v, total = ev.rounded(
            {"etf": r["ETF %"], "points": {k: r[n.replace("\n", " ")] for k, n in ch.NAMES.items()}}
        )
        rows.append(
            [
                f"{ev.date(r['from'])} to {ev.date(r['to'])}",
                *[lg.signed(x) for x in v.values()],
                f"**{lg.signed(total)}**",
            ]
        )
    return rows


def _data(path: Path, kind: str) -> str:
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def _env(led: lg.Ledger, html: bool, pics: Path) -> Environment:
    e = Environment(loader=FileSystemLoader(HERE / "templates"), undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True, autoescape=False)  # fmt: skip
    t = Text(led, html)
    live = any(led.figures[k].value for k in ("live_in_time", "live_late", "live_missing"))
    e.globals.update(led_live=live, n=t.n, table=t.table, traced=t.traced, disclaimer=DISCLAIMER, day=lambda x: ev.date(x).replace(" ", "\u00a0"), source=lambda k: led.figures[k].source.replace(f"runs/{led.figures['value_run'].text}/", "V/").replace(f"runs/{led.figures['exam_run'].text}/", "X/"), chain_rows=chain_rows, tests=lambda: tests_table(led),
                     outcome=lambda r: OUTCOME[r["outcome"]] + ("" if pd.isna(r["days to the break"]) else f", after {r['days to the break']:.0f} trading days"),
                     pic=lambda name: _data(pics / f"{name}.png", "image/png"),
                     font=lambda: _data(HERE / "assets" / "HankenGrotesk-latin.woff2", "font/woff2"))  # fmt: skip
    e.filters.update(
        whole=lg.whole, share=lg.share, bp=lambda x, d=1: "" if pd.isna(x) else f"{x / 100:.{d}f}", tens=lg.tens, signed=lg.signed, gain=lg.gain,
        dec=lambda x, d=1: "" if pd.isna(x) else f"{x:,.{d}f}",
    )  # fmt: skip
    return e


# ---------------------------------------------------------------- report: Markdown -> page
def report_page(text: str, css: str, title: str) -> str:
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    body = md.render(text)
    body = re.sub(r"<table>", '<div class="wide"><table>', body).replace("</table>", "</table></div>")
    return f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{css}</style></head><body><main>{body}</main></body></html>\n'  # fmt: skip


# ---------------------------------------------------------------- everything
def traceability(led: lg.Ledger, texts: dict[str, str]) -> pd.DataFrame:
    """One row per figure or table and document: printed, exact, file, place, and where it stands."""
    rows = []
    for doc, text in texts.items():
        where: dict[str, list[str]] = {}
        part, parts = "", re.split(r"(?=<section\b)|(?m:^(?=#{1,3} ))", text)
        for p in parts:
            h = re.search(r"<h[12][^>]*>(.*?)</h[12]>|^#{1,3} ([^\n]+)$", clean(p), re.S | re.M)
            part = re.sub(r"<[^>]+>|\s+", " ", (h.group(1) or h.group(2))).strip() if h else part
            for name in used(p):
                seen = where.setdefault(name, [])
                if part not in seen:
                    seen.append(part)
        for name, at in where.items():
            if name in led.figures:
                f = led.figures[name]
                exact = f"{f.value:.10g}" if isinstance(f.value, float | np.floating) else str(f.value)
                rows.append([doc, " | ".join(at), name, f.text, exact, f.source, f.place, f.note])
            else:
                _, source, place = led.tables[name]
                rows.append([doc, " | ".join(at), name, "table", "", source, place, ""])
    return pd.DataFrame(
        rows, columns=["document", "where", "figure", "printed", "exact", "source", "place", "note"]
    )


def fill(led: lg.Ledger, pics: Path) -> dict[str, str]:
    """The two texts with their marks still in."""
    names = {"Summary_2page.html": "summary.html.j2", "Technical_Report.md": "report.md.j2"}  # fmt: skip
    return {k: _env(led, k.endswith(".html"), pics).get_template(v).render() for k, v in names.items()}


def check(texts: dict[str, str]) -> None:
    for k, t in texts.items():
        if bad := untraced(t):
            raise ValueError(f"{k}: numbers that do not come from the ledger: {bad[:8]}")
        assert_output_ok(clean(t))
        words = re.sub(r"(?s)<(style|script)\b.*?</\1>|<[^>]+>|data:[^\"')]+", " ", clean(t))
        if re.search(r"\bnan\b|-0\.0%|\{\{|\bNone\b", words):
            raise ValueError(f"{k}: an empty figure in the text")


def write(settings: Settings | None = None, take_pictures: bool = True, make_pdf: bool = True, out: Path | None = None) -> dict[str, Path]:  # fmt: skip
    settings = settings or get_settings()
    out = out or settings.path("reports") / "final"
    pics = settings.path("reports") / "final" / "pictures"
    out.mkdir(parents=True, exist_ok=True)
    if take_pictures:
        pictures.take(settings, pics)
    led = lg.build(settings)
    texts = fill(led, pics)
    check(texts)
    files = {}
    keep = lambda t: re.sub(r"\bRs (?=\d)", "Rs\u00a0", t.replace("-Rs ", "\u2011Rs "))  # noqa: E731  an amount is not torn apart at the end of a line
    for k, t in texts.items():
        files[k] = out / k
        files[k].write_text(
            keep(clean(t)) if k.endswith(".html") else clean(t), encoding="utf-8", newline="\n"
        )
    css = (HERE / "templates" / "report.css").read_text(encoding="utf-8").replace("FONT", _data(HERE / "assets" / "HankenGrotesk-latin.woff2", "font/woff2"))  # fmt: skip
    page = report_page(
        keep(clean(texts["Technical_Report.md"])), css, "Gold and silver ETFs in India: final report"
    )
    page = re.sub(r'src="pictures/([\w.-]+)\.png"', lambda m: f'src="{_data(pics / (m[1] + ".png"), "image/png")}"', page)  # fmt: skip
    files["Technical_Report.html"] = out / "Technical_Report.html"
    files["Technical_Report.html"].write_text(page, encoding="utf-8", newline="\n")
    t = traceability(led, texts)
    files["traceability"] = out / "traceability.csv"
    t.to_csv(files["traceability"], index=False, lineterminator="\n")
    if make_pdf:
        pages = {files[k + ".html"]: out / f"{k}.pdf" for k in ("Summary_2page", "Technical_Report")}  # fmt: skip
        pictures.pdf(settings, pages)
        files |= {p.name: p for p in pages.values()}
    return files
