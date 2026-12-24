"""Results of P25 as one internal page: `python -m esw.screen.report` writes `reports/screen/screen_tests.md`. Every figure comes from the
tables of `esw.screen.run`."""

from __future__ import annotations

import json

import pandas as pd

from esw.config import Settings, get_settings
from esw.reporting.wording import DISCLAIMER, assert_output_ok
from esw.screen import cases
from esw.screen.run import RULE_HASH

OUT = "reports/screen/screen_tests.md"
FIRST_RUN = "20261224-101251_screen"
METHOD = {"correction": "plain correction, version chosen", "card again": "the card learned again", "metals apart": "gold and silver learned apart", "size and age": "table by size and age"}  # fmt: skip
TABLES = ("cases", "breakdowns", "checks", "alarm", "choice", "after_events_tense", "after_events_calm", "after_versions", "after_errors", "after_by_metal")  # fmt: skip


def md(rows) -> str:
    return pd.DataFrame(rows).to_markdown(index=False, disable_numparse=True)


def pct(v: float, d: int = 0) -> str:
    return "" if pd.isna(v) else f"{v:.{d}f}%"


def load(s: Settings) -> dict:
    d = s.path("derived") / "screen"
    t = {n: pd.read_parquet(d / f"{n}.parquet") for n in TABLES}
    return t | {"summary": json.loads((d / "summary.json").read_text(encoding="utf-8"))}


def followed(x: pd.DataFrame, by: str, names: dict) -> list[dict]:
    rows = []
    for m in ("gold", "silver"):
        for lev in ("HIGH", "WATCH"):
            for k, name in names.items():
                g = x[x["metal"].eq(m) & x["level"].eq(lev) & x[by].eq(k)]
                rows.append({"metal": m, "level": lev, "when": name, "cases": len(g), "the card said": pct(100 * g["p"].mean()), "followed": int(g["y"].sum()), "true": pct(100 * g["y"].mean()), "without an old NAV": int(g["y_real"].sum())})  # fmt: skip
    return rows


def main_table(t: dict) -> str:
    v, rows = t["summary"]["marks"], []
    run = get_settings().path("runs") / t["summary"]["run"]
    for key, name in {"day": "plain correction, version chosen, known on the day", **{f"left: {k}": f"{n}, stretch left out" for k, n in METHOD.items()}}.items():  # fmt: skip
        f = key.replace(": ", "_").replace(" ", "_")
        off = pd.read_csv(run / f"said_true_{f}.csv").set_index(["metal", "tense"])
        w = pd.read_csv(run / f"storm_breakdowns_{f}.csv")
        cell = lambda m, k, o=off: f"{o.at[(m, k), 'said']:.0f} / {o.at[(m, k), 'true']:.0f}"  # noqa: E731
        rows.append({"version": name, "gold calm": cell("gold", False), "gold tense": cell("gold", True), "silver calm": cell("silver", False), "silver tense": cell("silver", True), "false evenings": f"{v[key]['today']['false']} → {v[key]['new']['false']}",
                     "false warnings": f"{v[key]['today']['false_spells']} → {v[key]['new']['false_spells']}", "storm breakdowns warned": f"{int((w['today'] > 0).sum())} → {int((w['new'] > 0).sum())} of {len(w)}"})  # fmt: skip
    return md(rows)


def events(e: pd.DataFrame, metal: str) -> str:
    e = e[e["event"].str.startswith(metal)]
    return md([{"evenings": f"{r.first:%d %b %Y}" + ("" if r.first == r.last else f" to {r.last:%d %b %Y}"), "cases at HIGH": r.evenings, "the card said": pct(r.p), "corrected": pct(r.corr), "true": pct(r.true)} for r in e.rename(columns={"calm and tense": "corr"}).itertuples()])  # fmt: skip


