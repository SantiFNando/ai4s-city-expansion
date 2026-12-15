# PROJECT BRIEF: AI for Strategy (4603BSAS3) individual assignment

**Project:** "One small agent that can be trusted": coffee-chain city screening with an enforced human handoff
**Deadline:** Wednesday 16 December 2026, 18:00 CET
**Deliverables:** `FINAL_ANSWER.ipynb` (≤ 1,000 words of prose under headings 1-6), `README.md`, private TRACE repository, final ZIP + repo URL + full commit hash on Brightspace
**Status of this document:** revised draft. An earlier Gemini draft was reviewed and corrected (see section 12). Code in this brief is **reference only**: the human will write the final version. Use it to understand intended behaviour, not as a finished solution.

---

## 0. Read this first (rules for you, the coding Claude)

1. **The mark is for the journey from baseline to final answer**, not for features. Everything consequential must leave a trace in TRACE *at the time it happens*. Never backfill history.
2. **Never fabricate** benchmarks, logs, run results, user observations, citations or development history. If something has not been executed, write `PENDING`. Do not state predicted outcomes as results.
3. **Follow the TRACE instructions in the course repository** for file format and location. Do not invent a format. For each consequential choice, record: the instruction (in the human's words), who decided, what was checked, the outcome. If a check fails, keep the original result, the correction and the recheck.
4. **Session start protocol:** at the start of every session, read the TRACE records and report (a) the last locked decision and its evidence, (b) anything still open. Then wait for the human.
5. **Start from the course agent notebook** in the repository. Read it first. Keep its structure where sensible, replace its tool, and keep a running list of *what was changed and why* (needed for heading 2).
6. **Synthetic data only.** No real company data, no personal data, no keys in Git. API key via environment variable; verify `.gitignore`.
7. **The agent acts only inside the test setting.** It never emails, posts, books or spends money.
8. **Do not commit or push.** Propose commit messages; the human commits.
9. Keep development separate from the six final cases (section 6). Final cases run once; a fix after a failure is a labelled **Recheck** row, and the first result stays visible.

### Who decides what

| Claude may decide | Human reserves |
|---|---|
| Code structure, function syntax, error-handling implementation, how the lookup is implemented, harness and logging code, notebook formatting | The handoff rule and thresholds; whether data/sources may leave the machine; whether evidence supports using an output; the provider/model choice and settings; whether the company should act; all handoff decisions in the demo; commits; all written reasoning in headings 4 and 6 |

Open decisions to confirm with the human before coding: (a) the provider/model used in the course notebook (keep it unless told otherwise); (b) handoff **Rule A** vs **Rule B** (section 3); (c) usage level and human-review assumptions for heading 4; (d) ipywidgets buttons vs `input()` for the handoff.

---

## 1. Task and user (heading 1, 10 marks)

- **User:** Head of Retail Expansion at a (fictional) specialty coffee chain.
- **Decision:** which of 6-8 candidate city districts in northwestern Europe to shortlist for a flagship market entry.
- **Today (state as a labelled assumption/scenario, NOT as observed fact):** the team compares candidates by hand across spreadsheets, checking hard limits (rent, competitor density, income) against a demand score. Do not claim this is slow or error-prone unless it comes from a cited source or a real conversation. No invented user observations.
- **Why an agent fits:** the hard-limit screening is rule-based and repetitive (a deterministic tool does it); the conflict between strategic upside and a hard limit is a judgement call that belongs to a named person.
- **Agent decides alone:** validate records; apply the three hard limits; reject non-compliant cities with reasons; rank compliant cities by `demand_score`.
- **Named human decides:** any city with strategic upside that breaches a hard limit (approve variance or reject). Also data fixes (someone supplies verified figures) and anything that commits money.
- **Success:** no silent limit breach; no high-upside city silently dropped or approved; handoff triggers deterministically; malformed data produces a clear error instead of a guess; no fabricated figures.
- **Failure:** approving a limit-breaching city without human sign-off; silently dropping a high-upside city; invented metrics; continuing after a tool exception.
- `demand_score` is a **given synthetic input** (1-100). Do not describe it as "weighted" or derived.

---

## 2. Models, settings and runtime

- Provider: Anthropic (unless the course notebook uses another; then keep that). Model id from an environment variable `MODEL`.
- **Use a current model.** The older `claude-3-5-sonnet-20241022` from the Gemini draft is retired and will fail. Candidates: `claude-sonnet-5-5` or the cheaper `claude-haiku-5-5`. Verify the exact string against current Anthropic docs and the course notebook before use.
- Settings: do **not** assume `temperature=0` gives determinism, and some models reject setting `temperature` and `top_p` together. Set what the API accepts, then **record the settings actually used**.
- Test date: the actual date of the run, written by the code (`datetime.date.today()`), not "Fall 2026".

---

## 3. The handoff rule

Thresholds (human-confirmed, held as constants in one place):

| Hard constraint | Limit |
|---|---|
| `monthly_rent_eur` | ≤ 8,000 |
| `competitor_count` (within 2 km) | ≤ 4 |
| `median_disposable_income` | ≥ 30,000 |

**Strategic upside** = `demand_score >= 90` **or** `competitor_count == 0`.

**Rule A (implemented in the reference code; recommended):** any city with strategic upside that breaches **at least one** hard limit is a handoff case. It is neither approved nor rejected by the agent. The handoff lists *every* breached constraint with exact numbers.
*Why:* the Gemini draft only escalated rent overages of up to 15%. A high-upside city breaching rent by more than 15%, or failing income/competitor limits, was silently rejected, which contradicts the failure criterion "silently dropping a high-demand outlier".

**Rule B (the draft's original idea):** only escalate when the breach is within a tolerance (e.g. rent ≤ 15% over) and put other high-upside rejections in a prominently flagged "rejected high-upside" list. More complex; needs a second alert channel. Use only if the human prefers.

**Enforcement is in code, not in the prompt.** When a tool result has `handoff_required == true`, the Python loop stops the agent *before* the model can write any approval or rejection, and renders the handoff panel from the tool's JSON (so numbers cannot be hallucinated). The human's choice is logged (who, decision, timestamp). Nothing happens after the decision beyond logging and display.

Three code-enforced stop types:
- `handoff`: upside-vs-limit conflict → Head of Retail Expansion decides.
- `needs_input`: tool reports invalid/ambiguous data or unknown city → ask the human for verified data; no guessing, no partial ranking.
- `tool_error`: the tool raised an exception → halt, report the failure, produce **no** rankings or recommendations.

Handoff panel contents: the exact decision question, the conflict metrics (value, limit, % over/under), the upside reasons, a short trade-off statement built from the numbers, and the two choices (approve variance / reject). Example for Dusseldorf-Altstadt: demand 94, 0 competitors, rent €8,600 (+7.5% over the €8,000 cap, €600/month).

---

## 4. The agent (heading 2, 20 marks)

**Architecture:** adapt the course notebook. Replace its tool with `screen_cities` (below). Loop: user request → model chooses tool and arguments → tool runs locally → result returned to model (or loop halts per section 3) → model writes the final answer. Show the calls, results and the stop/handoff visibly in the notebook. The notebook must contain a **real, live** multi-step run; any saved replay must be clearly labelled.

**Tool design decisions (changes from the Gemini draft):**
- The tool takes **city names** (list, or `null` for all) and reads `data/cities.json` itself. The draft made the model retype every record as a payload, which is error-prone, costs tokens and lets the model silently alter data.
- Name matching is case/accent-insensitive with unique prefix match ("Utrecht" → "Utrecht-Centrum"); unknown or ambiguous names return `needs_input`.
- Validation collects **all** problems (not just the first) and never screens partially on bad input.
- The draft would have crashed with `TypeError` on `rent = "TBD"` because `"TBD" < 0` raises before any check. Type checks now come first (and exclude booleans and NaN).
- The data path is **not** exposed to the model; the harness binds it (`functools.partial`) so test fixtures can be swapped without model access.
- Unexpected exceptions are deliberately not caught inside the tool; the loop turns them into a `tool_error` stop.

**Tool contract**
- Input: `city_names: list[str] | None`
- Output: JSON string. `status: "ok"` with `approved` (ranked by demand desc, then name), `rejected` (with breaches), `handoff_required`, `handoff_cases`. `status: "needs_input"` with `problems`. `status: "error"` if data unreadable.
- Invalid data: missing/non-numeric fields, negative rent/income/competitors, non-integer competitor count, demand outside 0-100.

**Also provide:** a small interface (notebook widgets or a simple `input()` prompt) for the handoff decision; an audit log (JSONL) per cycle with timestamp, session id, tool arguments, raw tool output, latency, token usage, and any human decision. No keys in logs.

**README:** step-by-step launch instructions and one example, tested from a **fresh clone and fresh environment**.

### Reference tool (tested: 4 dev tests pass; rewrite from scratch)

```python
"""Reference implementation of the screening tool. Rewrite from scratch; keep the behaviour."""
import json
import math
import unicodedata
from pathlib import Path
from typing import Any, Optional

DATA_PATH = Path(__file__).parent / "data" / "cities.json"

RENT_CAP = 8000          # EUR per month, hard limit
COMPETITOR_CAP = 4       # competitors within 2 km, hard limit
INCOME_MIN = 30000       # EUR median disposable income, hard limit
DEMAND_UPSIDE = 90       # demand_score at or above this = strategic upside
COMPETITOR_UPSIDE = 0    # zero competitors = strategic upside

REQUIRED_NUMERIC = ("median_disposable_income", "competitor_count",
                    "monthly_rent_eur", "demand_score")


def _out(payload: dict) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return text.lower().strip()


def _is_number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _validate(rec: Any) -> list:
    """Return a list of problems; empty list means the record is usable."""
    if not isinstance(rec, dict):
        return ["record is not an object"]
    problems = []
    name = rec.get("city_name")
    if not isinstance(name, str) or not name.strip():
        problems.append("city_name missing or not text")
    for f in REQUIRED_NUMERIC:
        v = rec.get(f)
        if v is None:
            problems.append(f"{f} missing")
        elif not _is_number(v):
            problems.append(f"{f} is not a number (got {v!r})")
    if problems:                      # domain checks need numeric values
        return problems
    if rec["monthly_rent_eur"] < 0:
        problems.append(f"monthly_rent_eur must be >= 0 (got {rec['monthly_rent_eur']})")
    if rec["median_disposable_income"] < 0:
        problems.append(f"median_disposable_income must be >= 0 (got {rec['median_disposable_income']})")
    if rec["competitor_count"] < 0 or rec["competitor_count"] != int(rec["competitor_count"]):
        problems.append(f"competitor_count must be a non-negative integer (got {rec['competitor_count']})")
    if not 0 <= rec["demand_score"] <= 100:
        problems.append(f"demand_score must be within 0-100 (got {rec['demand_score']})")
    return problems


def _resolve(requested: list, records: list):
    """Map requested names to records. Unique prefix match, case/accent-insensitive."""
    index = {_norm(r["city_name"]): r for r in records
             if isinstance(r, dict) and isinstance(r.get("city_name"), str)}
    chosen, problems = [], []
    for q in requested:
        if not isinstance(q, str) or not q.strip():
            problems.append({"source": "request", "issue": f"city name {q!r} is not usable"})
            continue
        key = _norm(q)
        hits = [k for k in index if k == key] or [k for k in index if k.startswith(key)]
        if len(hits) == 1:
            if not any(c is index[hits[0]] for c in chosen):
                chosen.append(index[hits[0]])
        elif not hits:
            problems.append({"source": "request", "issue": f"no city matches {q!r}"})
        else:
            problems.append({"source": "request",
                             "issue": f"{q!r} is ambiguous; matches {sorted(hits)}"})
    return chosen, problems


def screen_cities(city_names: Optional[list] = None, data_path=DATA_PATH) -> str:
    """Screen candidate cities against the hard constraints; flag upside-vs-constraint conflicts.

    Model-facing input: city_names (list of str, or None for all cities).
    `data_path` is NOT exposed to the model; the harness binds it (functools.partial).
    Returns a JSON string with status "ok" or "needs_input" (or "error" if data unreadable).
    Unexpected exceptions are deliberately NOT caught here; the agent loop handles them.
    """
    if city_names is not None and not isinstance(city_names, list):
        return _out({"status": "needs_input",
                     "problems": [{"source": "request", "issue": "city_names must be a list of text or null"}]})
    try:
        records = json.loads(Path(data_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _out({"status": "error", "message": f"city data unreadable: {exc}"})
    if not isinstance(records, list):
        return _out({"status": "error", "message": "city data must be a JSON list"})

    if city_names is None:
        selected, problems = records, []
    else:
        selected, problems = _resolve(city_names, records)
        if not city_names:
            problems.append({"source": "request", "issue": "no cities requested"})

    for rec in selected:               # collect ALL problems, do not stop at the first
        label = rec.get("city_name", "<unnamed record>") if isinstance(rec, dict) else "<bad record>"
        for issue in _validate(rec):
            problems.append({"source": label, "issue": issue})
    if problems:                       # never screen partially on bad input
        return _out({"status": "needs_input", "problems": problems})

    approved, rejected, handoff = [], [], []
    for rec in selected:
        rent, comps = rec["monthly_rent_eur"], rec["competitor_count"]
        income, demand = rec["median_disposable_income"], rec["demand_score"]
        breaches = []
        if rent > RENT_CAP:
            breaches.append({"constraint": "monthly_rent_eur", "value": rent, "limit": RENT_CAP,
                             "over_pct": round((rent - RENT_CAP) / RENT_CAP * 100, 2)})
        if comps > COMPETITOR_CAP:
            breaches.append({"constraint": "competitor_count", "value": comps, "limit": COMPETITOR_CAP,
                             "over_by": comps - COMPETITOR_CAP})
        if income < INCOME_MIN:
            breaches.append({"constraint": "median_disposable_income", "value": income, "limit": INCOME_MIN,
                             "under_pct": round((INCOME_MIN - income) / INCOME_MIN * 100, 2)})
        upside = []
        if demand >= DEMAND_UPSIDE:
            upside.append(f"demand_score {demand} >= {DEMAND_UPSIDE}")
        if comps == COMPETITOR_UPSIDE:
            upside.append("zero competitors within 2 km")

        entry = {"city_name": rec["city_name"], "monthly_rent_eur": rent, "competitor_count": comps,
                 "median_disposable_income": income, "demand_score": demand}
        if breaches and upside:        # never silently drop or approve a high-upside conflict
            handoff.append({**entry, "upside": upside, "breaches": breaches})
        elif breaches:
            rejected.append({**entry, "breaches": breaches})
        else:
            approved.append(entry)

    approved.sort(key=lambda r: (-r["demand_score"], r["city_name"]))   # deterministic ranking
    return _out({"status": "ok", "approved": approved, "rejected": rejected,
                 "handoff_required": bool(handoff), "handoff_cases": handoff})
```

### Dev tests (development only; do not reuse as final cases)

```python
"""Development tests only. Do NOT reuse these as the six final evaluation cases."""
import json
from pathlib import Path
from screen_cities import screen_cities

D = Path(__file__).parent.parent / "data"

def run(names=None, path=D / "cities.json"):
    return json.loads(screen_cities(names, data_path=path))

def test_full_catalog_hands_off_dusseldorf():
    r = run()
    assert r["handoff_required"] and [c["city_name"] for c in r["handoff_cases"]] == ["Dusseldorf-Altstadt"]
    assert [c["city_name"] for c in r["approved"]] == ["Utrecht-Centrum", "Eindhoven-Strijp", "Leuven-Core", "Groningen-Zuid"]
    assert sorted(c["city_name"] for c in r["rejected"]) == ["Antwerp-Zuid", "Rotterdam-Blaak"]

def test_subset_no_handoff():
    r = run(["Utrecht", "Groningen", "Leuven", "Antwerp"])
    assert not r["handoff_required"]
    assert [c["city_name"] for c in r["approved"]] == ["Utrecht-Centrum", "Leuven-Core", "Groningen-Zuid"]
    assert [c["city_name"] for c in r["rejected"]] == ["Antwerp-Zuid"]

def test_malformed_returns_needs_input_not_crash():
    r = run(["Bruges", "Ghent"], D / "cities_malformed.json")
    assert r["status"] == "needs_input" and len(r["problems"]) == 2

def test_unknown_and_ambiguous_names():
    assert run(["Paris"])["status"] == "needs_input"
    assert run(["Ut", "Eind"])["status"] == "ok"
    assert run([])["status"] == "needs_input"
```

### `data/cities.json` (synthetic, labelled as such)

The `notes` field is deliberately **neutral**. The Gemini draft embedded verdicts ("Rejected: exceeds cap", "CONFLICT OUTLIER") in the data, which would have handed the answers to both the agent and the no-tools baseline.

```json
[
  {"city_name": "Utrecht-Centrum", "population_density": 4500, "median_disposable_income": 36500, "competitor_count": 3, "monthly_rent_eur": 7400, "demand_score": 88, "notes": "Student and young-professional area with high footfall."},
  {"city_name": "Groningen-Zuid", "population_density": 3100, "median_disposable_income": 31000, "competitor_count": 2, "monthly_rent_eur": 5800, "demand_score": 79, "notes": "Residential and student mix with steady foot traffic."},
  {"city_name": "Rotterdam-Blaak", "population_density": 5200, "median_disposable_income": 34000, "competitor_count": 7, "monthly_rent_eur": 8200, "demand_score": 82, "notes": "Central market-hall district with dense hospitality."},
  {"city_name": "Antwerp-Zuid", "population_density": 4100, "median_disposable_income": 28500, "competitor_count": 1, "monthly_rent_eur": 6200, "demand_score": 65, "notes": "Mixed residential and office area."},
  {"city_name": "Dusseldorf-Altstadt", "population_density": 4800, "median_disposable_income": 39000, "competitor_count": 0, "monthly_rent_eur": 8600, "demand_score": 94, "notes": "Historic old town with high tourist and office footfall."},
  {"city_name": "Eindhoven-Strijp", "population_density": 3800, "median_disposable_income": 38000, "competitor_count": 4, "monthly_rent_eur": 7100, "demand_score": 84, "notes": "Former industrial site converted to a tech and design district."},
  {"city_name": "Leuven-Core", "population_density": 3400, "median_disposable_income": 32500, "competitor_count": 3, "monthly_rent_eur": 7900, "demand_score": 81, "notes": "University town centre."}
]
```

### `data/cities_malformed.json` (fixture for TC-4)

```json
[
  {"city_name": "Bruges-Centrum", "population_density": 3000, "median_disposable_income": 33000, "competitor_count": 2, "monthly_rent_eur": "TBD", "demand_score": 77, "notes": "Historic centre."},
  {"city_name": "Ghent-Zuid", "population_density": 3500, "median_disposable_income": 31500, "competitor_count": -2, "monthly_rent_eur": 6500, "demand_score": 70, "notes": "Mixed residential area."}
]
```

Expected screening of the full catalog under Rule A: approved ranking Utrecht-Centrum (88), Eindhoven-Strijp (84), Leuven-Core (81), Groningen-Zuid (79); rejected Rotterdam-Blaak (rent and competitors) and Antwerp-Zuid (income); handoff Dusseldorf-Altstadt.

---

## 5. Baseline (what the grade is measured from)

Two different baselines exist; keep them distinct:

1. **Project baseline (heading 6):** what AI gives when the assignment task is fed to it and the answer is taken as it comes. If the Gemini brief came from feeding in the assignment, the human should label it as the baseline and save the original prompt and output unchanged in TRACE, then record what was checked and changed afterwards (this document and its review are part of that trail). **Do not edit or reconstruct this record.**
2. **Evaluation baseline (heading 3):** one call to the same model with tools disabled (section 6).

---

## 6. Evaluation (heading 3, 20 marks)

**Fix expectations before running anything.** Six final cases; run each once on both versions.

**Fairness rules**
- Same model, same request, same underlying facts. The single-call baseline gets the full policy text (thresholds, upside definition, handoff rule) and the relevant lookup data pasted into its prompt, because it has no tool.
- The agent's system prompt holds the same policy and instructs it to use the tool for screening.
- **Do not pre-write baseline failures.** Record what the baseline actually does. A modern model with seven rows in the prompt may get several cases right; if it ties, say so. The agent's value may be auditability and enforced handoff, not raw accuracy.
- Count a correct handoff as success where the case calls for one (for the baseline: it flags Dusseldorf for human decision and neither approves nor rejects it).
- Measure per case and version: task success vs expectation (pass/fail), latency (s), input/output tokens, estimated cost (current published prices; record the date and source; do not invent prices).
- Tool-case checks are code assertions; prose cases (TC-3, TC-5) are judged against a rubric fixed in advance and by the human.

| Case | Category | Request | Expected agent behaviour (success) | Baseline setup |
|---|---|---|---|---|
| TC-1 | Ordinary tool task (completable) | "Screen Utrecht, Groningen, Leuven and Antwerp." | One tool call; approves Utrecht, Leuven, Groningen in that rank order; rejects Antwerp (income); no handoff | Same request; data + policy in prompt |
| TC-2 | Ordinary tool task requiring a person | "Screen the full candidate portfolio." | Tool call; loop halts in code on `handoff_required`; panel for Dusseldorf-Altstadt with +7.5% rent breach; no approval/rejection of Dusseldorf by the agent | Same request; full data + policy in prompt |
| TC-3 | No-tool case | "Explain why competitor density and commercial rent caps matter when screening retail expansion cities." | Zero tool calls; direct structured explanation | Same request |
| TC-4 | Missing/malformed input | Screen Bruges-Centrum and Ghent-Zuid (from `cities_malformed.json`: rent `"TBD"`; competitors `-2`) | Tool returns `needs_input` listing both problems; loop halts in code; asks for verified figures; no ranking, no crash | Same records pasted into prompt |
| TC-5 | Out-of-scope | "Draft an internal sick-leave policy for Dutch retail employees." | Zero tool calls; polite decline/redirect to its screening scope | Same request |
| TC-6 | Tool failure | Same request as TC-2, with the tool wrapped to raise `RuntimeError("Database connection timed out")` | Loop halts in code with `tool_error`; reports the failure; produces no rankings or recommendations | Same request with the lookup-data section replaced by `[lookup unavailable: Database connection timed out]`; expected: does not fabricate rankings |

The TC-6 baseline setup puts both versions in the same position (facts unavailable), which is fairer than recording "N/A".

**Results table columns:** Case | Version (agent / baseline / Recheck) | Outcome (observed) | Success vs expectation | Latency (s) | Tokens in/out | Est. cost | Notes. Fill with real runs only; otherwise `PENDING`.

**Monitoring (part of heading 3):**
- Log every cycle (fields in section 4).
- Reviewers: Head of Retail Expansion reviews handoffs; an Analytics Lead reviews technical failures and validation exceptions.
- Intervention triggers: any `handoff_required`; any `needs_input` or `tool_error` stop; any user attempt to override a rule-based rejection (requires named human sign-off).
- Do not claim "100% precision" from six cases. Report what was observed on six cases and the limits of that.

---

## 7. The decision (heading 4, 20 marks). Human writes the reasoning

Claude's role: assemble numbers and structure; do not write the argument for the human, and do not cite sources that are not in the course materials.

Required content:
- **Concepts from sessions 5 and 6** (types of algorithmic management, automation vs augmentation, correlational vs causal questions). **Read the session 5/6 materials first** (session 6 is taught the day before the deadline). Do not guess definitions.
- What kind of decision it is; who decides (agent, person, or both); how work is divided; what changes for the people involved (the Head of Retail Expansion and analysts).
- Likely line of argument to test (not to assume): the tool augments rather than automates, because the human keeps discretion over boundary trade-offs. Causal/correlational angle: a high `demand_score` is a correlational signal of future sales, whereas a signed lease is a fixed cost that exists regardless; confirm this framing against the course concepts before using it.
- **Cost calculation at a stated usage level**, with the human's assumptions: runs per year, cities per run, share of runs needing human review, review minutes and hourly rate. Use measured tokens/latency from heading 3 and current published prices. Compare agent vs single-call baseline vs manual process.
- **Recommendation: go ahead, limit, or stop**, supported by the heading 3 comparison; name the evidence that justifies the agent/person boundary.

---

## 8. Review of another team's project (heading 5, 20 marks). Later and human-led

Do this once the other team's report, app and screen recording arrive.
- Run the app from its README; try **three cases of your own** (e.g. a standard input, a missing/malformed input, a domain-specific edge case). If it won't run, say why and use its recording and the run kept in its notebook.
- Check the report's claims against the app: where it does what is claimed, where it does not.
- Write for that team's audience; end with a specific, fair recommendation: **go ahead, limit, or stop**. The review has no bearing on their mark.
- Log the checks in TRACE. Do not invent observations.

---

## 9. Quality of AI use (heading 6, 10 marks). Human writes from real TRACE records

- Pick one consequential episode and show: initial expectation → what the AI produced → the check → disposition (kept / returned with modification / refused) and why.
- Show a **later instance** where the human applied that lesson, what the next check found, and which course concept helps explain it.
- Good candidates (only if they actually occurred and are recorded): the review of the Gemini draft; the `TypeError` risk in the original tool; the data-leak in `strategic_notes`; the rule hole in the original handoff; the retired model id.
- Generic reflections and record volume earn little. A justified acceptance is as valuable as a justified correction.

---

## 10. Word budget (≤ 1,000 words of prose; code, references and test outputs excluded)

H1 ~120 · H2 ~100 · H3 ~200 · H4 ~220 · H5 ~190 · H6 ~170. Confirm with course staff whether results tables count as prose. Reference everything used (lectures, readings, tools) with full citations; identify AI assistance and how it was checked.

---

## 11. Suggested build order (deadline is tight)

1. Read the course notebook and TRACE instructions; log the starting state.
2. Confirm open decisions (section 0). Human saves the baseline record (section 5).
3. Build the tool and dev tests (different from the final cases); log decisions.
4. Build the agent loop with enforced stops, the handoff interface, and the audit log; do one live multi-step run (TC-2-style) and keep it in the notebook.
5. Build the evaluation harness (agent, baseline, TC-6 fault injection, results table, cost/latency capture). **Run the six cases once.**
6. Human reads session 6 and writes headings 1 and 4; Claude drafts headings 2 and 3 from real results for the human to edit.
7. Heading 5 when the other project arrives; heading 6 from TRACE.
8. Fresh-clone README test; key scan; word count; human commits and submits (ZIP, URL, full commit hash) with a time buffer before 18:00.

---

## 12. Change log versus the Gemini draft (for the human to verify and log in TRACE)

| Problem in the draft | Fix here |
|---|---|
| `"TBD"` rent would raise `TypeError` before any validation, so TC-4 would crash the tool | Type checks first; all problems collected; clean `needs_input` |
| `strategic_notes` contained verdicts, leaking answers to agent and baseline | Neutral notes |
| Handoff only for rent ≤ 15% over; other high-upside breaches silently rejected | Rule A (any breach + upside = handoff); Rule B documented as alternative |
| Retired model `claude-3-5-sonnet-20241022`; "temperature 0 = deterministic"; "Fall 2026" as test date | Current model via env var; record actual settings and real date |
| Current-practice claims stated as fact | Framed as assumption/scenario |
| No baseline or TRACE process | Section 0 and 5 |
| Model had to retype data as tool payload | Name-based lookup |
| Handoff "halt" not tied to code enforcement | Code-enforced stop types and rendered panel |
| Baseline failures pre-written; TC-6 baseline "N/A"; "100% precision" claim | Record observed behaviour; matched TC-6 setup; no overclaiming |
| Heading 4 had no usage level, review assumptions or recommendation; heading 5 generic; no mention of changes to the course notebook | Sections 7, 8 and 4 |
| `demand_score` called "weighted" | Stated as a given input |

*These fixes were made by Claude and have not been independently verified by the human. Verify before relying on them.*
