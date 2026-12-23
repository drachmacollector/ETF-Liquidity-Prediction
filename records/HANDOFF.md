# Handoff to the next chat

Paste the block below into a new chat. Update this file at the end of every phase or group of phases.

**P18 is verified, MI-11 is signed** for the US and India part 1 (D-063). Next phase: P19. No held-out year has been opened yet.

```
Continue the ETF Arbitrage-Stress project in this repository. P00 to P18 are verified and I have signed MI-11 for the US years and India part 1 (D-063). Phase: P19.

Read first, in this order: CLAUDE.md (the rule on records is mandatory), records/STATUS.md, records/HANDOFF.md, records/FINDINGS.md, open items in records/ISSUES.md (I-014 to I-017 are new), records/walkthroughs/P18_walkthrough.md, the last entries of records/PROGRESS_LOG.md, decisions D-054 and D-058 to D-063 with D-P18-PREREG-EXPL in records/DECISIONS.md, config/pre_registration.md (frozen and signed), docs/technical/phases/P19_*.md, records/acceptance/MI-11_lockbox_request.md, reports/explain/explain_dev_report_v2.md. Then tell me in a few plain lines what you understand and how you will start.

Goal of this chat:
1. First, before anything is opened: fix I-017. The code can only open all Indian years at once; build and test the cap at 30 June 2025. No call with `frozen=True` before that.
2. Write the P19 evaluation code and test it on development years (it must repeat the known figures there), have it reviewed independently, commit. Only then open, once.
3. Complete P19 for the US years and India part 1 (January 2024 to June 2025), and report everything in plain words, good or bad.
4. Then ask me what to do about part 2: keep the rules and open it, or write a better rule first.

What to know:
- India from July 2025 on stays closed until my separate written go-ahead (D-061, D-063). Do not look at it in any table, chart, log or monitor history beyond what `esw monitors` already logs.
- The frozen rules are judged on all held-out months, after part 2. Part 1 alone gives an interim result, not a verdict. A new rule after part 1 is written down before part 2 is opened and judged on part 2 alone.
- Rules, models, alert levels and the code named in the pre-registration (B6, E5) do not change without a logged reason, a new hash and my approval. Tests compare them.
- H-SIMPLE and H-SELECT need the "every 2% gap" trades on the terms of B3: both sides, 20 days, no limit on the trade cost (D-060). `esw.trading.dear_etf.trades` with `max_cost_bps=1e9` and `side` 1 and -1 gives them.
- A value averaged over days around an event is known only when the last of those days is over (I-014).
- `esw explain dev` builds all explanations (about 7 minutes; `--reuse-points` about 2). Cause tags are a hint only. US breakdown warnings are background only.
- The biggest open point is what a large buyer pays for metal (F39). I may add screenshots from 28 Jan to 4 Feb 2027 (MI-15): data/manual_drop/trading_costs/.
- Mirae cannot be asked for data until after my second presentation.
- Run `esw monitors` at the start and commit outputs/forward_log.

How to work: plain words, rupee examples, no statistics terms in questions to me; regular commits; subagents to save time, at most 6 workers with 2 threads each (16 GB of memory); an independent review before a phase is called verified. Stop at a verified phase with all records updated.
```
