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
DATA_FILES = {"Netherlands list (11 districts, simulated)": "cities_netherlands.json",
              "Original 7 districts (the graded cases)": "cities.json",
              "Malformed test file": "cities_malformed.json"}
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


def landmarks(path: Path) -> dict:
    """Real places in each district, for orientation only; the screening never uses them."""
    try:
        return {r["city_name"]: r.get("landmarks") or [] for r in json.loads(path.read_text(encoding="utf-8"))
                if isinstance(r, dict) and "city_name" in r}
    except (OSError, ValueError, TypeError):
        return {}


LANDMARKS: dict = {}


def load_photos() -> dict:
    """Freely licensed Wikimedia Commons photos, shown by link (never stored in the repo)."""
    try:
        return json.loads((APP / "data" / "district_images.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


PHOTOS = load_photos()


def show_photo(city: str, where=st, width="stretch") -> None:
    photo = PHOTOS.get(city)
    if not photo:
        return
    lic = (f"[{photo['license']}]({photo['license_url']})" if photo.get("license_url") else photo["license"])
    where.image(photo["image_url"], width=width, alt=photo["shows"])
    where.caption(f"{photo['shows']}. Photo: {photo['author']}, {lic}, via "
                  f"[Wikimedia Commons]({photo['source_page']}). Loaded from the internet.")


def table(rows, with_breaches=False):
    out = []
    for r in rows:
        row = {"District": r["city_name"], "Demand score": r["demand_score"],
               "Rent (EUR/month)": r["monthly_rent_eur"], "Competitors (2 km)": r["competitor_count"],
               "Median income (EUR)": r["median_disposable_income"]}
        if LANDMARKS.get(r["city_name"]):
            row["Notable places"] = ", ".join(LANDMARKS[r["city_name"]])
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
        data_choice = st.radio("Candidate data", list(DATA_FILES), index=0)
        simulate_failure = st.checkbox("Simulate a database failure")

data_path = APP / "data" / DATA_FILES[data_choice]
options = candidate_names(data_path)
LANDMARKS = landmarks(data_path)
chosen = st.multiselect("Districts to screen (leave empty for all candidates)", options)
request = (f"Screen {', '.join(chosen)}." if chosen else "Screen the full candidate portfolio.")
st.text(f"Request sent to the agent: {request}")

MISSING = [k for k in ("COURSE_CHAT_URL", "COURSE_CHAT_MODEL", "COURSE_CHAT_KEY") if not os.environ.get(k)]
if MISSING and not FAKE:
    st.error("The AI model is not set up on this computer, so screening is switched off. Create a file named "
             "`.env` in the repository folder with " + ", ".join(f"`{k}`" for k in MISSING) +
             " as the README describes, then restart the app.")

if st.button("Screen", type="primary", disabled=bool(MISSING) and not FAKE):
    with st.spinner("Screening... (the AI model can take up to a minute)"):
        kwargs = {"data_path": data_path, "log_path": log_path()}
        if simulate_failure:
            kwargs["tool"] = raise_timeout
        if FAKE:
            kwargs["decide"] = fake_decide(chosen or None)
        st.session_state["result"] = agent.run_agent(request, **kwargs)
        st.session_state["decided"] = {}
        st.session_state.pop("explore_result", None)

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
        shown = [r["city_name"] for r in screened.get("approved", []) + screened.get("rejected", [])
                 if r["city_name"] in PHOTOS]
        if shown:
            with st.expander(f"Photos of the screened districts ({len(shown)})"):
                cols = st.columns(3)
                for i, city in enumerate(shown):
                    cols[i % 3].markdown(f"**{city}**")
                    show_photo(city, cols[i % 3])
        if status == "answered" and result.get("answer"):
            with st.expander("The AI model's summary (the tables above come from the screening tool)"):
                st.write(result["answer"])
                check = result.get("answer_check") or {}
                if check and not check.get("all_named_in_order"):
                    st.warning("The summary does not keep the tool's ranking: rely on the tables.")

    try:
        page = report.build_report_html(log_path(), result["session_id"], LANDMARKS, PHOTOS)
        st.download_button("Download report (HTML)", page, file_name=f"screening-report-{result['session_id']}.html",
                           mime="text/html", help="Built from the audit log, with no AI call. Includes any decision recorded below once you make it.")
    except (OSError, ValueError) as exc:
        st.caption(f"Report unavailable: {exc}")

    for panel in result.get("panels", []):
        city = panel["city_name"]
        st.subheader(f"Your decision: {city}")
        st.write(panel["question"])
        if LANDMARKS.get(city):
            st.caption("Notable places: " + ", ".join(LANDMARKS[city]))
        show_photo(city, width=420)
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


# ---- Refine the shortlist: a what-if filter in code only, never the official result ----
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
screened_now = None
if result and result["status"] in ("answered", "handoff"):
    screened_now = result.get("verified_result") or result.get("screened_without_conflict")
base_names = [r["city_name"] for r in (screened_now or {}).get("approved", [])]

if base_names:
    st.subheader("Refine the shortlist")
    st.markdown(
        "**Purpose:** narrow the approved districts above to a shorter list by applying stricter limits than "
        "the official ones, for example a lower rent budget or a higher income floor. It helps you prioritise "
        "among districts that already passed; it cannot approve a district the screening rejected or sent to "
        "you for a decision.")
    st.caption(f"Applies to the {len(base_names)} approved district(s) of screening {result['session_id']}. Runs "
               "in code only, with no AI call. The official result and your decisions above stay as they are; "
               "the refinement is logged and shown in the report as a what-if.")
    cols = st.columns(4)
    for col, (key, (label, step)) in zip(cols, EXPLORE_KEYS.items()):
        col.number_input(label, min_value=0, step=step, key=f"explore-{key}")
    limits = {key: int(st.session_state[f"explore-{key}"]) for key in EXPLORE_KEYS}
    changed = {k: (sc.OFFICIAL_LIMITS[k], v) for k, v in limits.items() if v != sc.OFFICIAL_LIMITS[k]}
    b1, b2 = st.columns(2)
    b2.button("Restore official limits", on_click=restore_official_limits)
    if b1.button("Refine shortlist"):
        narrowed = json.loads(sc.screen_cities(base_names, data_path, limits=limits))
        kept = narrowed.get("approved", [])
        dropped = narrowed.get("rejected", []) + narrowed.get("handoff_cases", [])
        agent.AuditLog(log_path(), result["session_id"]).write(
            "narrowing", limits=limits, official_limits=sc.OFFICIAL_LIMITS, input_approved=base_names,
            kept=[r["city_name"] for r in kept], dropped=dropped,
            note="what-if filter on the approved list; not an official screening")
        st.session_state["explore_result"] = {"kept": kept, "dropped": dropped, "changed": changed}

    ex = st.session_state.get("explore_result")
    if ex:
        if ex["changed"]:
            st.info("WHAT-IF with changed limits: " + "; ".join(
                f"{EXPLORE_KEYS[k][0]}: official {a:,}, yours {b:,}" for k, (a, b) in ex["changed"].items()))
        else:
            st.info("These are the official limits: the shortlist is the same as the approved list above.")
        st.markdown(f"**Still approved under your limits, ranked by demand** ({len(ex['kept'])})")
        st.dataframe(table(ex["kept"]) or [{"District": "none"}], hide_index=True)
        st.markdown(f"**Dropped by your limits** ({len(ex['dropped'])})")
        st.dataframe(table(ex["dropped"], True) or [{"District": "none"}], hide_index=True)
