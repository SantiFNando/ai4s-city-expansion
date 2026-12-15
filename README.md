# AI for Strategy individual assignment

Write your six answers in [FINAL_ANSWER.ipynb](FINAL_ANSWER.ipynb), up to 1,000 words. Start with the [course agent notebook](app/COURSE_AGENT.ipynb). After the group deadline you receive another team's project to review under heading 5. Choose a different company and problem from your group project and the class cases. The brief on Brightspace gives the marks.

## Working through TRACE

1. Open this repository in your coding agent. At the start of each session ask it to show the last decision, the evidence for it and any open question. Tell it what it may decide now, what success looks like and what needs your judgement.
2. As you work on the task, data, app, evaluation and recommendation, ask the agent to show what it did, what it chose within scope and what it checked. Open the relevant source, output or test. Decide in your own words whether to keep the work, return it for a change or refuse it, with your reason. When the decision is yours, the agent waits for you. The first time AI produces a part of the work, the agent saves that version as it came in `evidence/baseline/`, in a commit of its own, before anything is changed: it is your baseline for that part.
3. Have the agent record each consequential decision as it happens, including permission before data leaves the machine. Keep failures and recheck fixes. Ask for the record link and put it beside the claim it supports in the notebook. The same link can serve several headings. Commit and sync as you go so the next session can pick up the work.
4. Use the history to write heading 6. Follow how your judgement changed across instances of business and technical work. The marker can follow TRACE from the initial task to your final recommendation.

For example, your coding agent may choose a lookup implementation. You check whether its source is permitted and decide whether the result can support the business claim. In the app you build, give the business user an equally clear rule for when the agent stops, who takes over and what evidence they receive.

## Run the submitted app

**City expansion screening agent.** It screens candidate city districts for a fictional coffee chain's Head of Retail Expansion against three hard limits (rent, competitors, income), ranks the districts that pass, and stops in code to hand any high-upside district that breaks a limit to that person. All district figures are simulated (`app/data/README.md`).

- **Install and launch.**
  1. Python 3.10 or later. From the repository root: `python -m pip install jupyter pytest` (the app itself uses only the standard library).
  2. Get a free Gemini API key at https://aistudio.google.com/apikey. Create a file named `.env` in the repository root (Git ignores it) with:
     ```
     COURSE_CHAT_URL=https://generativelanguage.googleapis.com/v1beta/openai/chat/completions
     COURSE_CHAT_MODEL=gemini-3.6-flash
     COURSE_CHAT_KEY=your-key
     ```
     Any OpenAI-compatible chat completions endpoint with function tools works the same way (for example the course endpoint, if one is provided).
  3. Check the tool and loop without any model call: `python -m pytest app/dev_tests -q` (32 tests; the 14 for the office app run once Streamlit is installed and are skipped otherwise).
  4. Open `FINAL_ANSWER.ipynb` in Jupyter (`python -m jupyter notebook`) and run the cell under heading 2. Free-tier calls take about 20 to 80 seconds each.
- **Office web app.** For a business user without Jupyter: `python -m pip install streamlit`, then from the repository root `python -m streamlit run app/streamlit_app.py`. It needs the same `.env` and opens in the browser. By default it screens a simulated list of 12 Dutch districts, each shown with two or three real notable places and a freely licensed Wikimedia Commons photo (loaded by link with its credit, so it needs internet); the original seven used for the graded cases can be chosen under Test settings. Pick districts (or none for all), press **Screen**, read the approved and rejected tables, and decide any handoff with **Approve variance** or **Reject** after entering your name. It uses the same agent, tool, stops and audit log as the notebook; its logs go to `app/logs/` (not in Git). After a screening, **Download report (HTML)** saves a one-page report built from the audit log with no AI call: the request, rules, ranked and rejected tables, any handoff with the decision, name and time, and the model's tokens and time; open it in a browser to print or save as PDF. After a screening with approved districts, **Refine the shortlist** appears: it applies stricter limits you type, in code only with no AI call, to that screening's approved districts and lists what is kept and what is dropped and why. It cannot approve a district the screening rejected or sent for a decision; it is logged against the screening and shown in its report as a what-if, and **Restore official limits** resets it. Setting `APP_FAKE_MODEL=1` runs it with a scripted stand-in for the model and a TEST MODE banner, for interface tests without API calls.
- **Try it.** In Python from the `app` folder: `import agent; r = agent.run_agent("Screen Dusseldorf, Utrecht and Rotterdam.", human=agent.ask_human_input)`. Expect one `screen_cities` call, Utrecht-Centrum approved, Rotterdam-Blaak rejected (rent +2.5%, 3 competitors over), and a stop with a handoff panel for Dusseldorf-Altstadt (rent EUR 8,600 vs cap EUR 8,000, +7.5%; demand 94; no competitors). You type approve or reject and your name; the choice is logged. `r["status"]` is one of `answered`, `handoff`, `needs_input`, `tool_error`, `model_error`, `step_limit`.
- **Runs and evidence.** The live run is kept in `FINAL_ANSWER.ipynb` (heading 2) with its audit log in `evidence/runs/`. The six fixed cases are in `evidence/evaluation/cases_locked.md`, committed before any run; `python app/evaluate.py` runs them, and each run is saved, never overwritten, in `evidence/evaluation/runs/`. Dev runs are in `evidence/dev_runs/`.
- **Starting version.** Kept from `app/COURSE_AGENT.ipynb`: the urllib model adapter and its `COURSE_CHAT_*` variables, the `function_tool` helper, the step-limited loop with one tool call per step, and the code-built handoff. Changed: `locate_kit` replaced by `screen_cities` (`app/screen_cities.py`); `report_shelf`/`refer_to_lead` replaced by stops enforced in code (handoff, needs_input, tool_error); token and latency capture; a handoff panel built from the tool's numbers; a typed handoff decision that is logged; a JSONL audit log; a single-call comparison version (`app/agent.py`).

## Hand-in

Submit the repository ZIP, URL and full commit identifier on Brightspace. Keep the report and real agent run in the answer notebook, the app in that notebook or in `app/`, and supporting test evidence in `evidence/`. Code, references and test outputs are excluded from the word limit.
