# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**P18 is implemented, not verified.** Two answers from the user are open (D-060, D-061), then the freeze, then MI-11.

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P17 are verified; P18 is implemented and waits for its freeze.

Read first, in this order: CLAUDE.md, records/STATUS.md, records/HANDOFF.md, records/FINDINGS.md, records/walkthroughs/P18_walkthrough.md, the last entries of records/PROGRESS_LOG.md, decisions D-054 and D-058 to D-061 in records/DECISIONS.md, open items in records/ISSUES.md (I-014 to I-016 are new), records/acceptance/MI-11_lockbox_request.md, config/pre_registration.md, config/pre_registration_appendix_draft.md, reports/explain/explain_dev_report_v2.md. Then tell me in a few plain lines what you understand and how you will start.

Goal of this chat:
1. If I have not answered yet: ask me the two open questions in plain words with rupee examples (terms of "trade every 2% gap"; open India in one step or two).
2. Freeze: `esw prereg-expl --approval "<my words>" --two-parts` (or `--one-part`), record the hash as D-P18-PREREG-EXPL with a line "SHA-256: ...", delete the draft, put the hash into the MI-11 request, set P18 VERIFIED and P19 BLOCKED_ON_USER.
3. After my MI-11 reply: P19 (docs/technical/phases/P19_*.md). Without it: P21 on development data.

What to know:
- Development data only (US to 2019, India to 2023) until I sign MI-11. Rules, models, alert levels and the code named in the pre-registration do not change without a logged reason, a new hash and my approval.
- `esw explain dev` builds all explanations (about 7 minutes; `--reuse-points` about 2).
- Cause tags are a hint only (5 of 10). US breakdown warnings are background only.
- The biggest open point is what a large buyer pays for metal (F39). I may add screenshots from 28 Jan to 4 Feb 2027 (MI-15): data/manual_drop/trading_costs/.
- Mirae cannot be asked for data until after my second presentation.
- Run `esw monitors` at the start and commit outputs/forward_log.

How to work: plain words, rupee examples, no statistics terms in questions to me; regular commits; keep records/FINDINGS.md current; at most 6 workers with 2 threads each (16 GB of memory). Stop at a verified phase and update records/HANDOFF.md.
```
