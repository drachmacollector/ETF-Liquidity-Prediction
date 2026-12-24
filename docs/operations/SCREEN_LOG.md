# The log of the corrected chances (on trial)

Phase P25, decision D-096. *Model estimate for internal research. Not investment advice.*

**The risk screen itself is unchanged.** Beside its chance this log writes a second one: how often evenings like this were really followed by a lasting breakdown, for gold and silver apart, in a calm and in a tense market. This version was picked after its result was known (`reports/screen/screen_tests.md`), so only days nobody has seen can prove it. It decides nothing and is shown to nobody outside the project.

| What | Where |
|---|---|
| Method | `esw.screen.correct`, version "two, all years"; tense = PRESSURE or ALARM of the metal |
| Program | `python -m esw.screen.live`, started by `scripts/daily_log.py` after the other logs are safe |
| Log | `outputs/forward_log/screen.csv`; lines are added, never changed; from the evening of 24 December 2026 |
| Lines | Mirae's GOLDETF and SILVERAG every evening; every other gold or silver ETF at WATCH or HIGH |
| Scorecard | `reports/forward/screen_scorecard.md` |
| Protocol | `logs/daily_log.txt`, lines with "Screen log" |

**On time** means before 8:00 AM of the next trading day, as in the evening log. If a NAV comes late, the morning run adds the missing fund.

**A missed evening is lost.** Only the newest evening is written; earlier ones are never filled in. If the brief fails, the tables behind this log are old: nothing is written and the message says so.

**The same lines judge a second idea:** take HIGH seriously only while the market of that metal is tense (columns `level` and `market`).

**Outcome.** Known about 10 trading days later, by the project's own definition of a breakdown. Evenings on which a breakdown is running or has just ended are not judged.

**First judgement** after 5 tense spells or 20 warnings in a calm market. In a quiet year there is neither. Until then these are counts.

**If it fails**, the other logs are not touched; the message says "the log of the corrected chances was not written". Run `python -m esw.screen.live` by hand.

**Switch off:** remove the call of `screen_log()` in `scripts/daily_log.py`.
