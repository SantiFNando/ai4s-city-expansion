# Heading 6: material from the record (not the answer)

Compiled by the coding agent on 16 December 2026 from the trace record `ai/records/20261215-save-the-gemini-ideation-transcript-as-the/` (decisions D1 to D27, checks, defects). The brief reserves heading 6's reasoning to Santiago: which episode to tell, what they expected, why they kept, returned or refused the output, and which course concept explains it. Each episode below actually happened and is recorded; choose one main episode and one later instance.

The brief asks for: initial expectation, what the AI produced, the check, the disposition (kept, returned with changes, refused) and why; then a later instance where the lesson was applied, what that check found, and a course concept.

## Episodes in the record

1. **The tool-free model was just as accurate (heading 3).**
   Expectation the brief warned against: that the single call would fail. What happened: it reached the expected outcome on every case it completed. Consequence: the claim for the agent moved from accuracy to stops enforced in code and numbers taken from the tool. Evidence: `evidence/evaluation/results.md`, the heading 3 table.

2. **A crash found by the fixed test cases (DEF-001).**
   TC-6's first agent run crashed on a dropped provider connection before reaching the tool. The loop was fixed, the result was kept, and a labelled recheck passed. Later instance: TC-1 hit a provider 503 and then the free-tier daily quota (DEF-002, still open); the failed runs were again kept and rerun as labelled rechecks instead of being replaced. Evidence: `ai/defects.jsonl`, `evidence/evaluation/runs/`.

3. **You doubted a time the AI reported.**
   The agent reported log times that made the first app screening look like 18 minutes. You questioned it ("the first screening took 18 minutes?"); the check showed the log times were in UTC and the run took 99 seconds. Disposition: the agent's claim was corrected.

4. **You asked where the demand score came from.**
   Check: it is a synthetic input given in your brief, and the app's extra districts use scores the agent chose. The agent's first answer also claimed you had asked about real data, which it could not confirm, and that sentence was removed. Evidence: `evidence/baseline/PROJECT_BRIEF.md` section 4, `app/data/README.md`.

5. **The live test exposed an unclear error.**
   With no `.env`, the app stopped with `model_error KeyError('COURSE_CHAT_URL')`. Disposition: the app now explains how to set up `.env` and disables the Screen button; a test covers it.

6. **What you delegated and what you kept.**
   Delegated: the tool, loop, app, tests and first drafts of headings 1 to 3 (each saved unchanged under `evidence/baseline/`). Kept: provider and key, cost assumptions (D22 to D24, where you changed the manual time from 20 to 30 minutes), the heading 1 wording (D25), the cuts (D26), the role name (D27), and the heading 4 and 6 reasoning, for which the agent supplied only structure and numbers.

7. **Renaming the role after the tests.**
   You renamed the user to Retail Expansion Manager. Saved evidence was left as run, and the six runs were not repeated with the new title (title only, no rule changed). A possible point on what a check covers after a change.

Course concepts that may connect: augmentation and specialization (S06 8 to 12): the agent screens, you decide trade-offs; recording as a type of algorithmic management (S05 20): the audit log of every human decision.

## References and attribution (draft list; check before use)

- Zohrehvand, A. (2026). Session 5: Algorithmic management; Session 6: Decision maker and decision types [Lecture slides]. AI for Strategy, Leiden University.
- Lee, M. K., et al. (2015), p. 1603; Kellogg, K. C., Valentine, M. A., & Christin, A. (2020); Parent-Rocheleau, X., & Parker, S. K. (2022); Ng, A. (2021); Choudhary, V., Marchetti, A., Shrestha, Y. R., & Puranam, P. (2025), Journal of Management, 51(2), 536-569. All as cited on the slides; full details still to check.
- Course notebook and TRACE kit (instructor's starter, records `20261124-individual-starter` and `20261124-individual-rules-adopted`): reused adapter, `function_tool` helper, loop and handoff structure.
- AI assistance: Google Gemini (ideation chat that produced the project brief, saved in `evidence/baseline/`); the agent itself calls Google `gemini-3.6-flash`; Claude Code (Anthropic, model `claude-opus-5-5`) wrote the code, tests and first drafts, with every commit naming its record and execution agent.
- Streamlit 1.68.0 for the office app.
- District photos: Wikimedia Commons, linked not stored, with author and licence per photo in `app/data/district_images.json`. Notable places are real; three were checked by web search.
