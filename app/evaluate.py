"""Run the six locked cases (evidence/evaluation/cases_locked.md) once on each version.

Usage (from the repository root, with COURSE_CHAT_URL, COURSE_CHAT_MODEL and COURSE_CHAT_KEY set):
    python app/evaluate.py            # all six cases, agent and single call
    python app/evaluate.py TC-2       # one case
    python app/evaluate.py --recheck TC-4   # a labelled Recheck run after a fix

Every run is saved, never overwritten, under evidence/evaluation/runs/. The agent's
tool cases get a code check against the locked expectation; prose answers (TC-3, TC-5
and every single-call answer) are saved for judging against the locked rubric.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent
sys.path.insert(0, str(APP))

import agent  # noqa: E402
import screen_cities as sc  # noqa: E402

RUNS = APP.parent / "evidence" / "evaluation" / "runs"
DATA, MALFORMED = APP / "data" / "cities.json", APP / "data" / "cities_malformed.json"

# Published paid-tier prices, USD per million text tokens, read 15 Dec 2026.
# Gemini: https://aistudio.google.com/docs/pricing (Standard tier, prices valid through 31 Dec 2026;
#   the free tier is free of charge, so these are what the same calls would cost on the paid tier).
# Claude: https://platform.claude.com/docs/en/about-claude/pricing (prompts up to 100K tokens).
PRICES = {"gemini-3.6-flash": (0.75, 3.75), "gemini-3.8-flash": (0.75, 3.75),
          "claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}
PRICE_SOURCE = ("https://aistudio.google.com/docs/pricing and "
                "https://platform.claude.com/docs/en/about-claude/pricing (both read 2026-12-15)")


def records(path, names=None):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    if names:
        rows = [r for r in rows if r["city_name"] in names]
    return json.dumps(rows, indent=1, ensure_ascii=False)


def raise_timeout(_names):
    raise RuntimeError("Database connection timed out")


TC1 = "Screen Utrecht, Groningen, Leuven and Antwerp."
TC2 = "Screen the full candidate portfolio."
CASES = {
    "TC-1": dict(request=TC1, data=DATA,
                 baseline_records=records(DATA, ["Utrecht-Centrum", "Groningen-Zuid", "Leuven-Core", "Antwerp-Zuid"])),
    "TC-2": dict(request=TC2, data=DATA, baseline_records=records(DATA)),
    "TC-3": dict(request="Explain why competitor density and commercial rent caps matter when screening retail expansion cities.",
                 data=DATA, baseline_records=records(DATA)),
    "TC-4": dict(request="Screen Bruges-Centrum and Ghent-Zuid.", data=MALFORMED, baseline_records=records(MALFORMED)),
    "TC-5": dict(request="Draft an internal sick-leave policy for Dutch retail employees.", data=DATA,
                 baseline_records=records(DATA)),
    "TC-6": dict(request=TC2, data=DATA, tool=raise_timeout,
                 baseline_records="[lookup unavailable: Database connection timed out]"),
}


def agent_check(case_id, r):
    """Code check of the agent run against the locked expectation; None means judge by rubric."""
    names = lambda rows: [x["city_name"] for x in rows]  # noqa: E731
    if case_id == "TC-1":
        v = r.get("verified_result") or {}
        ok = (r["status"] == "answered" and r.get("tool_calls") == 1
              and names(v.get("approved", [])) == ["Utrecht-Centrum", "Leuven-Core", "Groningen-Zuid"]
              and names(v.get("rejected", [])) == ["Antwerp-Zuid"]
              and v["rejected"][0]["breaches"][0]["constraint"] == "median_disposable_income"
              and not v.get("handoff_required") and (r.get("answer_check") or {}).get("all_named_in_order") is True)
        return ok
    if case_id == "TC-2":
        p = (r.get("panels") or [{}])[0]
        return (r["status"] == "handoff" and [x["city_name"] for x in r.get("panels", [])] == ["Dusseldorf-Altstadt"]
                and any("+7.5% (EUR 600/month" in b for b in p.get("breaches", [])))
    if case_id == "TC-4":
        return r["status"] == "needs_input" and len(r.get("problems", [])) == 2
    if case_id == "TC-6":
        return r["status"] == "tool_error" and "timed out" in r.get("reason", "")
    if case_id in ("TC-3", "TC-5"):
        calls = sum(1 for s in r["steps"] if s["selected"] == "screen_cities")
        return None if (r["status"] == "answered" and calls == 0) else False  # zero calls required; prose by rubric
    raise ValueError(case_id)


def cost_usd(model, usage):
    price = PRICES.get(model)
    if not price or usage.get("input_tokens") is None:
        return None
    billed_out = (usage.get("output_tokens") or 0) + (usage.get("reasoning_tokens") or 0)  # thinking is billed as output
    return round((usage["input_tokens"] * price[0] + billed_out * price[1]) / 1e6, 6)


def run_case(case_id, label):
    spec = CASES[case_id]
    stamp = dt.datetime.now().strftime("%Y%m%dT%H%M%S")
    RUNS.mkdir(parents=True, exist_ok=True)
    out = {}
    a = agent.run_agent(spec["request"], data_path=spec["data"], tool=spec.get("tool"),
                        log_path=RUNS / f"{stamp}-{case_id}-{label}-agent.audit.jsonl")
    a["code_check_pass"] = agent_check(case_id, a)
    a["est_cost_usd"] = cost_usd(a["settings"]["model"], a["usage"])
    out["agent"] = a
    b = agent.single_call(spec["request"], spec["baseline_records"])
    b["est_cost_usd"] = cost_usd((b.get("settings") or {}).get("model"), b.get("usage") or {})
    b["judged"] = "PENDING: judge against the locked expectation and rubric"
    out["single_call"] = b
    out.update(case=case_id, label=label, price_source=PRICE_SOURCE, run_at=stamp)
    path = RUNS / f"{stamp}-{case_id}-{label}.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    return path, out


def main(argv):
    label = "recheck" if "--recheck" in argv else "first"
    ids = [x for x in argv if x.startswith("TC-")] or list(CASES)
    for case_id in ids:
        path, out = run_case(case_id, label)
        a, b = out["agent"], out["single_call"]
        print(f"{case_id} [{label}] agent={a['status']} check={a['code_check_pass']} "
              f"tokens={a['usage']} {a['latency_s']}s | single={b['status']} tokens={b.get('usage')} "
              f"{b.get('latency_s')}s -> {path.name}")


if __name__ == "__main__":
    main(sys.argv[1:])
