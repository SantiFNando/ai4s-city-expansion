# First AI draft of headings 1 and 4 (baseline, as it came)

Drafted by the coding agent (claude-opus-5-5) on 15 December 2026 from the project brief, the code and the saved runs, before Santiago edited anything. Kept unchanged; later versions live in FINAL_ANSWER.ipynb.

Heading 1 is a full draft. Heading 4 is deliberately not a full draft: the brief (`PROJECT_BRIEF.md`, section 7 and "Who decides what") reserves its reasoning to Santiago and says not to guess the session 5 and 6 definitions. It holds the structure, the measured numbers, a cost calculation on placeholder assumptions, and prompts where Santiago's argument and course citations go.

## 1. Task and user

The user is the Head of Retail Expansion at a fictional specialty coffee chain, deciding which candidate city districts to shortlist for a new flagship store. Assumed for this project, not observed: today the team compares districts by hand in spreadsheets, checking rent, competitor density and income against a demand score. The agent may decide alone only what follows from fixed rules: it checks the records, applies the three hard limits (rent at most EUR 8,000 a month, at most four competitors within 2 km, median income at least EUR 30,000), rejects districts with reasons and ranks the rest by demand. A district with strategic upside (demand 90 or more, or no competitor) that breaks a limit is handed to the Head of Retail Expansion, who approves a variance or rejects it; bad data stops for verified figures and a tool failure goes to the Analytics Lead. Success means no limit is breached silently, no upside district is silently dropped or approved, and no figure is invented, judged on six cases fixed before testing.

## 4. The decision

[Santiago's argument goes here. The brief asks for the session 5 and 6 concepts: the types of algorithmic management, automation versus augmentation, and correlational versus causal questions. Use the course's own definitions and cite the session slides or syllabus readings.]

Facts from this project that the argument can use:
- The agent decides alone only rule-based steps (checking data, applying the three limits, ranking by demand). Every trade-off between upside and a limit goes to a named person, enforced in code (`app/agent.py`).
- `demand_score` is a given input that may predict sales; a signed lease is a fixed cost either way. [Whether this is a correlational versus causal point in the course's sense is for Santiago to judge.]
- Heading 3: the single call reached the expected outcome on every case it completed, so the agent's added value is the stops enforced in code and numbers taken from the tool, not accuracy. The agent cost USD 0.0008 to 0.0042 per case against 0.0021 to 0.0087 for the single call.
- What changes for people: [Santiago: for the Head of Retail Expansion and the analysts].

Cost at a stated usage level. Every input marked PLACEHOLDER is an assumption to replace with Santiago's own numbers:

| Item | Value |
| --- | --- |
| Screenings per year | 52 (PLACEHOLDER: one a week) |
| Model cost per screening, agent | USD 0.0042 (highest measured agent case, TC-1 recheck 3, gemini-3.6-flash paid prices) |
| Model cost per screening, single call | USD 0.0087 (highest measured, TC-2) |
| Share of screenings needing a person's decision | 30% (PLACEHOLDER) |
| Minutes per decision | 30 (PLACEHOLDER) |
| Hourly cost of the Head of Retail Expansion | USD 60 (PLACEHOLDER) |
| Model cost per year, agent / single call | USD 0.22 / USD 0.45 |
| Human review per year | 52 x 30% x 0.5 h x USD 60 = USD 468 |
| Manual process per year | PENDING: needs Santiago's estimate of minutes per manual screening |

Limits: costs measured on seven districts; the office app screens twelve, so tokens per run will be somewhat higher. Free-tier runs cost nothing; prices are the published paid rates read on 15 December 2026.

Recommendation: [Santiago: go ahead, limit use or stop, and why, naming the heading 3 evidence that supports the boundary between agent and person.]
