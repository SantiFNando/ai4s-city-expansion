"""Interface tests for the Streamlit app with the scripted model (APP_FAKE_MODEL=1, no API calls).

These test the interface only; they are not runs of the six final cases.
"""
import json
from pathlib import Path

import pytest

st_testing = pytest.importorskip("streamlit.testing.v1")
APP_FILE = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_FAKE_MODEL", "1")
    at = st_testing.AppTest.from_file(APP_FILE, default_timeout=30)
    at.run()
    return at


def click(at, label):
    next(b for b in at.button if b.label == label).click().run()


def test_full_portfolio_shows_tables_and_handoff_then_logs_decision(app, tmp_path, monkeypatch):
    at = app
    assert any("TEST MODE" in w.value for w in at.warning)
    click(at, "Screen")
    assert not at.exception
    headers = [s.value for s in at.subheader]
    assert "Approved, ranked by demand score" in headers and "Your decision: Dusseldorf-Altstadt" in headers
    approved = at.dataframe[0].value
    assert list(approved["District"]) == ["Utrecht-Centrum", "Eindhoven-Strijp", "Leuven-Core", "Groningen-Zuid"]
    click(at, "Reject")  # no name yet
    assert any("enter your name" in w.value for w in at.warning)
    at.text_input(key="who-Dusseldorf-Altstadt").input("Test user, HRE").run()
    click(at, "Reject")
    assert any("Recorded: reject by Test user, HRE" in s.value for s in at.success)


def test_malformed_file_stops_with_needs_input(app):
    at = app
    at.radio[0].set_value("Malformed test file").run()
    click(at, "Screen")
    assert any("data needs checking" in e.value for e in at.error)
    assert not [s for s in at.subheader if s.value.startswith("Approved")]


def test_simulated_failure_stops_with_tool_error(app):
    at = app
    at.checkbox[0].check().run()
    click(at, "Screen")
    assert any("tool_error" in e.value for e in at.error)
    assert not [s for s in at.subheader if s.value.startswith("Approved")]


def test_subset_answers_without_handoff(app):
    at = app
    at.multiselect[0].set_value(["Utrecht-Centrum", "Antwerp-Zuid"]).run()
    click(at, "Screen")
    assert list(at.dataframe[0].value["District"]) == ["Utrecht-Centrum"]
    assert list(at.dataframe[1].value["District"]) == ["Antwerp-Zuid"]
    assert not [s for s in at.subheader if s.value.startswith("Your decision")]


def test_report_includes_results_and_recorded_decision(app):
    import sys
    sys.path.insert(0, str(Path(APP_FILE).parent))
    import report
    at = app
    click(at, "Screen")
    at.text_input(key="who-Dusseldorf-Altstadt").input("Test user, HRE").run()
    click(at, "Approve variance")
    session = at.session_state["result"]["session_id"]
    log = Path(APP_FILE).parent / "logs" / "test-mode"
    page = report.build_report_html(sorted(log.glob("*.audit.jsonl"))[-1], session)
    assert "Utrecht-Centrum" in page and "Antwerp-Zuid" in page
    assert "Decision: approve variance</strong>. By: Test user, HRE" in page
    assert "monthly_rent_eur: 8,600 vs limit 8,000 (+7.5%)" in page
    assert at.get("download_button")


def test_report_for_needs_input_lists_problems(app):
    import report
    at = app
    at.radio[0].set_value("Malformed test file").run()
    click(at, "Screen")
    session = at.session_state["result"]["session_id"]
    log = sorted((Path(APP_FILE).parent / "logs" / "test-mode").glob("*.audit.jsonl"))[-1]
    page = report.build_report_html(log, session)
    assert "data needs checking" in page and "Nothing was screened" in page


def test_explore_changes_outcomes_then_restore_official(app):
    at = app
    at.number_input(key="explore-rent_cap_eur").set_value(9000).run()
    click(at, "Explore with these limits")
    assert not at.exception
    assert any("WHAT-IF with changed limits" in i.value and "official 8,000, yours 9,000" in i.value
               for i in at.info)
    table = at.dataframe[0].value
    row = table[table["District"] == "Dusseldorf-Altstadt"].iloc[0]
    assert row["Official limits"] == "your decision" and row["Your limits"] == "approved"
    assert row["Changed"] == "yes"
    assert "result" not in at.session_state  # the official screening was never run or replaced
    click(at, "Restore official limits")
    assert at.number_input(key="explore-rent_cap_eur").value == 8000
    assert not at.dataframe


def test_tool_default_limits_are_official():
    import sys
    sys.path.insert(0, str(Path(APP_FILE).parent))
    import screen_cities as sc
    assert sc.screen_cities(None) == sc.screen_cities(None, limits=dict(sc.OFFICIAL_LIMITS))
    assert list(sc.TOOL_SCHEMA["parameters"]["properties"]) == ["city_names"]  # the model cannot set limits


def test_narrow_last_screening_with_tighter_income_limit(app):
    import report
    at = app
    click(at, "Screen")
    official_before = list(at.dataframe[0].value["District"])
    at.number_input(key="explore-income_min_eur").set_value(33000).run()
    click(at, "Narrow this screening")
    assert not at.exception
    assert list(at.dataframe[0].value["District"]) == official_before  # official table unchanged
    assert list(at.dataframe[2].value["District"]) == ["Utrecht-Centrum", "Eindhoven-Strijp"]
    assert sorted(at.dataframe[3].value["District"]) == ["Groningen-Zuid", "Leuven-Core"]
    session = at.session_state["result"]["session_id"]
    log = sorted((Path(APP_FILE).parent / "logs" / "test-mode").glob("*.audit.jsonl"))[-1]
    page = report.build_report_html(log, session)
    assert "Narrowing with other limits (what-if, not official)" in page
    assert "income_min_eur 30,000 to 33,000" in page and "Still approved: Utrecht-Centrum, Eindhoven-Strijp" in page
    click(at, "Restore official limits")
    assert at.number_input(key="explore-income_min_eur").value == 30000
    assert len(at.dataframe) == 2  # only the official tables remain
