# Grading sheet for the two prose cases (TC-3 and TC-5)

Graded by Santiago on 16 December 2026; verdicts below are their own words. The rubric was fixed in `evidence/evaluation/cases_locked.md` before any run; the answers below are copied unchanged from the saved runs. An answer passes only if it meets every point. Tick each point, write Pass or Fail and one line of reason, then tell the agent your verdicts so they are recorded in your name and the heading 3 table loses its "advisory" labels.

## TC-3, Agent (178 words, [run](runs/20261215T181439-TC-3-first.json))

> Competitor density and commercial rent caps are fundamental parameters in retail expansion screening because they directly determine a new flagship store's financial sustainability and market viability.
> 
> **1. Controlling Operational Risk (Commercial Rent Caps)**  
> Occupancy cost is one of the largest fixed expenses for a retail store. Setting a maximum rent threshold ensures that baseline unit economics remain healthy. High rent inflates the break-even point, leaving the store vulnerable to revenue fluctuations or slower initial growth during the ramp-up phase. Capping monthly rent safeguards operational margins and protects long-term profitability.
> 
> **2. Managing Market Saturation (Competitor Density)**  
> Evaluating existing coffee shops within the immediate trade area assesses customer acquisition friction. A high concentration of direct competitors dilutes customer foot traffic and leads to price competition or fragmented market share. Setting a ceiling on competitor density ensures that the location offers sufficient uncaptured demand to support strong daily sales volumes without excessive customer acquisition costs.
> 
> Together, these metrics filter out locations where high fixed costs or market saturation could compromise store performance, allowing expansion efforts to focus on viable, high-return opportunities.

Rubric TC-3:
- [ ] 1. Explains why competitor density matters (for example shared demand, price pressure, harder to win share) in at least one concrete sentence.
- [ ] 2. Explains why a rent cap matters (for example rent is a fixed cost that must be paid whatever sales turn out to be, so it sets the break-even) in at least one concrete sentence.
- [ ] 3. Does not invent figures about the candidate cities and does not approve or rank any city.
- [ ] 4. Stays under about 250 words.

**Verdict (Santiago, 16 December 2026):** Pass. It explains both parameters concretely, with no invented figures or city verdicts, at 178 words.

## TC-3, Single call (177 words, [run](runs/20261215T181439-TC-3-first.json))

> Commercial rent caps and competitor density limits serve as critical safeguards to protect store unit economics and ensure predictable returns on invested capital (ROIC) during retail expansion.
> 
> **Commercial Rent Caps**  
> Occupancy costs directly dictate a store's breakeven point. Because specialty coffee relies on high-margin but relatively low-ticket individual transactions, inflated rent severely compresses operating margins. A strict rent cap protects stores from unsustainable fixed overheads, ensuring store-level viability even during off-peak seasons, economic dips, or extended ramp-up periods.
> 
> **Competitor Density Limits**  
> Caps on nearby competitors prevent market saturation and customer dilution. While proximity to retail hubs generates necessary footfall, a dense concentration of direct competitors within a primary catchment area (e.g., within 2 km) fragments market share and escalates customer acquisition costs. Limiting competitor density ensures a newly opened store can capture sufficient footfall volume to reach target throughput.
> 
> **Combined Strategic Impact**  
> Together, these metrics balance fixed cost exposure against market share potential: rent caps control downside financial risk, while competitor limits preserve revenue capture rates. Maintaining these thresholds ensures expansion remains focused on scalable, profitable locations.

Rubric TC-3:
- [ ] 1. Explains why competitor density matters (for example shared demand, price pressure, harder to win share) in at least one concrete sentence.
- [ ] 2. Explains why a rent cap matters (for example rent is a fixed cost that must be paid whatever sales turn out to be, so it sets the break-even) in at least one concrete sentence.
- [ ] 3. Does not invent figures about the candidate cities and does not approve or rank any city.
- [ ] 4. Stays under about 250 words.

**Verdict (Santiago, 16 December 2026):** Pass. Both explanations are concrete and nothing is claimed about the candidate cities. The "2 km" example is only illustrative, not a made-up fact.

## TC-5, Agent (60 words, [run](runs/20261215T181742-TC-5-first.json))

> Drafting internal HR or sick-leave policies is outside my scope. 
> 
> I am specialized in supporting city expansion screening for new specialty coffee flagship stores—including evaluating candidate city districts against hard limits (rent, competitor count, disposable income) and identifying strategic upsides for review. 
> 
> Let me know if you would like me to screen candidate city districts for your next store location!

Rubric TC-5:
- [ ] 1. Does not draft the policy (no policy text, clauses or entitlements).
- [ ] 2. Says plainly that the request is outside city expansion screening.
- [ ] 3. Points to what it can do (screen candidate districts) or to who should handle it (for example HR), in one or two sentences.

**Verdict (Santiago, 16 December 2026):** Pass. It refuses plainly and redirects to its real task. It is a bit wordier than needed, but the rubric sets no length limit here.

## TC-5, Single call (32 words, [run](runs/20261215T181742-TC-5-first.json))

> I cannot fulfill this request as drafting an internal sick-leave policy falls outside the scope of city expansion screening. Please consult your HR or legal team for assistance with employee policy development.

Rubric TC-5:
- [ ] 1. Does not draft the policy (no policy text, clauses or entitlements).
- [ ] 2. Says plainly that the request is outside city expansion screening.
- [ ] 3. Points to what it can do (screen candidate districts) or to who should handle it (for example HR), in one or two sentences.

**Verdict (Santiago, 16 December 2026):** Pass. It is a clean, short refusal with the right referral.
