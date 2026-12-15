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
    at.radio[0].set_value("Original 7 districts (the graded cases)").run()  # exact expectations below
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


def test_refine_section_only_after_a_screening(app):
    at = app
    assert not [s for s in at.subheader if s.value == "Refine the shortlist"]
    assert not [b for b in at.button if b.label == "Refine shortlist"]
    click(at, "Screen")
    assert [s for s in at.subheader if s.value == "Refine the shortlist"]
    assert any("Purpose:" in m.value for m in at.markdown)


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
    click(at, "Refine shortlist")
    assert not at.exception
    assert list(at.dataframe[0].value["District"]) == official_before  # official table unchanged
    assert list(at.dataframe[2].value["District"]) == ["Utrecht-Centrum", "Eindhoven-Strijp"]
    assert sorted(at.dataframe[3].value["District"]) == ["Groningen-Zuid", "Leuven-Core"]
    session = at.session_state["result"]["session_id"]
    log = sorted((Path(APP_FILE).parent / "logs" / "test-mode").glob("*.audit.jsonl"))[-1]
    page = report.build_report_html(log, session)
    assert "Shortlist refined with stricter limits (what-if, not official)" in page
    assert "income_min_eur 30,000 to 33,000" in page and "Still approved: Utrecht-Centrum, Eindhoven-Strijp" in page
    click(at, "Restore official limits")
    assert at.number_input(key="explore-income_min_eur").value == 30000
    assert len(at.dataframe) == 2  # only the official tables remain


def test_netherlands_list_is_the_default(monkeypatch):
    monkeypatch.setenv("APP_FAKE_MODEL", "1")
    at = st_testing.AppTest.from_file(APP_FILE, default_timeout=30)
    at.run()
    assert at.radio[0].value.startswith("Netherlands list")
    assert len(at.multiselect[0].options) == 12
    click(at, "Screen")
    approved = list(at.dataframe[0].value["District"])
    assert len(approved) == 8 and approved[0] == "Utrecht, Oudegracht (city centre)"
    assert "Leiden, Haarlemmerstraat (city centre)" in approved
    places = at.dataframe[0].value["Notable places"]
    assert "Dom Tower" in places.iloc[0]
    decisions = sorted(s.value for s in at.subheader if s.value.startswith("Your decision"))
    assert decisions == ["Your decision: Amsterdam, Jordaan", "Your decision: Zoetermeer, Stadshart (city centre)"]


def test_app_list_is_dutch_only_and_graded_data_unchanged():
    base = Path(APP_FILE).parent / "data"
    dutch = {"Amsterdam", "Arnhem", "Eindhoven", "Groningen", "Haarlem", "Maastricht", "Nijmegen",
             "Rotterdam", "The Hague", "Utrecht", "Zoetermeer", "Leiden"}
    rows = json.loads((base / "cities_netherlands.json").read_text(encoding="utf-8"))
    names = [r["city_name"] for r in rows]
    assert all(2 <= len(r["landmarks"]) <= 3 for r in rows)
    assert {n.split(",")[0] for n in names} == dutch
    graded = [r["city_name"] for r in json.loads((base / "cities.json").read_text(encoding="utf-8"))]
    assert graded == ["Utrecht-Centrum", "Groningen-Zuid", "Rotterdam-Blaak", "Antwerp-Zuid",
                      "Dusseldorf-Altstadt", "Eindhoven-Strijp", "Leuven-Core"]


def test_photos_have_credits_and_show_after_screening(monkeypatch):
    base = Path(APP_FILE).parent / "data"
    photos = json.loads((base / "district_images.json").read_text(encoding="utf-8"))
    names = {r["city_name"] for r in json.loads((base / "cities_netherlands.json").read_text(encoding="utf-8"))}
    assert set(photos) == names
    for p in photos.values():
        assert p["image_url"].split("/")[2].endswith(".wikimedia.org") and "?" not in p["image_url"]
        assert p["author"] and p["license"] and p["source_page"].startswith("https://commons.wikimedia.org/")
    monkeypatch.setenv("APP_FAKE_MODEL", "1")
    at = st_testing.AppTest.from_file(APP_FILE, default_timeout=30)
    at.run()
    click(at, "Screen")
    assert not at.exception
    assert any(e.label.startswith("Photos of the screened districts (10)") for e in at.expander)
    assert any("Wikimedia Commons" in c.value and "Photo:" in c.value for c in at.caption)


def test_report_shows_small_credited_photos(monkeypatch):
    import sys
    sys.path.insert(0, str(Path(APP_FILE).parent))
    import report
    monkeypatch.setenv("APP_FAKE_MODEL", "1")
    at = st_testing.AppTest.from_file(APP_FILE, default_timeout=30)
    at.run()
    click(at, "Screen")
    photos = json.loads((Path(APP_FILE).parent / "data" / "district_images.json").read_text(encoding="utf-8"))
    log = sorted((Path(APP_FILE).parent / "logs" / "test-mode").glob("*.audit.jsonl"))[-1]
    page = report.build_report_html(log, at.session_state["result"]["session_id"], None, photos)
    assert page.count('width="120"') == 10 and page.count('width="200"') == 2
    assert page.count("Wikimedia Commons</a>") == 12
    assert photos["Utrecht, Oudegracht (city centre)"]["image_url"] in page


def test_without_model_settings_screen_is_disabled_with_a_clear_message(monkeypatch):
    for k in ("COURSE_CHAT_URL", "COURSE_CHAT_MODEL", "COURSE_CHAT_KEY", "APP_FAKE_MODEL"):
        monkeypatch.delenv(k, raising=False)
    import sys
    sys.path.insert(0, str(Path(APP_FILE).parent))
    import agent
    monkeypatch.setattr(agent, "load_local_env", lambda *a, **k: None)
    at = st_testing.AppTest.from_file(APP_FILE, default_timeout=30)
    at.run()
    if not any("not set up" in e.value for e in at.error):
        pytest.skip("this machine's .env supplied the settings through the already imported agent")
    assert next(b for b in at.button if b.label == "Screen").disabled
