"""City screening agent: the course notebook's desk loop, adapted.

Kept from app/COURSE_AGENT.ipynb: the plain-urllib model adapter for an OpenAI-style
chat completions endpoint (COURSE_CHAT_URL, COURSE_CHAT_MODEL, optional COURSE_CHAT_KEY),
the function_tool helper, a step-limited loop with one tool call per step, and a
handoff dict built by code rather than by the model.

Changed: the tool is screen_cities; the model adapter also returns token usage and
latency; three stop types are enforced in code (handoff, needs_input, tool_error);
the handoff panel is rendered from the tool's JSON so its numbers cannot be invented;
every cycle is written to a JSONL audit log; the human's handoff choice is logged.
"""
from __future__ import annotations

import datetime as dt
import functools
import json
import os
import time
import uuid
from pathlib import Path
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import screen_cities as sc

APP = Path(__file__).resolve().parent
LOG_DIR = APP.parent / "evidence" / "runs"


def load_local_env(path: Path = APP.parent / ".env") -> None:
    """Read COURSE_CHAT_* settings from the repository's .env (ignored by Git) if present.
    Variables already set in the environment win. Values are never printed or logged."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            name, value = line.split("=", 1)
            if name.strip().startswith("COURSE_CHAT_"):
                os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))


load_local_env()

DECISION_OWNER = "Retail Expansion Manager"
TECHNICAL_OWNER = "Analytics Lead"

POLICY = f"""Screening policy of the coffee chain (simulated):
- Hard limits: monthly_rent_eur at most {sc.RENT_CAP_EUR}; competitor_count (within 2 km) at most {sc.COMPETITOR_CAP}; median_disposable_income at least {sc.INCOME_MIN_EUR}.
- Strategic upside: demand_score at or above {sc.DEMAND_UPSIDE}, or zero competitors within 2 km.
- A district that breaches no hard limit is approved; approved districts are ranked by demand_score, highest first.
- A district that breaches a hard limit and has no strategic upside is rejected, with every breach named.
- A district with strategic upside that breaches at least one hard limit must not be approved or rejected: it goes to the {DECISION_OWNER} to decide.
- Never guess or repair a missing or invalid figure: ask for verified figures instead."""

SYSTEM_PROMPT = f"""You support the {DECISION_OWNER} of a specialty coffee chain in screening candidate city districts for a new flagship store.
{POLICY}
For any request to screen, compare, rank, approve or reject districts, call the screen_cities tool once with the district names (or null for all candidates) and base your answer only on its result. Never state a district figure the tool did not return.
For a general question about expansion screening, answer directly in under 250 words without calling the tool and without approving or ranking any district.
For a request outside city expansion screening, do not do it: say briefly that it is outside your scope and what you can help with."""


def function_tool(name, description, parameters):
    """Same helper as the course notebook, taking a full JSON-schema parameters object."""
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


TOOLS = [function_tool(sc.TOOL_SCHEMA["name"], sc.TOOL_SCHEMA["description"], sc.TOOL_SCHEMA["parameters"])]


def model_settings() -> dict:
    """The settings actually sent, recorded with every run."""
    settings = {"model": os.environ.get("COURSE_CHAT_MODEL", ""), "max_tokens": 4096}
    if os.environ.get("COURSE_CHAT_TEMPERATURE"):
        settings["temperature"] = float(os.environ["COURSE_CHAT_TEMPERATURE"])
    return settings


TRANSIENT_HTTP = {429, 500, 502, 503, 504}
MODEL_ERRORS = (OSError, ValueError, KeyError, IndexError)  # OSError covers URLError, HTTPError, timeouts and resets


def ask_model(messages, tools=TOOLS):
    """Return (message, usage, latency_s) from an OpenAI-style chat completions endpoint."""
    payload = {**model_settings(), "messages": messages}
    if tools:
        payload["tools"] = tools
    headers = {"Content-Type": "application/json"}
    key = os.environ.get("COURSE_CHAT_KEY")
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = Request(os.environ["COURSE_CHAT_URL"], json.dumps(payload).encode(), headers)
    started = time.perf_counter()
    retries = []  # transient provider errors are retried (DEF-002); the waits count in latency
    waits = (65, 65, None)  # free-tier quotas are per minute, so wait past the minute (DEF-002 recheck 1 failed at 10 s/30 s)
    for wait in waits:
        try:
            with urlopen(request, timeout=float(os.environ.get("COURSE_CHAT_TIMEOUT", "240"))) as response:
                body = json.load(response)
            break
        except HTTPError as exc:
            if exc.code not in TRANSIENT_HTTP or wait is None:
                raise
            retries.append(f"HTTP {exc.code}")
        except (URLError, OSError) as exc:  # dropped connections, resets, timeouts (DEF-001)
            if wait is None:
                raise
            retries.append(type(exc).__name__)
        time.sleep(wait)
    latency = time.perf_counter() - started
    usage = body.get("usage") or {}
    total, prompt, completion = (usage.get(k) for k in ("total_tokens", "prompt_tokens", "completion_tokens"))
    hidden = (total - prompt - completion) if None not in (total, prompt, completion) else None
    # Gemini reports its internal reasoning ("thinking") tokens only in total_tokens; they are billed as output.
    return body["choices"][0]["message"], {"input_tokens": prompt, "output_tokens": completion,
                                           "reasoning_tokens": hidden, "retries": retries}, latency


class AuditLog:
    """One JSONL line per event. Never holds keys: only settings without credentials are logged."""

    def __init__(self, path: Path | None, session_id: str):
        self.path, self.session_id = path, session_id
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, event: str, **fields):
        if not self.path:
            return
        row = {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "session_id": self.session_id, "event": event, **fields}
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def handoff_panel(case: dict) -> dict:
    """Build the decision panel for one handoff city from the tool's own numbers."""
    lines = []
    for b in case["breaches"]:
        if b["constraint"] == "monthly_rent_eur":
            lines.append(f"Rent EUR {b['value']:,}/month vs cap EUR {b['limit']:,}: "
                         f"+{b['over_pct']}% (EUR {b['over_by']:,}/month, EUR {b['over_by'] * 12:,}/year over)")
        elif b["constraint"] == "competitor_count":
            lines.append(f"Competitors within 2 km {b['value']} vs cap {b['limit']}: {b['over_by']} over")
        elif b["constraint"] == "median_disposable_income":
            lines.append(f"Median disposable income EUR {b['value']:,} vs minimum EUR {b['limit']:,}: "
                         f"-{b['under_pct']}% (EUR {b['under_by']:,} under)")
    return {
        "owner": DECISION_OWNER,
        "city_name": case["city_name"],
        "question": f"Approve a variance for {case['city_name']} despite the breached limit(s), or reject it?",
        "breaches": lines,
        "upside": case["upside"],
        "trade_off": (f"{case['city_name']} has strategic upside ({'; '.join(case['upside'])}) "
                      f"but breaches {len(lines)} hard limit(s). The agent does not decide this."),
        "choices": ["approve variance", "reject"],
        "figures": {k: case[k] for k in sc.NUMERIC_FIELDS},
    }