def page(s: Settings) -> str:
    t = load(s)
    x, b, chk, al, ch, m = t["cases"], t["breakdowns"], t["checks"].set_index("check"), t["alarm"], t["choice"].set_index("version"), t["after_by_metal"]  # fmt: skip
    st = b[cases.in_storm(b["onset"])]
    n = lambda metal, lev, col=None, k=None: x[x["metal"].eq(metal) & x["level"].eq(lev) & (x[col].eq(k) if col else True)]  # noqa: E731  # fmt: skip
    sc, ss, g = n("silver", "HIGH", "tense", False), n("silver", "HIGH", "tense", True), n("gold", "HIGH")
    sw, sn = n("silver", "WATCH", "tense", True), n("silver", "NORMAL", "tense", True)
    v2 = t["after_versions"].set_index(["version", "tested"])
    day, left = (v2.loc[("calm and tense", k)] for k in ("known on the day", "stretch left out"))
    f = lambda ver, metal, years="2024 to 2026": m[m["version"].eq(ver) & m["metal"].eq(metal) & m["years"].eq(years)].iloc[0]  # noqa: E731  # fmt: skip
    tense, calm = t["after_events_tense"], t["after_events_calm"]
    si = tense[tense["event"].str.startswith("silver")]
    err = t["after_errors"].set_index(["version", "tested", "cases"])
    e = err.loc[("calm and tense", "stretch left out", "all")]
    ca = err.loc[("calm and tense against card again", "stretch left out", "all")]
    old = {k: (f(k, "gold", "2016 to 2023"), f(k, "silver", "2016 to 2023")) for k in ("p", "calm and tense")}
    a = lambda ver, y: al[al["version"].eq(ver) & al["years"].eq(y)].iloc[0]  # noqa: E731
    two = t["checks"].set_index("check").loc["two, all years"]
    marks = t["summary"]["marks"]["day"]["met"]
    say = {True: "met", False: "**not met**"}
    out = f"""# Can the chances of the risk screen be made honest? (P25)

Internal page, made by `python -m esw.screen.report` from run `{t["summary"]["run"]}`. Rule and marks were written down before the result: `config/screen_rule.md` (sha256 `{RULE_HASH[:12]}…`, D-095). The years 2024 to 2026 had been seen before, so this is a second look and no exam.

One case = one gold or silver ETF on one evening, 2024 to 3 November 2026. "Followed" = a lasting breakdown of this fund began within 5 trading days. "Tense" = the market alarm of that metal stood at PRESSURE or ALARM; "calm" = it did not. Storms = October 2025, January and February 2026.

## In short

1. **None of the three marks is met.** Honest chances: {say[marks["honest"]]}. Half the false alarms: {say[marks["half the false alarms"]]}. No storm warning lost: {say[marks["no warning lost"]]}.
2. **Silver: look at the market first.** HIGH in a calm market was followed by a breakdown in {int(sc["y"].sum())} of {len(sc)} cases, in a tense one in {int(ss["y"].sum())} of {len(ss)}. In a tense market also WATCH ({int(sw["y"].sum())} of {len(sw)}) and even NORMAL ({int(sn["y"].sum())} of {len(sn)}) were often followed by one. This is a count of what happened, and most of it is two storms.
3. **Gold: HIGH has meant little since 2024:** {int(g["y"].sum())} of {len(g)} cases, {int(g["y_real"].sum())} without the old NAV of 1 February 2026. The years before 2024 did not show this: {int(f("p", "gold", "2016 to 2023")["right"])} of {int(f("p", "gold", "2016 to 2023")["evenings"])} came true then.
4. **No version halves the false alarms and keeps the storm warnings.** Whoever keeps the warnings keeps most of the false alarms.
5. A version with calm and tense apart keeps every warning and is nearer to the truth in silver. It was picked **after** its result was seen, so it is on trial in a live log and proves nothing yet.

## 1. How often a breakdown followed

By market state, as known on the evening:

{md(followed(x, "tense", {False: "calm", True: "tense"}))}

By date (the storms are known only afterwards):

{md(followed(x, "storm", {False: "outside the storms", True: "in the storms"}))}

"Without an old NAV" leaves out breakdowns that last three days only because one of the days had an old NAV (mostly Sunday, 1 February 2026, when London was closed). {int((~b["real"] & b["onset"].ge("2024")).sum())} of the {int(b["onset"].ge("2024").sum())} breakdowns since 2024 are of this kind, {int((~b["real"] & b["onset"].ge("2024") & b["metal"].eq("gold")).sum())} of them in gold.

## 2. The versions against the marks

"17 / 3" = said 17%, true 3%, on evenings at HIGH of today's card; honest means at most 5 points apart. "213 → 193" = today, then the new version. False = outside the storms and no breakdown followed; a false warning is one fund on neighbouring evenings.

{main_table(t)}

- **The choice on old years.** On 2016 to 2023 the program had to choose one of six versions. It took the one without the market state, with an error of {ch.at["none, all years", "log error x 1000"]:.0f} against {ch.at["two, all years", "log error x 1000"]:.0f} for the one with it: hardly a difference, and nearly all of these cases are gold. By the same score today's card had {ch.at["frozen card", "log error x 1000"]:.0f}, so by this score the correction was not better there either.
- **Why it fails in the first silver storm.** Before October 2025 silver at HIGH had almost never been right, so an honest count said {si.loc[si["first"].dt.month.isin([9, 10]), "corrected"].iloc[0]:.0f}% just when the breakdowns came, and true was {si.loc[si["first"].dt.month.isin([9, 10]), "true"].iloc[0]:.0f}%. {st["fund"].size - int((pd.read_csv(s.path("runs") / t["summary"]["run"] / "storm_breakdowns_day.csv")["new"] > 0).sum())} of {len(st)} storm breakdowns would have had no HIGH before them; with today's card it is {int(len(st) - chk.at["main", "warned today"])}.
- **Learning the card again**, with the storms among its lessons, keeps the warnings but says as much too high as today in gold. By the rule it does not replace the correction.

## 3. The version with calm and tense apart (picked after the result)

This is close to what the plan had described. Known on the day it is off by {day["silver calm"]:.0f} points in calm silver and {abs(day["silver tense"]):.0f} in tense silver, warns of {int(day["warned"])} storm breakdowns instead of {int(day["warned today"])}, and gives {int(day["false evenings"])} false evenings instead of {int(two["false today"])}, but {int(day["false warnings"])} false warnings instead of {int(two["false warnings today"])}. In gold it is off by {day["gold calm"]:.0f} and {day["gold tense"]:.0f} points. With the tested stretch left out its squared error is {-e["difference"]:.1f} thousandths smaller than that of today's card (range {-e["high"]:.1f} to {-e["low"]:.1f}) and {-ca["difference"]:.1f} smaller than that of the card learned again ({-ca["high"] + 0.0:.2f} to {-ca["low"]:.2f}).

**The good average in tense silver is luck.** One event after the other, evenings at HIGH:

{events(tense, "silver")}

It said between {si["calm and tense"].min():.0f}% and {si["calm and tense"].max():.0f}%; true was between {si["true"].min():.0f}% and {si["true"].max():.0f}%, and never what was said. In {int((si["followed"] == 0).sum())} of {len(si)} tense spells of silver nothing followed. **In a calm market** the picture is steadier: {int((calm.loc[calm["event"].str.startswith("silver"), "followed"] > 0).sum())} of {int(calm["event"].str.startswith("silver").sum())} silver spells were followed by a breakdown.

**What it costs in older years, 2016 to 2023:** gold breakdowns warned at HIGH {int(old["p"][0]["warned"])} → {int(old["calm and tense"][0]["warned"])} of {int(old["p"][0]["breakdowns"])}, false evenings {int(old["p"][0]["false"])} → {int(old["calm and tense"][0]["false"])}.

## 4. One thing changed at a time

Points too high (+) or too low (-) on evenings at HIGH; the rest as above.

{md([{"check": k, **{c: f"{round(r[c]) + 0:+d}" for c in ("gold calm", "gold tense", "silver calm", "silver tense")}, "false evenings": f"{int(r['false today'])} → {int(r['false new'])}", "false warnings": f"{int(r['false warnings today'])} → {int(r['false warnings new'])}", "storm breakdowns warned": f"{int(r['warned today'])} → {int(r['warned new'])}"} for k, r in chk.iterrows()])}

"none" = without the market state, "two" = calm and tense; the years are the memory. Three years of memory and calm and tense apart come nearest to honest and to half the false alarms, and lose {int(chk.at["two, 3 years", "warned today"] - chk.at["two, 3 years", "warned new"])} of {int(chk.at["two, 3 years", "warned today"])} storm warnings.

## 5. The market alarm

{md([{"rule": r["version"], "years": r["years"], "times on": r["times on"], "right": r["right"], "with or after a break": r["same day"] + r["after a break"], "false": r["false"], "breaks warned": f"{r['warned']} of {r['breaks']}"} for _, r in al.iterrows()])}

No version meets its mark (at most half of the false alarms, nothing lost). Waiting for a second evening of ALARM takes the false ones from {a("today's rule", "2024 to 2026")["false"]} to {a("ALARM two evenings", "2024 to 2026")["false"]} since 2024 and would have lost {a("today's rule", "2014 to 2023")["warned"] - a("ALARM two evenings", "2014 to 2023")["warned"]} of {a("today's rule", "2014 to 2023")["warned"]} warned breaks before. Today's rule stays.

## 6. What follows

- The frozen card, its levels and the evening log stay as they are.
- The dashboard says beside a level how often it came true for this metal in a calm and in a tense market.
- The chance with calm and tense apart is written into its own log every evening (`docs/operations/SCREEN_LOG.md`). No further versions are tried.

## 7. Limits

- Two storms. Every percentage of silver in a tense market hangs on them.
- The levels and the signals of the card were chosen on years up to 2023, so the shares of those years are too good.
- The first run (`{FIRST_RUN}`) learned the side checks of section 4 from 2016 on instead of 2014; repaired (I-051). The marks were the same in both.
- Funds are not independent: {len(ss)} silver cases in a tense market are {len(si)} spells.

{DISCLAIMER}
"""
    assert_output_ok(out)
    return out


def main() -> None:
    s = get_settings()
    p = s.root / OUT
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(page(s), encoding="utf-8", newline="\n")
    print(p)


if __name__ == "__main__":
    main()
