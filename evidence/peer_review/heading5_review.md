## 5. Review of another team's project [20 marks]

I reviewed Group 04's *Editorial triage assistant*. It screens book proposals for a publisher's executive team and recommends whether an editor should read them, aiming for accurate evaluations and less screening work. I ran it from its README with the team's model (gpt-oss-20b on Groq) on three proposals they had not tested, once each ([runs](evidence/peer_review/runs/)). Two of my five attempts stopped on a Groq rate limit and handed over cleanly; the shipped app has no retry, only their benchmark had one.

| Case and why I chose it | Expected | What happened | Claim tested |
|---|---|---|---|
| P009: romance, 145,000 words, over the 120,000 limit | Word count flagged | Flagged it and asked for a shorter version, but called the premise "strong differentiation" from five unrelated matches | Rule checks are reliable; similarity scores cannot show originality |
| P013: unusual literary fantasy, the kind they fear screening loses | Not screened out | Recommended for review, but cited a Disney adventure as comparable, invented a publisher "interest in innovative speculative fiction" and stated "no evidence of plagiarism" | Unconventional books are not overlooked; no invented criteria |
| P016: their own saved case, run again | Same report | Named *Best Hex Ever* (a London kitchen-witch café, hexed love life) a "significant overlap", yet called the enchanted pastries "unique" | Market comparison is accurate and repeatable |

Their saved P016 run, in the team's own evidence, called the same overlap "shared conventions"; my rerun called it significant. The rule checks held in every run. The market comparison did not: it overstated originality and changed between runs.

For the executive team this matters. A near-copy of a published book could reach editors labelled distinctive, and the business case's "75% appropriate recommendations" rests on judgements that moved between two runs of one proposal. With one run per case my sample is small, but it points the same way.

**Advice: limit its use.** Use it to sort proposals and check genre, audience and length, and have editors treat its market comparison as a lead, not a finding. Proceed to their pilot once repeat runs give the same verdict, the comparable books are relevant, and the app retries on provider errors.

Records: [cases and run logs](evidence/peer_review/), TRACE record `20261216-save-the-first-ai-draft-of-the-heading-5-peer`.