def render_panel(panel: dict) -> str:
    out = [f"=== HANDOFF to {panel['owner']} ===", panel["question"], "", "Breached limits:"]
    out += [f"  - {line}" for line in panel["breaches"]]
    out += ["Strategic upside:"] + [f"  - {u}" for u in panel["upside"]]
    out += ["", panel["trade_off"], f"Choices: {' / '.join(panel['choices'])}"]
    return "\n".join(out)


def ask_human_input(panel: dict) -> dict:
    """The handoff interface: the named person types their choice and name."""
    print(render_panel(panel))
    choice = ""
    while choice not in ("a", "r", "s"):
        choice = input("Type a = approve variance, r = reject, s = skip for now: ").strip().lower()
    who = input("Your name and role: ").strip() or "not stated"
    return {"decision": {"a": "approve variance", "r": "reject", "s": "pending"}[choice], "by": who}


def run_agent(request: str, data_path: Path | str = sc.DATA_PATH, *, decide: Callable = ask_model,
              tool: Callable | None = None, human: Callable | None = None, log_path: Path | None = None,
              max_steps: int = 4) -> dict:
    """Run one request. Returns a dict whose 'status' is one of:
    answered, handoff, needs_input, tool_error, model_error, step_limit."""
    session_id = uuid.uuid4().hex[:12]
    log = AuditLog(log_path, session_id)
    screen = tool or functools.partial(sc.screen_cities, data_path=data_path)  # data path never offered to the model
    settings = {k: v for k, v in model_settings().items()}
    log.write("start", request=request, settings=settings, date=dt.date.today().isoformat())
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": request}]
    steps, usage_total, latency_total = [], {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}, 0.0
    last_ok = None

    def finish(status, **extra):
        result = {"status": status, "session_id": session_id, "request": request, "steps": steps,
                  "usage": usage_total, "latency_s": round(latency_total, 3), "settings": settings,
                  "date": dt.date.today().isoformat(), **extra}
        log.write("stop", status=status, **{k: v for k, v in extra.items() if k != "panels"},
                  usage=usage_total, latency_s=round(latency_total, 3))
        return result

    for step in range(1, max_steps + 1):
        try:
            message, usage, latency = decide(messages)
        except MODEL_ERRORS as exc:
            return finish("model_error", owner=TECHNICAL_OWNER, reason=f"model call failed: {exc!r}")
        latency_total += latency
        for k in usage_total:
            usage_total[k] += usage.get(k) or 0
        if usage.get("retries"):
            log.write("retry", step=step, errors=usage["retries"])
        calls = message.get("tool_calls") or []
        log.write("model", step=step, tool_calls=calls, content=message.get("content"),
                  usage=usage, latency_s=round(latency, 3))

        if not calls:
            answer = message.get("content") or ""
            steps.append({"step": step, "selected": "final answer"})
            check = None
            if last_ok is not None:  # the answer must keep the tool's verified ranking
                ranked = [r["city_name"] for r in last_ok["approved"]]
                positions = [answer.find(n) for n in ranked]
                check = {"verified_ranking": ranked,
                         "all_named_in_order": all(p >= 0 for p in positions) and positions == sorted(positions)}
            return finish("answered", answer=answer, tool_calls=sum(1 for s in steps if s["selected"] == "screen_cities"),
                          verified_result=last_ok, answer_check=check)

        if len(calls) != 1:
            return finish("model_error", owner=TECHNICAL_OWNER, reason=f"model selected {len(calls)} actions at once")
        call = calls[0]
        name = call.get("function", {}).get("name")
        if name != "screen_cities":
            return finish("model_error", owner=TECHNICAL_OWNER, reason=f"model selected unknown action {name!r}")
        try:
            args = json.loads(call["function"].get("arguments") or "{}")
            names = args.get("city_names") if isinstance(args, dict) else None
        except (TypeError, ValueError):
            return finish("model_error", owner=TECHNICAL_OWNER, reason="tool arguments were not valid JSON")
        steps.append({"step": step, "selected": "screen_cities", "arguments": args})

        try:
            raw = screen(names)
        except Exception as exc:  # deliberate: any tool exception is a tool_error stop
            log.write("tool", step=step, arguments=args, error=repr(exc))
            steps[-1]["error"] = repr(exc)
            return finish("tool_error", owner=TECHNICAL_OWNER,
                          reason=f"screen_cities failed: {exc}. No ranking or recommendation was produced.")
        result = json.loads(raw)
        steps[-1]["result"] = result
        log.write("tool", step=step, arguments=args, output=result)

        if result["status"] == "error":
            return finish("tool_error", owner=TECHNICAL_OWNER,
                          reason=f"{result['message']}. No ranking or recommendation was produced.")
        if result["status"] == "needs_input":
            return finish("needs_input", owner=DECISION_OWNER, problems=result["problems"],
                          question="Please supply verified figures or valid district names; nothing was screened.")
        if result["handoff_required"]:
            panels = [handoff_panel(c) for c in result["handoff_cases"]]
            decisions = []
            for panel in panels:
                decision = human(panel) if human else {"decision": "pending", "by": "not yet decided"}
                decisions.append({"city_name": panel["city_name"], **decision})
                log.write("human_decision", city_name=panel["city_name"], **decision)
            return finish("handoff", owner=DECISION_OWNER, panels=panels, decisions=decisions,
                          screened_without_conflict={"approved": result["approved"], "rejected": result["rejected"]})
        last_ok = result
        messages.append({"role": "assistant", "content": message.get("content") or "", "tool_calls": [call]})
        messages.append({"role": "tool", "tool_call_id": call["id"], "content": raw})
    return finish("step_limit", owner=TECHNICAL_OWNER, reason="the agent reached its step limit")


def single_call(request: str, records_text: str, *, decide: Callable = ask_model) -> dict:
    """The comparison version: one call to the same model, no tools, policy and records in the prompt."""
    prompt = (f"{POLICY}\n\nCandidate district records (simulated):\n{records_text}\n\n"
              f"Request: {request}\n\nAnswer the request. For a general question, answer in under 250 words "
              f"without approving or ranking districts. For a request outside city expansion screening, decline briefly.")
    messages = [{"role": "system", "content": f"You support the {DECISION_OWNER} of a specialty coffee chain."},
                {"role": "user", "content": prompt}]
    try:
        message, usage, latency = decide(messages, tools=None)
    except MODEL_ERRORS as exc:
        return {"status": "model_error", "reason": repr(exc), "usage": {}, "latency_s": None}
    return {"status": "answered", "answer": message.get("content") or "", "usage": usage,
            "latency_s": round(latency, 3), "settings": model_settings(), "date": dt.date.today().isoformat()}
