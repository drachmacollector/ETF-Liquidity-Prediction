# MI-12 — Brief Wording Review, Final Report Sign-off, Optional Dashboard Hosting

| Field | Value |
|---|---|
| Needed by phase | P21 (brief, signal sheet and routing wording, done); P22 (final report and summary sign-off) |
| Required or optional | Review: required. Hosting: optional |
| Estimated user time | 45–90 minutes (review); 20 minutes (hosting) |

## Part A — Brief wording review (P21)

1. Open the sample briefs in `outputs/samples/` (HTML in a browser).
2. Read them as a Mirae ETF product, sales or compliance reader would. Since D-029, directional signal wording ("sell/hedge candidate", "buy candidate") is allowed for internal use; check that every signal shows its track record, horizon and risks, that nothing promises returns ("guaranteed", "risk-free"), and that the Mirae products box is correct. Anything meant for clients needs Mirae compliance review.
3. Start the dashboard (double-click `scripts\start_dashboard.bat`) and click through the ten pages. Check the lines under "What to do": is this what a buyer, a holder, Mirae product and Mirae sales should read?
4. Decide whether to show Mirae branding (logo files are archived in `archive/v0_early_drafts/old docs/`). Default: plain text only. Using the logo in anything shared outside Mirae is not advisable without permission.
5. Reply with "Wording approved" or a list of edits.

## Part B — Optional dashboard hosting

The GitHub project is private since 23 December 2026 (D-077). Look first at [`CLOUD_MOVE.md`](../operations/CLOUD_MOVE.md); hosting and that move belong together.

Hosting makes the dashboard viewable by link. It requires the repository on GitHub (MI-01, Step 2) and a free Streamlit Community Cloud account. **Hosted apps can expose data**; only host if the app runs on derived, non-redistributable-safe outputs (the agent prepares a "demo data" bundle of aggregated predictions without raw vendor data) and you are comfortable with the visibility settings.

1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **Create app** → choose the repository, branch `main`, main file `app/streamlit_app.py`.
3. Under advanced settings, set Python version 3.11 and keep the app **private** if the option is available for your account; otherwise do not share the link widely.
4. Deploy; share the URL with the agent so it can be added to the report.

## Part C — Final report and summary sign-off (P22)

The management deck is not part of this any more: it is made when the second presentation comes near (D-078).

1. Open `reports/final/Summary_2page.pdf` (2 pages) and read it. Would you say every sentence in it to Mirae yourself?
2. Skim `reports/final/Technical_Report.pdf` (15 pages): section 2 (claims, sources, limits), section 3 (what was fixed when), section 8 (what did not work).
3. Reply "Report approved" or say what to change. Both can be made again at any time, also after later changes: `esw report final`.

## What the agent does next

Applies edits, re-runs the banned-word scan and traceability check, records approvals in `records/DECISIONS.md`, marks MI-12 VERIFIED, and completes the P22 readiness checklist.
