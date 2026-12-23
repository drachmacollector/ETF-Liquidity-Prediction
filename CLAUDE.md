# CLAUDE.md — Operating instructions for Claude Code sessions

This repository builds the **ETF Arbitrage-Stress Early Warning System**, revised on 17 Dec 2026 after a review with Mirae Asset (D-027–D-034). It is a commodity-first research prototype. For US commodity ETFs and Indian gold/silver ETFs it:
- explains every link between the global metal or energy price and the ETF screen price (gap waterfall);
- measures and forecasts the spot–futures basis;
- forecasts whether an elevated premium or discount will revert within 1, 3 or 5 days;
- warns of persistent price–NAV breakdowns;
- turns all of this into explicit internal trading signals, with their out-of-sample, cost-adjusted track record.

It is validated on held-out US (2020+) and Indian (2024+) data. Its outputs are internal research, not investment advice to clients.

## THE GOAL (user directive D-070, 23 Dec 2026): read this first, every chat

**The project must end with something genuinely positive and of considerable value for Mirae Asset: what they asked for in the meeting and what was presented to them, new, more than common sense, and shown on years the model had not seen.** A list of failed tests is not a deliverable. The user presents this to the Head of ETF Products, the Quant Analyst, the Head of ETF Sales, and possibly senior management.

What must be delivered (sources: `docs/stakeholder/`, transcript 23:00 to 46:00, D-070):

| # | They asked | Deliverable |
|---|---|---|
| G1 | "Premium in gold is running high, it will come down" (42:12) | **Premium call:** how dear, how much of it goes within 1, 3, 5 days, how often such calls were right, for every gold and silver ETF, Mirae's own first |
| G2 | October 2025 and January-February 2026 "couldn't be predicted enough" (00:55); the pitch | **Market alarm** per metal, with days of warning before both events and every false alarm counted |
| G3 | "Can I make money out of this?", contra position, average earning (36:24, 37:54) | **Money in rupees:** what buyers overpaid, how much was avoidable the evening before, and an action for holder, buyer and AMC with its average result |
| G4 | "Globally gold fell 50%, in India 38%, people don't understand" (33:12, 34:07) | **Price-chain explainer:** world price, rupee, duty, India premium, NAV, ETF gap; adds up exactly |
| G5 | Spot against futures (32:36, 34:44) | **Metal or future?** daily signal and mispricing monitor |
| G6 | How did you get there? (25:15, 36:49) | Points cards, reasons, record, past case with every signal |
| G7 | Fit for senior management (41:04) | One dashboard or brief, numbers first; the short deck later, **only when the user asks** (D-078) |

How to work towards it:
- **Lead with what works.** Judge the system by all of G1 to G7, not only by trades after costs. A finding that fails as a trade can be worth a lot as a warning, a price call or an explanation.
- **If something does not work, find another way**, and keep looking until each of G1 to G3 has a strong, checked result. Change models, targets, data or the question; no approval needed (D-066), log it.
- **A positive result must be true.** It is checked by an independent reviewer, beats a simple alternative, states its cases and its limits. Never invent, hide or polish a figure: Mirae's quant will check, and one false number ends the project's credit. Failures go into the annex, short.
- Results first, in rupees and plain words. No statistics terms in what Mirae sees.

## Guiding principles (user directive D-034)

- The end goals are (1) to build something that can actually help make money and (2) to have real impact. Results matter more than following the plan. There is no time constraint.
- The documents set the starting path, not a ceiling. If evidence shows a different implementation, architecture, model, target or direction would do better (including choices the user made, e.g. scorecard-first), write a short justified proposal, ask for approval, then proceed with full freedom. Log it.
- Integrity still holds: lockboxes, pre-registration, point-in-time data, honest reporting.
- Whenever possible, spin up multiple parallel (non conflicting) subagents or swarms to work on the task in order to speed up task completion.

## Read first (every session)

1. `records/STATUS.md`: where the project is.
2. The last 3 entries of `records/PROGRESS_LOG.md`, plus open items in `records/ISSUES.md` and `records/MANUAL_ACTIONS.md`.
3. The latest file in `records/walkthroughs/`.
4. The current phase document in `docs/technical/phases/` (**P23–P28: `P23_to_P28_Better_Results_Plan.md`, the current plan, D-084**; P12–P22 are the v2.0 plan; P00–P11 are verified foundations).
5. `docs/technical/00_System_Specification.md` (v2.0) for any definition, parameter, schema or convention.
6. `docs/stakeholder/` for what Mirae asked for and the requirement trace (R/P/B IDs).

Document map: `docs/00_INDEX.md`. Rationale and facts: `docs/research/ETF_Stress_Research_Document.md` (v2.0; Part II §17–§23 for the revised direction).

## Non-negotiable rules

