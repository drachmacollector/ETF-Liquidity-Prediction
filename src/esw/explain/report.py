"""P18: `reports/explain/explain_dev_report_v2.md`, written from the tables of `esw.explain.build.run`."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from esw.config import Settings
from esw.evaluation import metrics
from esw.explain import forecasts, tags, validate
from esw.explain.reasons import templates
from esw.reporting.wording import DISCLAIMER, assert_output_ok

NAMES = {"rev_IN_core": "India, gold and silver", "rev_IN_other": "India, other funds", "rev_US_core": "US, commodity funds",
         "rev_US_other": "US, other funds", "y_IN_all": "India", "y_US_all": "US"}  # fmt: skip


def _md(t: pd.DataFrame, digits: int = 0) -> str:
    return t.to_markdown(index=False, floatfmt=f".{digits}f")


def _quote(text: str) -> str:
    return "\n".join(f"> {x}  " for x in text.split("\n"))


def _low(x: str) -> str:
    return x[0].lower() + x[1:]


def _pct(x: float) -> str:
    return "" if pd.isna(x) else f"{x:.0%}" if x >= 0.1 or x == 0 else f"{x:.1%}"


def with_points_tag(r: dict) -> dict[str, pd.DataFrame]:
    """Evidence tables with the tag of the points rule where a breakdown forecast exists."""
    out = {}
    for m, e in r["evidence"].items():
        x = r[f"y_{m}_all"][["instrument_id", "date", "points_tag"]]
        out[m] = e.merge(x, on=["instrument_id", "date"], how="left")
    return out


def closing_records(r: dict) -> pd.DataFrame:
    rows = []
    for k in ("rev_IN_core", "rev_IN_other"):
        d = r[k][r[k]["y"].notna()]
        b = forecasts.band(d["p_h5"].to_numpy())
        for j, (*_, name) in enumerate(forecasts.BANDS):
            x = d[b == j]
            late = x[x["role"].eq("confirmation")]
            rows.append({"funds": NAMES[k], "forecast": name, "cases": len(x), "closed": _pct(x["y"].mean()),
                         "cases 2021 to 2023": len(late), "closed 2021 to 2023": _pct(late["y"].mean())})  # fmt: skip
    return pd.DataFrame(rows)


def warning_records(r: dict) -> pd.DataFrame:
    rows = []
    for k in ("y_IN_all", "y_US_all"):
        d = r[k][r[k]["y"].notna()]
        for lev in ("HIGH", "WATCH", "normal"):
            x = d[d["level"].eq(lev)]
            late = x[x["role"].eq("confirmation")]
            rows.append({"market": NAMES[k], "level": lev, "fund-days": len(x), "breakdown within 5 days": _pct(x["y"].mean()),
                         "fund-days, last 3 years": len(late), "breakdown, last 3 years": _pct(late["y"].mean())})  # fmt: skip
    return pd.DataFrame(rows)


def similar_days(r: dict) -> pd.DataFrame:
    """Do the 20 most similar past days say anything the forecast does not?"""
    rows = []
    for k in ("rev_IN_core", "rev_IN_other"):
        d = r[k][r[k]["y"].notna() & r[k]["similar_closed"].notna()]
        share = d["similar_closed"] / 20
        rows.append(
            {"funds": NAMES[k], "days": len(d), "average, similar days": _pct(share.mean()), "closed": _pct(d["y"].mean()),
             "closest day had the same outcome": _pct((d["case_closed"] == d["y"]).mean()),
             "ranking of the forecast": metrics.roc_auc(d["y"], d["p_h5"]), "ranking of the similar days": metrics.roc_auc(d["y"], share)}
        )  # fmt: skip
    return pd.DataFrame(rows)


def tag_shares(r: dict) -> pd.DataFrame:
    """How often each cause is named: all days, days with an unusual gap, days with a warning."""
    say, out = templates()["tags"], {}
    for m, name in (("IN", "India"), ("US", "US")):
        y = r[f"y_{m}_all"]
        gap = pd.concat([r[f"rev_{m}_core"], r[f"rev_{m}_other"]])
        for what, x in (("all days", y), ("unusual gap", gap), ("warning", y[y["level"].ne("normal")])):
            out[f"{name}, {what}"] = x["tag"].value_counts(normalize=True)
    t = pd.DataFrame(out).reindex([*tags.FAMILIES, tags.NONE]).fillna(0).map(_pct)
    t.insert(0, "cause", [say[k] for k in t.index])
    return t


def pick_examples(r: dict) -> dict[str, str]:
    """The last signal of each kind in the development years: a fixed rule, not picked by how it ended."""
    full = forecasts.full_text
    g, d = r["gold"], r["dear"]
    b = r["rev_IN_core"]
    y = r["y_IN_all"]
    big = b[b["instrument_id"].eq(b["instrument_id"].value_counts().idxmax())]
    warn = y[y["level"].eq("HIGH") & y["tier"].eq("core")]
    dear = d[d["group"].eq("IN_GOLD") & d["order"].eq("Rs 10 lakh")]
    return {
        "Metal or futures?": full(g[g["signal"].eq("futures")].iloc[-1]),
        "The ETF you hold is dear": full(dear.iloc[-1]),
        "Will the gap close?": full(big.sort_values("date").iloc[-1]),
        "Is a breakdown coming?": full(warn.sort_values("date").iloc[-1]),
    }


def cases(r: dict, lib_start: pd.DataFrame) -> list[tuple[str, str]]:
    """Five well-known development cases: what the explanations said, in the first days of each."""
    say, by = templates()["tags"], lib_start.set_index("incident_id")

    def tag(i):
        x = by.loc[i]
        second = f', then "{_low(say[x["second"]])}"' if x["second"] != tags.NONE else ""
        return f'"{say[x["tag"]]}"{second} (listed cause: "{_low(say[x["cause"]])}")'

    w = r["waterfall"]
    g = w[w["text"].str.startswith("GOLDBEES, 29 Oct 2013")]["text"]
    e = r["evidence"]["US"]
    uso = e[e["instrument_id"].eq("US:USO") & e["date"].between("2016-01-15", "2016-02-15")]
    share = uso["tag"].value_counts(normalize=True)
    return [
        ("UNG 2009: the fund ran out of shares it was allowed to issue", tag("INC-US-2009-UNG")
         + ". Right: the stop itself is a dated public notice."),
        ("Taper tantrum 2013: bond funds below NAV", tag("INC-US-2013-TAPER")
         + ". Half right: trading costs jumped first, the outdated NAV came second."),
        ("India 2013: gold import curbs", tag("INC-IN-2013-GOLD") + ". Wrong at the start: the metal got scarce slowly. The price "
         "chain shows the cause better than the tag: \n\n" + _quote(g.iloc[0] if len(g) else "no complete price chain that day")),
        ("Oil early 2016: steep futures curve, USO", "Not in the incident list, because the fund stayed close to its NAV. Tags in the "
         "four weeks: " + ", ".join(f"\"{_low(say[k])}\" {v:.0%}" for k, v in share.items()) + "."),
        ("Autumn 2008: bond funds below NAV", tag("INC-US-2008-BOND") + ". Half right: a market-wide shock made the NAVs outdated."),
    ]  # fmt: skip


def write_report(r: dict, settings: Settings, run_id: str) -> Path:
    ev = with_points_tag(r)
    start = validate.incident_tags(ev, r["incidents"], r["days"], "start")
    before = validate.incident_tags(ev, r["incidents"], r["days"], "before")
    rules = {
        "tag": "rarest evidence (used)",
        "points_rule": "card points (first plan)",
        "largest_swing_rule": "largest swing (simple rule)",
    }
    agree = pd.DataFrame(
        [{"window": w, "rule": name} | validate.agreement(t["cause"], t[k]) for w, t in (("first 5 days", start), ("5 days before", before))
         for k, name in rules.items()]
    )  # fmt: skip
    a = agree.iloc[0]
    either = int(((start["cause"] == start["tag"]) | (start["cause"] == start["second"])).sum())
    near, near_sum = validate.analogue_agreement(start)
    say = templates()["tags"]
    shown = start[["name", "cause", "tag", "second", "points_rule"]].copy()
    for c in ("cause", "tag", "second", "points_rule"):
        shown[c] = shown[c].map(say).fillna("macro (not a listed cause)")
    closing, warning, sim = closing_records(r), warning_records(r), similar_days(r)
    gold, dear, story = r["gold"], r["dear"], r["waterfall"]
    absent = r["incidents"].loc[~r["incidents"]["incident_id"].isin(start["incident_id"]), "name"].tolist()
    ex = pick_examples(r)
    high = warning[warning["level"].eq("HIGH")].set_index("market")["breakdown within 5 days"]
    n_reasons = sum(len(r[k]) for k in r if k.startswith(("rev_", "y_", "lp_", "bas_")))
    text = "\n".join([
        "# Every signal explains itself: check on the development years (P18)",
        "",
        f"*{DISCLAIMER}* Development data only: US to 2019, India to 2023. Built by `esw explain dev`, run `{run_id}`.",
        "",
        "## 1. In short",
        "",
        f"- **Done:** {n_reasons:,} forecasts, {len(gold):,} days of the gold rule, {len(dear):,} dear-ETF signals and {len(story):,} price-chain "
        "texts explain themselves. Each signal has reasons, its record up to that day, the closest past case and the main risk.",
        f"- **Cause tags are a hint, not proof.** They named the listed cause in {a['agree']} of {a['incidents']} incidents. Always naming the "
        f"most common cause gets {a['always the most common']:.0%}. With the second cause counted too: {either} of {a['incidents']}.",
        f"- **The first plan for the tags failed:** {agree.iloc[1]['agree']} of {a['incidents']}. The cards hold no signal for blocked units.",
        f"- **Closest incident:** the same cause in {near_sum['same cause']} of {near_sum['compared']} cases, "
        f"{near_sum['expected by luck']:.1f} expected by luck. Too few to conclude.",
        f"- **US warnings say little:** a breakdown followed on {high['US']} of HIGH days in US funds, against {high['India']} in India. "
        "Show US warnings as background only.",
        "",
        "## 2. What a signal looks like",
        "",
        "The last signal of each kind in the development years. Picked by this rule, not by how it ended.",
        "",
        *[f"**{k}** ({_when(r, k)})\n\n{_quote(v)}\n" for k, v in ex.items()],
        "## 3. How often the signals were right",
        "",
        "**Will the gap close by half within 5 days?**",
        "",
        _md(closing),
        "",
        "**Is a lasting breakdown coming?**",
        "",
        _md(warning),
        "",
        "The gold rule and the dear-ETF trade: `reports/trading/gold_switch_dev.md` section 5 and `money_rules_dev.md` section 2. The texts "
        "count only contracts and trades that had ended before the day.",
        "",
        "## 4. The closest past days",
        "",
        "For each unusual gap the 20 most similar earlier days (same side, at least 20 trading days back). `ranking`: 0.5 = guessing, 1 = "
        "perfect.",
        "",
        _md(sim, 2),
        "",
        "The similar days are an illustration. The forecast decides.",
        "",
        "## 5. Cause tags against the incident list (H-EXPL)",
        "",
        "The rule was written down and saved before this comparison. It was not changed afterwards.",
        "",
        _md(agree, 2),
        "",
        "`chance of this by luck`: below 0.05 would count as agreement. The first line is the measure of H-EXPL.",
        "",
        "First 5 days, incident by incident:",
        "",
        _md(shown.rename(columns={"name": "incident", "cause": "listed cause", "second": "second cause", "points_rule": "card points"})),
        "",
        f"Without data for the funds: {', '.join(absent) or 'none'}. The causes in the list were set and reviewed by AI (D-036).",
        "",
        "How often each cause is named:",
        "",
        _md(tag_shares(r)),
        "",
        "## 6. The closest past incident",
        "",
        "Each incident against those the public knew before it began.",
        "",
        _md(near, 2),
        "",
        "## 7. Five cases read one by one",
        "",
        *[f"**{k}.** {v}\n" for k, v in cases(r, start)],
        "## 8. Limits",
        "",
        "- Ten incidents cannot prove a tag rule. The held-out years add eleven, with more kinds of causes. There 7 of 11 must agree to pass.",
        "- A reason says what moved the forecast, not what caused the gap.",
        "- The record of a young signal rests on few cases; below 20 forecasts, 5 trades or 5 contracts no figure is shown.",
        "- The saving in the gold text rests on assumed trading costs; the price of metal for a large buyer is still open (F39).",
        "",
    ])  # fmt: skip
    assert_output_ok(text)
    out = settings.path("reports") / "explain" / "explain_dev_report_v2.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    r["agreement"], r["closest"] = agree, near
    return out


def _when(r: dict, title: str) -> str:
    g, d, b, y = r["gold"], r["dear"], r["rev_IN_core"], r["y_IN_all"]
    d = d[d["group"].eq("IN_GOLD") & d["order"].eq("Rs 10 lakh")]
    top = b["instrument_id"].value_counts().idxmax()
    day = {
        "Metal or futures?": g.loc[g["signal"].eq("futures"), "date"].max(), "The ETF you hold is dear": d["date"].max(),
        "Will the gap close?": b.loc[b["instrument_id"].eq(top), "date"].max(),
        "Is a breakdown coming?": y.loc[y["level"].eq("HIGH") & y["tier"].eq("core"), "date"].max(),
    }[title]  # fmt: skip
    return f"{pd.Timestamp(day):%d %b %Y}"
