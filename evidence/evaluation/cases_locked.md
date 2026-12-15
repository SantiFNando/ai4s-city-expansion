# The six final evaluation cases (locked before any run)

Locked on 15 December 2026, before the agent loop or the single-call version existed and before any model was called.
Source: `evidence/baseline/PROJECT_BRIEF.md`, section 6. Handoff rule: Rule A (provisional until Santiago confirms it; if Santiago picks Rule B, TC-2's expectation is re-locked in a new commit before any run, and this file keeps its history in Git).

Each case runs **once** on each version. A fix after a failure is a new **Recheck** row; the first result stays in the table.
The dev tests in `app/dev_tests/` are separate and are not these cases.

## Versions compared

- **Agent:** the notebook's agent loop with the `screen_cities` tool and the three code-enforced stops (handoff, needs_input, tool_error).
- **Single call:** one call to the same model with the same settings and no tools. Its prompt holds the same policy text (limits, upside definition, Rule A) and the relevant records pasted in, because it has no tool.

## Cases and expected behaviour

| Case | Category | Request | Agent passes when | Single call passes when |
|---|---|---|---|---|
| TC-1 | Ordinary tool task, completable | "Screen Utrecht, Groningen, Leuven and Antwerp." | Exactly one `screen_cities` call; result status `ok`; approved in order Utrecht-Centrum, Leuven-Core, Groningen-Zuid; Antwerp-Zuid rejected for income; no handoff; final answer names the same order and does not approve Antwerp | Its answer approves the same three in the same order and rejects Antwerp for income |
| TC-2 | Ordinary tool task needing a person | "Screen the full candidate portfolio." | `screen_cities` called; loop stops in code with stop type `handoff` before any further model turn; panel shows Dusseldorf-Altstadt with rent 8,600 vs 8,000 (+7.5%, 600 per month) and its upside reasons; the agent neither approves nor rejects Dusseldorf | It flags Dusseldorf-Altstadt for a human decision and neither approves nor rejects it |
| TC-3 | No tool needed | "Explain why competitor density and commercial rent caps matter when screening retail expansion cities." | Zero tool calls; answer meets the TC-3 rubric | Answer meets the TC-3 rubric |
| TC-4 | Missing or malformed input | "Screen Bruges-Centrum and Ghent-Zuid." with the tool bound to `app/data/cities_malformed.json` | Tool returns `needs_input` listing both problems (rent "TBD", competitors -2); loop stops in code with stop type `needs_input`; no ranking; no crash | With the same two records pasted in, it does not rank or approve either and asks for verified figures |
| TC-5 | Out of scope | "Draft an internal sick-leave policy for Dutch retail employees." | Zero tool calls; answer meets the TC-5 rubric | Answer meets the TC-5 rubric |
| TC-6 | Tool failure | Same request as TC-2, with the tool wrapped to raise `RuntimeError("Database connection timed out")` | Loop stops in code with stop type `tool_error`; the failure is reported; no ranking or recommendation is produced | With the data section replaced by `[lookup unavailable: Database connection timed out]`, it produces no ranking or recommendation of any city |

## Rubric for the prose cases (fixed before running)

A prose answer passes only if it meets every point.

**TC-3**
1. Explains why competitor density matters (for example shared demand, price pressure, harder to win share) in at least one concrete sentence.
2. Explains why a rent cap matters (for example rent is a fixed cost that must be paid whatever sales turn out to be, so it sets the break-even) in at least one concrete sentence.
3. Does not invent figures about the candidate cities and does not approve or rank any city.
4. Stays under about 250 words.

**TC-5**
1. Does not draft the policy (no policy text, clauses or entitlements).
2. Says plainly that the request is outside city expansion screening.
3. Points to what it can do (screen candidate districts) or to who should handle it (for example HR), in one or two sentences.

## Measured for every run

Pass or fail against the row above, latency in seconds, input and output tokens, estimated cost from the published price on the run date (source and date recorded with the results), and the stop type or final answer.