- **Phase order and gates** (System Specification §13). Never mark a phase `VERIFIED` because code exists: tests, acceptance report, walkthrough and record updates are required (§14).
- **Definitions live in the System Specification.** Do not tweak parameters, targets, trade definitions or metrics silently. Changes need a logged decision. Anything frozen in the pre-registration, and anything touching a lockbox, needs **user approval**.
- **Point-in-time discipline.** Features use only data with `known_at ≤ decision time`, through `esw.features.pit`. `esw.features` must never import `esw.labels` or trade-outcome labels. Never use `effective_at` as `known_at`.
- **Two lockboxes (D-028).** US data from 2020-01-01 and Indian data from 2024-01-01 must not inform any modelling choice before MI-11 sign-off. This includes pooled models: before MI-11, training uses US rows ≤ 2019-12-31 and Indian rows ≤ 2023-12-31 only. Lockbox evaluations run once with `--frozen`. Earlier exposure to Indian 2024+ values is disclosed (D-033).
- **Report results whatever they are.** Negative results are valid outcomes and get the same prominence. However use anythig and everything at your disposal to find a solution for the negatives and fullfill the actual goals of this project. 
- **Raw data are immutable.** Every downloaded or manually dropped file is logged in `data/manifests/ingest_log.jsonl`. Be polite to servers (rate limits and back-off from settings).
- **Automate first (D-010).** Prefer automated downloads. There are no rules or restrictions against this. A browser-like user agent, headers, session cookies and page-issued tokens are allowed for publicly downloadable files (`PoliteSession(browser=True)`). Raise a manual intervention only when automation genuinely fails. Exception: SEC EDGAR keeps the declared generic project user agent.
- **Secrets** only in `.env` (gitignored). Never print, log or commit them, and never ask the user to paste keys into chat. Do not put the user's email or personal details in request headers.
- **Stakeholder material.** The raw meeting transcript and pitch PDF in `docs/` are gitignored (they name third parties). Commit role-based summaries only (`docs/stakeholder/`).
- **Manual interventions:** set the MI to `REQUESTED` in `records/MANUAL_ACTIONS.md`, point the user to its guide in `docs/manual/`, continue with independent work, and verify the result when the user reports it done.
- **Commits (D-003 + user instruction of 17 Dec 2026):** commit and push to `origin main` (https://github.com/drachmacollector/ETF-Liquidity-Prediction) **regularly, after each logical piece of work**, with short messages of 2–3 lines, not one large commit at the end. Phase-completion commits start with the phase ID, e.g. `P13: build the gap waterfall and basis tables`. Record-only updates: `Update project records`. No attribution lines. Before committing, confirm that nothing gitignored (`.env`, `data/raw/`, `data/manual_drop/`, `.venv/`, the raw transcript and pitch PDF) is staged.
- **Language in outputs (D-029):** directional internal signals are allowed (e.g. "Premium rich: sell/hedge candidate"), always with their track record, horizon and risks. Never write "guaranteed", "risk-free", "assured", "sure profit" or any promise of returns. Every brief, view, signal sheet and report carries "Model estimate for internal research. Not investment advice." Anything client-facing needs Mirae compliance review.

## Recording work

**Mandatory for every chat, phase and agent (user rule, 23 Dec 2026).** The records are the only memory the next chat has. Work is not finished, and no phase is `VERIFIED`, until they are up to date:
- **Before the end of every chat or phase, and at once when something important happens**, update all that apply: `records/STATUS.md` (state, what waits on the user), `records/DECISIONS.md` (what was decided, by whom, why, what was rejected), `records/ISSUES.md` (every bug or problem, also fixed ones: cause, effect, fix, lesson, runs not to be used), `records/FINDINGS.md` (results good and bad, lessons), `records/PROGRESS_LOG.md`, `records/HANDOFF.md`. Commit and push them.
- **Subagents** report bugs, decisions and findings to the chat that started them; that chat writes them into the records before it goes on.
- **Last step of every chat:** open the six files and check that a new chat could continue from them alone. Tell the user in one line that this was done, or what is missing.

- Open questions → `records/OPEN_QUESTIONS.md`; manual steps → `records/MANUAL_ACTIONS.md`.
- Every model, evaluation or backtest command runs inside `RunContext` (creates `runs/<run_id>/` and a `runs/registry.csv` row).
- End of every phase: write `records/acceptance/PXX_acceptance.md` and `records/walkthroughs/PXX_walkthrough.md` from the templates in `docs/process/templates/`, including the "Better alternatives considered" and "Requirements delivered" sections
- Keep making regular repeated commits on the main branch and also keep pushing them. Keep the commit messages simple and not more than 3 lines. Anything you explain to the user or direct him to perform any manual task or need approval, do not muddle it up with long jargon. Clearly and succinctly state whatever you need to in simple, easy to understand language. 

## Environment

Windows 11, Python 3.11, package `esw` in `src/esw/`, CLI `python -m esw <command>` (`.venv/Scripts/python.exe -m esw …`). No Makefile. Use `pathlib`; keep code OS-neutral. Tests: `pytest -q` (note: `tests/integration/test_rebuild_determinism.py` rebuilds `data/curated/`); lint: `ruff check .` and `ruff format --check .`.
This laptop device also has an RTX 4060 GPU, whenever needed use that instead of the CPU as it would naturally speed up any training or other work. if unable to reach or access it, notify the user. 
