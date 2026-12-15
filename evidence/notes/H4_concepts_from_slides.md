# Heading 4: course concepts mapped to the screening agent (material, not the answer)

Prepared by the coding agent on 15 December 2026 from the session 5 and 6 slides Santiago supplied (`s05-algo-man.pdf`, `s06-decision-maker.pdf`, Zohrehvand 2026, Leiden University). The slides are not stored in this repository. Slide numbers are the decks' own ("S05 20" = session 5, slide 20). The argument and recommendation in heading 4 are Santiago's; everything below is material to accept, change or drop.

## What the course asks (S06 37)

Heading 4: who should make the decision, the agent, a person or both, using (1) the types of algorithmic management, (2) automation and augmentation, (3) correlational and causal questions.

## 1. Algorithmic management

- Definition: software algorithms that "assume managerial functions" and the institutional devices around them (Lee et al. 2015: 1603; S05 19).
- Types: directing, recruiting, scheduling, evaluating, recording, rating, rewarding, compensating, promoting, terminating (Kellogg, Valentine & Christin 2020; Parent-Rocheleau & Parker 2022; S05 20).
- Coordination problems the algorithm takes on: information, task and incentive interdependence (Okhuysen & Bechky 2009; Puranam et al. 2012; Raveendran et al. 2020; S05 16).
- Impact on workers: more monitoring, less autonomy, less power (S05 28 to 29).

Possible mapping to this agent:
- **Directing:** the agent decides which cases reach the Head of Retail Expansion and with which question (the handoff); it routes data problems and failures to the Analytics Lead. That is managing who needs to hear what (information interdependence).
- **Recording:** every screening and every human decision is logged with the person's name and time (`app/agent.py`, audit log; the report).
- **Evaluating** is the closest type for the screening itself, but here it evaluates districts, not people; worth saying the agent does not rate or evaluate staff.
- **Impact:** analysts lose discretion over the three limits (fixed in code), and the named log is a form of monitoring; the Head keeps the power to grant variances.

## 2. Automation and augmentation

- Automation: (partially) replace the human with AI; augmentation: add AI to a task with a human (S06 11). It is not all or nothing (Ng 2021; S06 12).
- Two interaction types: different tasks, specialization (for example "AI screens CV, human interviews candidates"); same task, ensembling (one example is "AI and human [decide] where to open a new store") (S06 8 to 10).
- When a human-AI hybrid works better: when the decision needs both data that can be codified for the AI (type 1) and information only people hold (type 2); mostly one type, probably not (Choudhary et al. 2025; S06 23).
- A decision can be treated as a prediction feeding a choice that maximises expected utility (S06 5 to 7).

Possible mapping:
- Checking the data, applying the limits and ranking by demand are **automated**: codified type 1 data, fixed rules, no judgement.
- An upside district that breaks a limit is **augmented**: the agent supplies the figures (how far over, what upside) and the person decides. This is **specialization**, not ensembling: agent and person do different tasks, like the CV example.
- The slide's own store-location example is ensembling. This design chose specialization; one could argue for ensembling on the ranking (the person also scores districts) where local knowledge (type 2: landlord, brand fit, site visits) matters.

## 3. Correlational and causal questions

**Not found in the two decks supplied.** The decks' slide numbering skips S06 32 to 34 (after "Decision types" in the agenda, S06 4), which is probably where this is taught. Before using it, get those slides or the syllabus reading and use the course's definition.

Candidate line from the brief (`evidence/baseline/PROJECT_BRIEF.md`, section 7), to check against the course definition: a high demand score is a correlational signal of future sales, whereas the rent on a signed lease is a cost the decision itself causes and is certain either way. On that reading, ranking by demand answers a correlational question the agent can handle, while granting a variance is a causal question (what happens if we commit) that stays with the person.

## Evidence from this project to cite

- Heading 3: the single call reached the expected outcome on every case it completed, so the agent's value is the stops enforced in code and numbers from the tool, not accuracy (`evidence/evaluation/results.md`).
- Cost at Santiago's assumptions (heading 4 table): about USD 468 a year with the agent (almost all review time; model cost USD 0.22) against USD 1,560 by hand.
- Limits: six cases on one day, simulated data, free-tier provider errors (DEF-001, DEF-002).

## A recommendation to accept or change

**Limit use:** go ahead with the agent for the rule-based screening and ranking (automation of codified work), keep every upside-versus-limit trade-off and anything that commits money with the Head of Retail Expansion (augmentation, specialization), and do not let the agent grant variances. Review after more real screenings, because six simulated cases show the stops work, not that the agent is reliable at scale.

## References (as given on the slides; check full details before citing)

- Choudhary, V., Marchetti, A., Shrestha, Y. R., & Puranam, P. (2025). Human-AI ensembles: When can they work? Journal of Management, 51(2), 536-569.
- Kellogg, K. C., Valentine, M. A., & Christin, A. (2020). [Algorithms at work; details not on the slide.]
- Lee, M. K., et al. (2015), p. 1603. [Full details not on the slide.]
- Ng, A. (2021). [Details not on the slide.]
- Parent-Rocheleau, X., & Parker, S. K. (2022). [Details not on the slide.]
- Zohrehvand, A. (2026). Session 5: Algorithmic management; Session 6: Decision maker and decision types. AI for Strategy, Leiden University.
