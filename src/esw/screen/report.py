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
TABLES = ("cases", "breakdowns", "checks", "alarm", "choice", "after_events_tense", "after_events_calm", "after_versions", "after_errors", "after_by_metal", "after_readings", "after_wider_gap")  # fmt: skip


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
    v2 = t["after_versions"].set_index(["version", "tested"])
    day = v2.loc[("calm and tense", "known on the day")]
    f = lambda ver, metal, years="2024 to 2026": m[m["version"].eq(ver) & m["metal"].eq(metal) & m["years"].eq(years)].iloc[0]  # noqa: E731  # fmt: skip
    tense = t["after_events_tense"]
    si = tense[tense["event"].str.startswith("silver")]
    err = t["after_errors"].set_index(["version", "tested", "cases"])
    a = lambda ver, y: al[al["version"].eq(ver) & al["years"].eq(y)].iloc[0]  # noqa: E731
    marks = t["summary"]["marks"]["day"]["met"]
    rd = t["after_readings"].set_index("reading")
    now, ten, ct, sil = (rd.loc[k] for k in ("today's screen", "HIGH only in a tense market", "corrected, calm and tense apart", "the same, in silver only"))  # fmt: skip
    less = lambda c, r=ten: 100 * (1 - r[c] / now[c])  # noqa: E731
    quiet = ss[~ss["storm"]]
    ek = lambda part, how="known on the day": err.loc[("calm and tense", how, part)]  # noqa: E731
    wg = t["after_wider_gap"].set_index("storm")
    lr = t["summary"]["marks"]["left: card again"]
    off = (100 * (si["followed"] / si["evenings"]) - si["calm and tense"]).abs().min()
    left_fail = t["summary"]["marks"]["left: correction"]["against today"]["silver"][0]
    say = {True: "met", False: "**not met**"}
    out = f"""# Can the chances of the risk screen be made honest? (P25)

Internal page, made by `python -m esw.screen.report` from run `{t["summary"]["run"]}`. Rule and marks were written down before the result: `config/screen_rule.md` (sha256 `{RULE_HASH[:12]}…`, D-095). The years 2024 to 2026 had been seen before, so this is a second look and no exam.

One case = one gold or silver ETF on one evening, 2024 to 3 November 2026. "Followed" = a lasting breakdown of this fund began within 5 trading days. "Tense" = the market alarm of that metal stood at PRESSURE or ALARM; "calm" = it did not. Storms = October 2025, January and February 2026.

## In short

1. **The correction chosen by the written rule meets none of the three marks.** Honest chances: {say[marks["honest"]]}. Half the false alarms: {say[marks["half the false alarms"]]}. No storm warning lost: {say[marks["no warning lost"]]}.
2. **A plain way to read the screen helps: take HIGH seriously only while the whole market is tense.** Outside the storms the false HIGH evenings fall from {now["false evenings outside"]} to {ten["false evenings outside"]} ({less("false evenings outside"):.0f}% fewer), and all {ten["storm warned"]} warned storm breakdowns stay warned. Counted as whole warnings it is {now["false warnings outside"]} to {ten["false warnings outside"]}, only {less("false warnings outside"):.0f}% fewer, so mark 2 as written is still missed. The independent reviewer pointed to it **after** the result was known. It proves nothing yet; section 3 has the price.
3. **Silver, counted since 2024:** HIGH in a calm market was followed by a breakdown in {int(sc["y"].sum())} of {len(sc)} cases, in a tense one in {int(ss["y"].sum())} of {len(ss)}. Nearly all of it is two storms: outside them it was {int(quiet["y"].sum())} of {len(quiet)} also in a tense market.
4. **Gold: HIGH has meant little since 2024:** {int(g["y"].sum())} of {len(g)} cases, from two episodes (July 2024, January 2026), {int(g["y_real"].sum())} without the old NAV of 1 February 2026. The years before 2024 together did not show it: {int(f("p", "gold", "2016 to 2023")["right"])} of {int(f("p", "gold", "2016 to 2023")["evenings"])} came true in 2016 to 2023.
5. **No corrected chance can be trusted yet.** A version with calm and tense apart hits the average in silver, but none of the single spells (section 3). It runs in a trial log.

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
- **Learning the card again**, with the storms among its lessons, keeps all storm warnings, has {lr["new"]["false"]} false evenings instead of {lr["today"]["false"]} and a slightly smaller squared error than today's card. But it learned from years after the test, and signals look back up to 60 days: with 75 instead of 10 trading days left out after each storm the lead is gone (October 2025 {wg.at["October 2025", "learned again, 75 days left out"]:.1f} against {wg.at["October 2025", "today"]:.1f} today, January and February 2026 {wg.at["January and February 2026", "learned again, 75 days left out"]:.1f} against {wg.at["January and February 2026", "today"]:.1f}). In gold it says as much too high as today. By the rule it does not replace the correction.
- "22 warned" in the rows with a stretch left out is today's card on evenings with a judged outcome only; a reader of the screen saw 29.

## 3. What was found after the result

Nothing in this section was in the written rule. It was looked at after 2024 to 2026 were known, so only new days can prove it.

**Ways to read HIGH.** Storm breakdowns: {now["storm breakdowns"]}. Others since 2024: {now["other breakdowns"]}. Of 2016 to 2023: {now["older breakdowns"]}.

{md([{"reading": k, "false evenings outside": r["false evenings outside"], "false warnings outside": r["false warnings outside"], "false evenings in the storms": r["false evenings in the storms"], "storm breakdowns warned": f"{r['storm warned']} (lost {r['lost']}, gained {r['gained']})", "others warned": r["other warned"], "2016 to 2023: false, warned": f"{r['older false']}, {r['older warned']}"} for k, r in rd.iterrows()])}

**What "HIGH only in a tense market" costs:** {now["other warned"] - ten["other warned"]} of {now["other warned"]} warnings since 2024 outside the storms, and {now["older warned"] - ten["older warned"]} of {now["older warned"]} in 2016 to 2023, all in gold. PRESSURE, one half of "tense", was itself found after both storms had been seen (D-072); with ALARM alone it is much the same.

**The corrected chance with calm and tense apart.** It warns of {ct["storm warned"]} storm breakdowns instead of {now["storm warned"]}, but with {ct["false evenings in the storms"]} false evenings inside the storms instead of {now["false evenings in the storms"]}, and {ct["false warnings outside"]} false warnings outside them instead of {now["false warnings outside"]}. In gold it is off by {day["gold calm"]:.0f} and {day["gold tense"]:.0f} points. Its squared error (thousandths, below 0 = better than today's card):

{md([{"tested": how, **{part: f"{ek(part, how)['difference'] + 0:+.1f}" + ("" if pd.isna(ek(part, how)["low"]) else f" ({ek(part, how)['low']:.1f} to {ek(part, how)['high']:.1f})") for part in ("gold", "silver", "October 2025", "January and February 2026", "all")}} for how in ("known on the day", "stretch left out")])}

Known on the day it is no better in silver and worse in October 2025. With October 2025 left out it is better there only because January and February 2026 are among its lessons.

**The good average in tense silver is luck.** One spell after the other, evenings at HIGH:

{events(tense, "silver")}

It said between {si["calm and tense"].min():.0f}% and {si["calm and tense"].max():.0f}%; what followed was between {si["true"].min():.0f}% and {si["true"].max():.0f}%, each time at least {off:.0f} points away. In {int((si["followed"] == 0).sum())} of {len(si)} tense spells of silver nothing followed.

## 4. One thing changed at a time

Points too high (+) or too low (-) on evenings at HIGH; the rest as above.

{md([{"check": k, **{c: f"{round(r[c]) + 0:+d}" for c in ("gold calm", "gold tense", "silver calm", "silver tense")}, "false evenings": f"{int(r['false today'])} → {int(r['false new'])}", "false warnings": f"{int(r['false warnings today'])} → {int(r['false warnings new'])}", "storm breakdowns warned": f"{int(r['warned today'])} → {int(r['warned new'])}"} for k, r in chk.iterrows()])}

"none" = without the market state, "two" = calm and tense; the years are the memory. Three years of memory and calm and tense apart come nearest to honest and to half the false alarms, and warn of {int(chk.at["two, 3 years", "warned new"])} instead of {int(chk.at["two, 3 years", "warned today"])} storm breakdowns.

## 5. The market alarm

{md([{"rule": r["version"], "years": r["years"], "times on": r["times on"], "right": r["right"], "with or after a break": r["same day"] + r["after a break"], "false": r["false"], "breaks warned": f"{r['warned']} of {r['breaks']}"} for _, r in al.iterrows()])}

No version meets its mark (at most half of the false alarms, nothing lost). Waiting for a second evening of ALARM takes the false ones from {a("today's rule", "2024 to 2026")["false"]} to {a("ALARM two evenings", "2024 to 2026")["false"]} since 2024 and would have lost {a("today's rule", "2014 to 2023")["warned"] - a("ALARM two evenings", "2014 to 2023")["warned"]} of {a("today's rule", "2014 to 2023")["warned"]} warned breaks before. Today's rule stays.

## 6. What follows

- The frozen card, its levels and the evening log stay as they are.
- The dashboard says beside a level how often it came true for this metal in a calm and in a tense market, and outside the storms.
- A trial log writes every evening the level, the market and the chance with calm and tense apart (`docs/operations/SCREEN_LOG.md`). It judges both ideas of section 3. **This departs from the written rule:** by it only the version chosen could have been logged, and that one failed the condition (squared error in silver {left_fail:+.1f} against today's card with the stretch left out). The log costs nothing and claims nothing (D-096).
- No further versions are tried.

## 7. Limits

- Two storms. Every percentage of silver in a tense market hangs on them.
- Left-out tests learn from later years; today's card did not. The levels of 2026 also come from a card fitted on 2025.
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
