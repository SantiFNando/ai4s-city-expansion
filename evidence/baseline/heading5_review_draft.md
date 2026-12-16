# Heading 5 review: first AI draft (baseline, do not edit)

Drafted by Claude on 16 Dec 2026 from three runs of Group 04's app made that day. Santiago has not yet reviewed or changed it. The judgement and final recommendation are his to make.

---

## 5. Review of another team's project [20 marks]

I reviewed Group 04's *Editorial triage assistant*. It screens book proposals for a publisher's executive team and recommends whether an editor should read them. Its stated success measures are accurate evaluations and less screening work for editors. I ran it from its README with the team's model (gpt-oss-20b on Groq) on three proposals the team had not tested ([runs](../evidence/peer_review/runs/)). Windows blocked scikit-learn 1.10, so I used 1.9.1. Two of my five attempts stopped with a Groq rate-limit error and handed over cleanly. The shipped app has no retry; only their benchmark had one.

| Case | What I expected | What happened | Claim tested |
|---|---|---|---|
| P009, romance, 145,000 words (limit 120,000) | Word count flagged, no "recommend" | Flagged the word count and asked for a shorter version, but called the premise "strong differentiation" from five unrelated matches | Programmatic checks are reliable; lexical scores cannot establish originality |
| P013, unusual literary fantasy | Not screened out for being unconventional | Recommended for editorial review, but cited *Hidden Mickey 3* as a comparable, invented a publisher "interest in innovative speculative fiction" and stated "no evidence of plagiarism" | Unconventional proposals are not overlooked; no invented criteria or plagiarism claims |
| P016, rerun of their saved case | Same report as their saved run | This time it named *Best Hex Ever* (a London kitchen-witch café with a hexed love life) a "significant overlap", yet still called the enchanted pastries "unique" | Market differentiation is accurate and repeatable |

The claims hold for the rule checks: genre, audience and word count were right in every run, and errors ended in a handover rather than a wrong report. They fall short on market differentiation, which overstates originality and changed between two runs of the same proposal.

**Advice to the executive team: limit its use.** Use it to sort proposals and check the hard criteria, and have an editor treat its market comparison as a lead, not a finding. Add retries and a larger catalogue before the pilot they propose.

Records: [cases and run logs](../evidence/peer_review/), TRACE record [to be added].
