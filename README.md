# AI for Strategy individual assignment

Write your six answers in [FINAL_ANSWER.ipynb](FINAL_ANSWER.ipynb), up to 1,000 words. Start with the [course agent notebook](app/COURSE_AGENT.ipynb). After the group deadline you receive another team's project to review under heading 5. Choose a different company and problem from your group project and the class cases. The brief on Brightspace gives the marks.

## Working through TRACE

1. Open this repository in your coding agent. At the start of each session ask it to show the last decision, the evidence for it and any open question. Tell it what it may decide now, what success looks like and what needs your judgement.
2. As you work on the task, data, app, evaluation and recommendation, ask the agent to show what it did, what it chose within scope and what it checked. Open the relevant source, output or test. Decide in your own words whether to keep the work, return it for a change or refuse it, with your reason. When the decision is yours, the agent waits for you. The first time AI produces a part of the work, the agent saves that version as it came in `evidence/baseline/`, in a commit of its own, before anything is changed: it is your baseline for that part.
3. Have the agent record each consequential decision as it happens, including permission before data leaves the machine. Keep failures and recheck fixes. Ask for the record link and put it beside the claim it supports in the notebook. The same link can serve several headings. Commit and sync as you go so the next session can pick up the work.
4. Use the history to write heading 6. Follow how your judgement changed across instances of business and technical work. The marker can follow TRACE from the initial task to your final recommendation.

For example, your coding agent may choose a lookup implementation. You check whether its source is permitted and decide whether the result can support the business claim. In the app you build, give the business user an equally clear rule for when the agent stops, who takes over and what evidence they receive.

## Run the submitted app

Replace these prompts with instructions tested from a fresh copy.

- **Install and launch.** [Requirements, exact commands or notebook cells, and any local configuration. Keep keys outside Git.]
- **Try it.** [One input, the result to expect and how to interpret it.]
- **Runs and evidence.** [Where to find a real run, the six-case comparison, and the fresh-copy check. Label saved replays.]
- **Starting version.** [What you changed in the course agent notebook.]

## Hand-in

Submit the repository ZIP, URL and full commit identifier on Brightspace. Keep the report and real agent run in the answer notebook, the app in that notebook or in `app/`, and supporting test evidence in `evidence/`. Code, references and test outputs are excluded from the word limit.
