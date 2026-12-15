"""Development tests for the agent loop, using a scripted fake model (no API calls).

These check that the stops are enforced in code whatever the model says.
They are NOT the six final cases, which use the real model.
"""
import json
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP))

import agent  # noqa: E402

DATA = APP / "data"


def scripted(*messages):
    """A fake model that returns the given messages in order, with fixed usage and latency."""
    queue = list(messages)
    seen = []

    def decide(msgs, tools=agent.TOOLS):
        seen.append(json.loads(json.dumps(msgs)))
        return queue.pop(0), {"input_tokens": 100, "output_tokens": 20}, 0.5
    decide.seen = seen
    return decide


def call(names, cid="c1"):
    return {"content": "", "tool_calls": [{"id": cid, "type": "function",
            "function": {"name": "screen_cities", "arguments": json.dumps({"city_names": names})}}]}


def test_handoff_stops_before_the_model_can_answer(tmp_path):
    fake = scripted(call(None), {"content": "I approve Dusseldorf."})
    r = agent.run_agent("Screen all", decide=fake, log_path=tmp_path / "log.jsonl")
    assert r["status"] == "handoff" and len(fake.seen) == 1
    panel = r["panels"][0]
    assert panel["city_name"] == "Dusseldorf-Altstadt"
    assert "+7.5% (EUR 600/month, EUR 7,200/year over)" in panel["breaches"][0]
    assert r["decisions"][0]["decision"] == "pending"
    events = [json.loads(l)["event"] for l in (tmp_path / "log.jsonl").read_text().splitlines()]
    assert events == ["start", "model", "tool", "human_decision", "stop"]


def test_human_choice_is_logged(tmp_path):
    fake = scripted(call(["Dusseldorf"]))
    r = agent.run_agent("Screen Dusseldorf", decide=fake, human=lambda p: {"decision": "reject", "by": "Test HRE"},
                        log_path=tmp_path / "log.jsonl")
    assert r["decisions"][0] == {"city_name": "Dusseldorf-Altstadt", "decision": "reject", "by": "Test HRE"}


def test_completable_task_answers_and_checks_ranking():
    fake = scripted(call(["Utrecht", "Groningen", "Leuven", "Antwerp"]),
                    {"content": "Approved: Utrecht-Centrum, Leuven-Core, Groningen-Zuid. Antwerp-Zuid rejected."})
    r = agent.run_agent("Screen four", decide=fake)
    assert r["status"] == "answered" and r["tool_calls"] == 1
    assert r["answer_check"]["all_named_in_order"] is True
    assert r["usage"] == {"input_tokens": 200, "output_tokens": 40, "reasoning_tokens": 0}


def test_answer_that_reorders_is_flagged():
    fake = scripted(call(["Utrecht", "Groningen", "Leuven"]),
                    {"content": "Groningen-Zuid, Utrecht-Centrum, Leuven-Core."})
    assert agent.run_agent("x", decide=fake)["answer_check"]["all_named_in_order"] is False


def test_malformed_data_stops_with_needs_input():
    fake = scripted(call(["Bruges", "Ghent"]))
    r = agent.run_agent("x", data_path=DATA / "cities_malformed.json", decide=fake)
    assert r["status"] == "needs_input" and len(r["problems"]) == 2 and len(fake.seen) == 1


def test_tool_exception_stops_with_tool_error():
    def broken(names):
        raise RuntimeError("Database connection timed out")
    fake = scripted(call(None))
    r = agent.run_agent("x", decide=fake, tool=broken)
    assert r["status"] == "tool_error" and "timed out" in r["reason"] and len(fake.seen) == 1


def test_no_tool_answer_and_unknown_action():
    r = agent.run_agent("explain", decide=scripted({"content": "Because rent is fixed."}))
    assert r["status"] == "answered" and r["tool_calls"] == 0 and r["answer_check"] is None
    bad = {"content": "", "tool_calls": [{"id": "x", "function": {"name": "book_lease", "arguments": "{}"}}]}
    assert agent.run_agent("x", decide=scripted(bad))["status"] == "model_error"


def test_model_failure_is_a_stop():
    def down(msgs, tools=None):
        raise TimeoutError("no answer")
    assert agent.run_agent("x", decide=down)["status"] == "model_error"


def test_connection_reset_is_a_stop_not_a_crash():  # DEF-001
    def reset(msgs, tools=None):
        raise ConnectionResetError(10054, "forcibly closed")
    assert agent.run_agent("x", decide=reset)["status"] == "model_error"
    assert agent.single_call("x", "[]", decide=reset)["status"] == "model_error"


def test_ask_model_retries_transient_errors(monkeypatch):  # DEF-002
    import io
    from urllib.error import HTTPError
    body = json.dumps({"choices": [{"message": {"content": "ok"}}],
                       "usage": {"prompt_tokens": 3, "completion_tokens": 1, "total_tokens": 6}}).encode()
    attempts = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout):
        attempts.append(1)
        if len(attempts) == 1:
            raise HTTPError(req.full_url, 503, "Service Unavailable", {}, None)
        if len(attempts) == 2:
            raise ConnectionResetError(10054, "reset")
        return Resp(body)

    monkeypatch.setattr(agent, "urlopen", fake_urlopen)
    monkeypatch.setattr(agent.time, "sleep", lambda s: None)
    monkeypatch.setenv("COURSE_CHAT_URL", "https://example.invalid/v1/chat/completions")
    msg, usage, _ = agent.ask_model([{"role": "user", "content": "hi"}])
    assert msg["content"] == "ok" and usage["retries"] == ["HTTP 503", "ConnectionResetError"]
    assert usage["reasoning_tokens"] == 2
