# Workflow log

Append dated notes describing the question, work performed, checks, limitations and next steps.

## 2026-12-15

- Cloned the course repository on Santiago's computer; remotes: origin = Santiago's private repo, course = the course repo (push there only when finished).
- Agent commits, Santiago approves each push. Author SantiagoF.
- Saved PROJECT_BRIEF.md unchanged as the project baseline in evidence/baseline/ (Santiago's choice, IN-002), with the Gemini ideation transcript (IN-001) and ideation log (IN-003) as earlier material. The Gemini Google Doc was not kept.
- Next: Santiago's open decisions (model access, handoff rule, handoff input style, heading 4 assumptions); then lock the six cases.
- Built app/screen_cities.py, simulated data in app/data/ and 8 dev tests in app/dev_tests/ (all pass). Rule A applied provisionally until Santiago chooses.
- Locked the six final cases and prose rubric (evidence/evaluation/cases_locked.md) before any run.
- Santiago: simulated data now, real data maybe later. Built app/agent.py (loop, stops, panel, audit log, single-call version); 16 dev tests pass with a fake model.
- Built app/evaluate.py; smoke-tested with a fake model (not kept as evidence). Real runs wait for Santiago's model access.
- Gemini key set by Santiago. Dev run 1 timed out (90 s limit); fixed timeout and reasoning-token capture; dev run 2 answered correctly (evidence/dev_runs/).
- Live run kept in FINAL_ANSWER.ipynb (gemini-3.6-flash, 15 Dec 2026): tool call, handoff stop for Dusseldorf-Altstadt, decision pending.
- Six cases run once. TC-1 agent: provider 503 -> model_error (safe stop, no answer). TC-6 agent: connection reset crashed the loop (DEF-001). Fixed DEF-001/DEF-002 (error catch, retries); rechecks next.
- Recheck TC-6 passed (DEF-001 verified). Recheck TC-1 hit free-tier 429 (DEF-002 unresolved); retry waits raised to 65 s.
- TC-1 recheck 2: 429 again; cause is the Gemini free-tier daily cap (20 requests/day for gemini-3.6-flash), resets ~09:00 CET 16 Dec.
- Pushed 14 commits to origin (Santiago approved). New API key from Santiago; TC-1 recheck 3 passed on both versions.
- Built app/streamlit_app.py (office web app) on the same agent; 4 interface tests with a scripted model; one live test passed (evidence/runs/20261215-app-live-test.audit.jsonl).
- Added a Download report (HTML) button to the office app, built from the audit log with no model call; 24 dev tests pass.
- Added an Explore other limits panel (code only, no model call, logged as exploration) with a Restore official limits button; 26 dev tests pass.
- Explore panel now narrows the last screening's approved list (what-if, code only, logged, in the report); 27 dev tests pass.
- Limits section renamed Refine the shortlist, shown only after a screening, with a purpose line.
- Added 13 simulated districts (cities_extended.json, 20 in all) as the office app's default list; graded data unchanged; 29 dev tests pass.
- App district list now 11 Dutch districts with readable names, Zoetermeer added; graded data unchanged; 29 dev tests pass.
- Added Leiden and 2 or 3 real landmarks per Dutch district (shown in app and report, not used in screening); 29 dev tests pass.
- Added linked Wikimedia Commons photos with credits for the 12 districts; 30 dev tests pass.
- Downloaded report now includes small credited district photos; 31 dev tests pass.
- Fresh-clone test and key scan passed; README test count fixed; app explains a missing .env; heading 2 draft mentions the app.
- Headings 1 and 4: first drafts saved as baseline and put in the notebook (heading 4 as structure and placeholder cost table; argument reserved to Santiago).
- Heading 4 concept notes from the session 5 and 6 slides, with slide references; correlational/causal material missing from the decks.
- Heading 1: Santiago's own edit inserted verbatim.
- Headings 1 to 3: word cuts Santiago approved applied.
- Role renamed to Retail Expansion Manager outside the saved evidence; 32 tests pass.
- Intro draft in notebook; grading sheet for TC-3/TC-5 and heading 6 material prepared for Santiago.
- Model and Rule A confirmed by Santiago; general correlational/causal definition added to heading 4 notes.
- TC-3/TC-5 graded by Santiago (all Pass); recorded as their check; heading 3 labels updated.
- Heading 4: Santiago's own argument inserted verbatim.
- Heading 6 draft from Santiago's answers: baseline saved, put in notebook.
- Heading 4 recommendation (limit use) in Santiago's edited wording.
