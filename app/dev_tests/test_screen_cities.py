"""Development tests for screen_cities only.

These are NOT the six final evaluation cases. They use the same data files but
different requests, and they exist to catch bugs while building the tool.
Run from the repository root: python -m pytest app/dev_tests -q
"""
import json
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP))

from screen_cities import screen_cities  # noqa: E402

DATA = APP / "data"


def run(names=None, path=DATA / "cities.json"):
    return json.loads(screen_cities(names, data_path=path))


def names(rows):
    return [r["city_name"] for r in rows]


def test_all_candidates_hand_off_dusseldorf_only():
    r = run()
    assert r["status"] == "ok" and r["handoff_required"]
    assert names(r["handoff_cases"]) == ["Dusseldorf-Altstadt"]
    assert names(r["approved"]) == ["Utrecht-Centrum", "Eindhoven-Strijp", "Leuven-Core", "Groningen-Zuid"]
    assert sorted(names(r["rejected"])) == ["Antwerp-Zuid", "Rotterdam-Blaak"]
    rent = r["handoff_cases"][0]["breaches"][0]
    assert rent["constraint"] == "monthly_rent_eur" and rent["over_pct"] == 7.5 and rent["over_by"] == 600


def test_rotterdam_lists_both_breaches():
    r = run(["Rotterdam"])
    assert [b["constraint"] for b in r["rejected"][0]["breaches"]] == ["monthly_rent_eur", "competitor_count"]


def test_accent_and_case_insensitive_prefix():
    r = run(["DÜSSELDORF", "eind"])
    assert r["status"] == "ok"
    assert names(r["handoff_cases"]) == ["Dusseldorf-Altstadt"] and names(r["approved"]) == ["Eindhoven-Strijp"]


def test_malformed_records_need_input_and_do_not_crash():
    r = run(["Bruges", "Ghent"], DATA / "cities_malformed.json")
    assert r["status"] == "needs_input" and len(r["problems"]) == 2
    assert "approved" not in r


def test_unknown_empty_and_non_list_requests():
    assert run(["Paris"])["status"] == "needs_input"
    assert run([])["status"] == "needs_input"
    assert json.loads(screen_cities("Utrecht", data_path=DATA / "cities.json"))["status"] == "needs_input"


def test_one_bad_name_blocks_partial_screening():
    r = run(["Utrecht", "Paris"])
    assert r["status"] == "needs_input" and "approved" not in r


def test_unreadable_data_is_an_error_not_a_guess(tmp_path):
    bad = tmp_path / "broken.json"
    bad.write_text("{not json", encoding="utf-8")
    assert run(None, bad)["status"] == "error"
    assert run(None, tmp_path / "missing.json")["status"] == "error"


def test_boolean_and_nan_are_not_numbers(tmp_path):
    f = tmp_path / "odd.json"
    f.write_text(json.dumps([{"city_name": "X", "median_disposable_income": True, "competitor_count": 1,
                              "monthly_rent_eur": 5000, "demand_score": 50}]), encoding="utf-8")
    assert run(None, f)["status"] == "needs_input"
