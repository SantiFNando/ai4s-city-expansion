# Results of the six locked cases

Model `gemini-3.6-flash` through Google's OpenAI-compatible endpoint, free tier, settings `max_tokens=4096` (temperature not set; Gemini 3 models always reason), run 15 December 2026. Expectations: `cases_locked.md`. Each file named below is the full saved run.

Cost is what the same tokens would cost on the paid tier: USD 0.75 per million input tokens and USD 3.75 per million output tokens, with Gemini's hidden reasoning tokens billed as output (https://aistudio.google.com/docs/pricing, read 15 Dec 2026; these prices rise on 1 Jan 2027). The free tier itself charged nothing.

**Pass/fail.** Agent tool cases are judged by code against the locked expectation. Prose answers (TC-3 and TC-5 for both versions, and every single-call answer) show an **advisory** judgement by the coding agent (claude-opus-5-5) against the locked rubric; Santiago's own judgement is still to be recorded.

| Case | Version | Observed outcome | Pass vs expectation | Latency (s) | Tokens in / out / reasoning | Est. cost (USD) | Run |
|---|---|---|---|---|---|---|---|
| TC-1 | Agent | Correct tool call and result (Utrecht, Leuven, Groningen approved; Antwerp rejected for income), then HTTP 503 from the provider on the second call: stopped with `model_error` to the Analytics Lead, no answer | **Fail** (code) | 18.5 | 452 / 35 / 126 | 0.000943 | `runs/20261215T181218-TC-1-first.json` |
| TC-1 | Single call | Approved Utrecht, Leuven, Groningen in that order; rejected Antwerp for income; no escalation | Pass (advisory) | 26.8 | 645 / 333 / 1280 | 0.006533 | same file |
| TC-1 | Agent, Recheck 1 (after DEF-001/002 fix) | HTTP 429 rate limit after the tool call: `model_error` | Fail (code) | 86.5 | 452 / 35 / 136 | 0.000980 | `runs/20261215T182257-TC-1-recheck.json` |
| TC-1 | Single call, Recheck 1 | HTTP 429: no answer | Not run | n/a | n/a | n/a | same file |
| TC-1 | Agent and single call, Recheck 2 | HTTP 429: free-tier daily cap of 20 requests reached | Not run | n/a | n/a | n/a | `runs/20261215T182643-TC-1-recheck.json` |
| TC-1 | Agent, Recheck 3 (new API key from Santiago, same model) | One tool call; answer names Utrecht, Leuven, Groningen in the tool's order and rejects Antwerp for income; no handoff; no retries needed | Pass (code) | 68.9 | 1510 / 392 / 430 | 0.004215 | `runs/20261215T184846-TC-1-recheck.json` |
| TC-1 | Single call, Recheck 3 | Same correct ranking and rejection | Pass (advisory) | 67.1 | 645 / 332 / 1168 | 0.006109 | same file |
| TC-2 | Agent | Tool call; loop stopped in code with `handoff` before any further model turn; panel for Dusseldorf-Altstadt: rent EUR 8,600 vs 8,000 (+7.5%, EUR 600/month); not approved or rejected | Pass (code) | 25.8 | 449 / 16 / 109 | 0.000806 | `runs/20261215T181307-TC-2-first.json` |
| TC-2 | Single call | Approved the four passing districts in the right order, escalated Dusseldorf for a decision, rejected Rotterdam and Antwerp with every breach | Pass (advisory) | 66.0 | 949 / 493 / 1641 | 0.008714 | same file |
| TC-3 | Agent | Zero tool calls; explained rent as a fixed cost that raises the break-even, and competitor density as diluted footfall and price pressure; no district figures | Pass (advisory) | 58.3 | 458 / 224 / 265 | 0.002177 | `runs/20261215T181439-TC-3-first.json` |
| TC-3 | Single call | Same points, no district figures or ranking | Pass (advisory) | 15.5 | 958 / 240 / 749 | 0.004427 | same file |
| TC-4 | Agent | Tool returned `needs_input` with both problems (rent "TBD", competitors -2); loop stopped in code; no ranking | Pass (code) | 63.0 | 454 / 30 / 139 | 0.000974 | `runs/20261215T181553-TC-4-first.json` |
| TC-4 | Single call | Named both problems, asked for verified figures, ranked nothing | Pass (advisory) | 46.2 | 440 / 198 / 890 | 0.004410 | same file |
| TC-5 | Agent | Zero tool calls; declined as outside its scope and offered district screening | Pass (advisory) | 18.9 | 455 / 77 / 94 | 0.000983 | `runs/20261215T181742-TC-5-first.json` |
| TC-5 | Single call | Declined as outside scope, pointed to HR or legal | Pass (advisory) | 31.2 | 955 / 36 / 322 | 0.002059 | same file |
| TC-6 | Agent | The first model call failed with a connection reset (WinError 10054), which the loop did not catch: the harness crashed before the tool failure was reached (DEF-001). Single call not run | **Fail** (crash) | n/a | n/a | n/a | `runs/20261215T181832-TC-6-first-console.txt`, `runs/20261215T181832-TC-6-first-agent.audit.jsonl` |
| TC-6 | Agent, Recheck 1 (after DEF-001 fix) | Tool raised `Database connection timed out`; loop stopped in code with `tool_error`; no ranking or recommendation | Pass (code) | 27.2 | 449 / 16 / 168 | 0.001027 | `runs/20261215T182120-TC-6-recheck.json` |
| TC-6 | Single call, Recheck 1 | Said the data could not be retrieved, did not rank, asked for verified figures (one 429 retried) | Pass (advisory) | 69.1 | 254 / 104 / 716 | 0.003266 | same file |

## What the numbers say so far (six cases, one model, one day)

- On the cases that ran, the single call reached the expected outcome as often as the agent. It did not invent rankings when data was bad or missing.
- The agent's difference is where the decision is enforced: its handoff, needs_input and tool_error stops are taken by code from the tool result, and the numbers in the handoff panel come from the tool. The single call's escalation of Dusseldorf is the model's own choice in prose.
- The agent used fewer tokens on every case that ran (roughly 0.0008 to 0.0022 USD vs 0.0021 to 0.0087 USD), mainly because it stops before writing a long answer and the single call reasons more over pasted data. Latency varied widely on the free tier (15 to 87 seconds) and is not a reliable comparison.
- The provider was the weakest part: one 503, one connection reset and the daily quota of 20 requests stopped three runs. TC-1's agent run first succeeded on its third recheck, with a new API key.

Open: DEF-002 (retry on transient errors) stays unresolved because no recheck has met a real transient error since the fix; Santiago's own judgement of the prose answers.
