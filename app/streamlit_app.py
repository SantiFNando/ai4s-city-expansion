"""Office web app for the city screening agent.

Launch from the repository root:  python -m streamlit run app/streamlit_app.py

It reuses app/agent.py unchanged: the same screen_cities tool, the same stops enforced
in code (handoff, needs_input, tool_error), the same handoff panel and the same JSONL
audit log. The person's handoff decision is taken here with buttons and logged.

Set APP_FAKE_MODEL=1 to use a scripted stand-in for the model (no API calls). The app
then shows a TEST MODE banner: such runs are tests of the interface, not real runs.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path

import streamlit as st

APP = Path(__file__).resolve().parent
sys.path.insert(0, str(APP))

import agent  # noqa: E402
import report  # noqa: E402
import screen_cities as sc  # noqa: E402

FAKE = os.environ.get("APP_FAKE_MODEL") == "1"
LOG_DIR = APP / "logs" / ("test-mode" if FAKE else "")  # Git-ignored; one audit file per day; test runs kept apart


def fake_decide(names):
    """Scripted stand-in for the model: one screen_cities call, then a short summary."""
    def decide(messages, tools=agent.TOOLS):
        last = messages[-1]
        usage = {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}
        if last["role"] == "tool":
            result = json.loads(last["content"])
            ranked = ", ".join(r["city_name"] for r in result.get("approved", [])) or "none"
            return {"content": f"[TEST MODE summary] Approved in rank order: {ranked}."}, usage, 0.0
        call = {"id": "fake-1", "type": "function",
                "function": {"name": "screen_cities", "arguments": json.dumps({"city_names": names})}}
        return {"content": "", "tool_calls": [call]}, usage, 0.0
    return decide


def candidate_names(path: Path) -> list[str]:
    try:
        return [r["city_name"] for r in json.loads(path.read_text(encoding="utf-8")) if isinstance(r, dict)]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def raise_timeout(_names):
    raise RuntimeError("Database connection timed out")


def log_path() -> Path:
    return LOG_DIR / f"{dt.date.today().isoformat()}.audit.jsonl"


def table(rows, with_breaches=False):
    out = []
    for r in rows:
        row = {"District": r["city_name"], "Demand score": r["demand_score"],
               "Rent (EUR/month)": r["monthly_rent_eur"], "Competitors (2 km)": r["competitor_count"],
               "Median income (EUR)": r["median_disposable_income"]}
        if with_breaches:
            row["Breached limits"] = "; ".join(
                f"{b['constraint']}: {b['value']} vs {b['limit']}" for b in r.get("breaches", []))
        out.append(row)
    return out


st.set_page_config(page_title="City expansion screening", layout="wide")
st.title("City expansion screening")
st.caption("For the Head of Retail Expansion. All district figures are simulated for this assignment.")
if FAKE:
    st.warning("TEST MODE: a scripted stand-in replaces the AI model. Results here are interface tests, not real runs.")

with st.sidebar:
    st.subheader("Screening rules")
    st.markdown(
        f"- Rent at most **EUR {sc.RENT_CAP_EUR:,}**/month\n"
        f"- At most **{sc.COMPETITOR_CAP}** competitors within 2 km\n"
        f"- Median disposable income at least **EUR {sc.INCOME_MIN_EUR:,}**\n"
        f"- Strategic upside: demand score **{sc.DEMAND_UPSIDE}+** or **no** competitors\n\n"
        "A district with upside that breaks a rule is never approved or rejected by the agent: "
        "it comes to you.")
    with st.expander("Test settings"):
        data_choice = st.radio("Candidate data", ["Candidate list (cities.json)", "Malformed test file"], index=0)
        simulate_failure = st.checkbox("Simulate a database failure")

data_path = APP / "data" / ("cities.json" if data_choice.startswith("Candidate") else "cities_malformed.json")
options = candidate_names(data_path)
chosen = st.multiselect("Districts to screen (leave empty for all candidates)", options)
request = (f"Screen {', '.join(chosen)}." if chosen else "Screen the full candidate portfolio.")
st.text(f"Request sent to the agent: {request}")

if st.button("Screen", type="primary"):
    with st.spinner("Screening... (the AI model can take up to a minute)"):
        kwargs = {"data_path": data_path, "log_path": log_path()}
        if simulate_failure:
            kwargs["tool"] = raise_timeout
        if FAKE:
            kwargs["decide"] = fake_decide(chosen or None)
        st.session_state["result"] = agent.run_agent(request, **kwargs)
        st.session_state["decided"] = {}

result = st.session_state.get("result")
if result:
    status = result["status"]
    st.divider()
    st.caption(f"Session {result['session_id']} · model {result['settings'].get('model') or 'not set'} · "
               f"{result['latency_s']} s · tokens {result['usage']}")
    screened = None
    if status == "answered":
        screened = result.get("verified_result")
        if screened is None:
            st.info(result.get("answer") or "(no answer)")
    elif status == "handoff":
        screened = result.get("screened_without_conflict")
    elif status == "needs_input":
        st.error("Stopped: the data needs checking. Nothing was screened or ranked.")
        for p in result.get("problems", []):
            st.write(f"- **{p['source']}**: {p['issue']}")
        st.write("Please supply verified figures, then screen again.")
    else:  # tool_error, model_error, step_limit
        st.error(f"Stopped ({status}): {result.get('reason')}")
        st.write(f"No ranking or recommendation was produced. This goes to the {result.get('owner')}.")

    if screened:
        st.subheader("Approved, ranked by demand score")
        st.dataframe(table(screened.get("approved", [])) or [{"District": "none"}], hide_index=True)
        st.subheader("Rejected")
        st.dataframe(table(screened.get("rejected", []), True) or [{"District": "none"}], hide_index=True)
        if status == "answered" and result.get("answer"):
            with st.expander("The AI model's summary (the tables above come from the screening tool)"):
                st.write(result["answer"])
                check = result.get("answer_check") or {}
                if check and not check.get("all_named_in_order"):
                    st.warning("The summary does not keep the tool's ranking: rely on the tables.")

    try:
        page = report.build_report_html(log_path(), result["session_id"])
        st.download_button("Download report (HTML)", page, file_name=f"screening-report-{result['session_id']}.html",
                           mime="text/html", help="Built from the audit log, with no AI call. Includes any decision recorded below once you make it.")
    except (OSError, ValueError) as exc:
        st.caption(f"Report unavailable: {exc}")

    for panel in result.get("panels", []):
        city = panel["city_name"]
        st.subheader(f"Your decision: {city}")
        st.write(panel["question"])
        st.markdown("**Breached limits**\n" + "\n".join(f"- {b}" for b in panel["breaches"]))
        st.markdown("**Strategic upside**\n" + "\n".join(f"- {u}" for u in panel["upside"]))
        st.caption(panel["trade_off"])
        done = st.session_state["decided"].get(city)
        if done:
            st.success(f"Recorded: {done['decision']} by {done['by']}")
            continue
        who = st.text_input("Your name and role", key=f"who-{city}")
        c1, c2 = st.columns(2)
        for col, label in ((c1, "approve variance"), (c2, "reject")):
            if col.button(label.capitalize(), key=f"{label}-{city}"):
                if not who.strip():
                    st.warning("Please enter your name and role first.")
                else:
                    agent.AuditLog(log_path(), result["session_id"]).write(
                        "human_decision", city_name=city, decision=label, by=who.strip())
                    st.session_state["decided"][city] = {"decision": label, "by": who.strip()}
                    st.rerun()


# ---- Explore other limits: a what-if screen in code only, never the official result ----
EXPLORE_KEYS = {"rent_cap_eur": ("Rent cap (EUR/month, at most)", 500),
                "competitor_cap": ("Competitors within 2 km (at most)", 1),
                "income_min_eur": ("Median income (EUR, at least)", 1000),
                "demand_upside": ("Demand score counted as upside (at or above)", 1)}


def restore_official_limits():
    for key in EXPLORE_KEYS:
        st.session_state[f"explore-{key}"] = sc.OFFICIAL_LIMITS[key]
    st.session_state.pop("explore_result", None)


for key in EXPLORE_KEYS:
    st.session_state.setdefault(f"explore-{key}", sc.OFFICIAL_LIMITS[key])

st.divider()
with st.expander("Explore other limits (what-if, not the official screening)"):
    st.caption("Try other limits on the same districts. This runs the screening rules in code only, with no AI "
               "call. Results here are marked as exploration, are logged as such, and never replace the official "
               "screening or the decisions above.")
    cols = st.columns(4)
    for col, (key, (label, step)) in zip(cols, EXPLORE_KEYS.items()):
        col.number_input(label, min_value=0, step=step, key=f"explore-{key}")
    limits = {key: int(st.session_state[f"explore-{key}"]) for key in EXPLORE_KEYS}
    changed = {k: (sc.OFFICIAL_LIMITS[k], v) for k, v in limits.items() if v != sc.OFFICIAL_LIMITS[k]}
    b1, b2 = st.columns(2)
    b2.button("Restore official limits", on_click=restore_official_limits)
    if b1.button("Explore with these limits"):
        explored = json.loads(sc.screen_cities(chosen or None, data_path, limits=limits))
        official = json.loads(sc.screen_cities(chosen or None, data_path))
        agent.AuditLog(log_path(), "explore-" + dt.datetime.now().strftime("%H%M%S")).write(
            "exploration", request=request, limits=limits, official_limits=sc.OFFICIAL_LIMITS,
            output=explored, note="what-if only; not an official screening")
        st.session_state["explore_result"] = {"explored": explored, "official": official, "changed": changed}

    ex = st.session_state.get("explore_result")
    if ex:
        if ex["changed"]:
            st.info("EXPLORATION with changed limits: " + "; ".join(
                f"{EXPLORE_KEYS[k][0]}: official {a:,}, explored {b:,}" for k, (a, b) in ex["changed"].items()))
        else:
            st.info("These are the official limits: the exploration matches the official screening.")
        explored = ex["explored"]
        if explored.get("status") != "ok":
            st.error("The data needs checking first; nothing was explored.")
        else:
            def outcome(result):
                out = {r["city_name"]: "approved" for r in result.get("approved", [])}
                out.update({r["city_name"]: "rejected" for r in result.get("rejected", [])})
                out.update({r["city_name"]: "your decision" for r in result.get("handoff_cases", [])})
                return out
            before, after = outcome(ex["official"]), outcome(explored)
            st.dataframe([{"District": name, "Official limits": before.get(name, ""),
                           "Explored limits": after[name],
                           "Changed": "yes" if before.get(name) != after[name] else ""}
                          for name in sorted(after)], hide_index=True)
