"""screen_cities: the one Python tool the city screening agent may call.

It reads the simulated candidate data itself (the model only passes city names),
validates every record, applies the three hard limits, and flags any city whose
strategic upside conflicts with a hard limit as a handoff case under Rule A.

It never approves or rejects a handoff case, never ranks on bad input, and does
not catch unexpected exceptions: the agent loop turns those into a tool_error stop.
"""
from __future__ import annotations

import json
import math
import unicodedata
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).parent / "data" / "cities.json"

# Hard limits and the upside definition, kept in one place (PROJECT_BRIEF.md section 3).
RENT_CAP_EUR = 8000          # monthly commercial rent, at most
COMPETITOR_CAP = 4           # competitors within 2 km, at most
INCOME_MIN_EUR = 30000       # median disposable income, at least
DEMAND_UPSIDE = 90           # demand_score at or above this is strategic upside
ZERO_COMPETITORS_UPSIDE = 0  # no competitor within 2 km is strategic upside

NUMERIC_FIELDS = ("median_disposable_income", "competitor_count", "monthly_rent_eur", "demand_score")

TOOL_SCHEMA = {
    "name": "screen_cities",
    "description": (
        "Screen candidate city districts against the coffee chain's hard expansion limits "
        "(rent, competitor count, income) and flag strategic-upside conflicts for the Head of "
        "Retail Expansion. Pass the district names to screen, or null to screen every candidate."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "city_names": {
                "type": ["array", "null"],
                "items": {"type": "string"},
                "description": "District names, e.g. [\"Utrecht\", \"Leuven\"]; null screens all candidates.",
            }
        },
        "required": ["city_names"],
        "additionalProperties": False,
    },
}


def _json(payload: dict) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _fold(text: str) -> str:
    """Lower-case, trim and strip accents so 'Düsseldorf' matches 'Dusseldorf'."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().strip().lower()


def _is_real_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def record_problems(record: Any) -> list[str]:
    """Every problem with one record; an empty list means it can be screened."""
    if not isinstance(record, dict):
        return ["record is not an object"]
    problems = []
    name = record.get("city_name")
    if not isinstance(name, str) or not name.strip():
        problems.append("city_name is missing or not text")
    for field in NUMERIC_FIELDS:
        value = record.get(field)
        if value is None:
            problems.append(f"{field} is missing")
        elif not _is_real_number(value):
            problems.append(f"{field} is not a number (got {value!r})")
    if problems:  # range checks only make sense on numbers; type checks come first
        return problems
    if record["monthly_rent_eur"] < 0:
        problems.append(f"monthly_rent_eur must be 0 or more (got {record['monthly_rent_eur']})")
    if record["median_disposable_income"] < 0:
        problems.append(f"median_disposable_income must be 0 or more (got {record['median_disposable_income']})")
    count = record["competitor_count"]
    if count < 0 or count != int(count):
        problems.append(f"competitor_count must be a whole number of 0 or more (got {count})")
    if not 0 <= record["demand_score"] <= 100:
        problems.append(f"demand_score must be between 0 and 100 (got {record['demand_score']})")
    return problems


def match_names(requested: list, records: list) -> tuple[list, list]:
    """Resolve requested names: exact match first, else a unique prefix match."""
    by_key = {
        _fold(r["city_name"]): r
        for r in records
        if isinstance(r, dict) and isinstance(r.get("city_name"), str)
    }
    chosen, problems = [], []
    for asked in requested:
        if not isinstance(asked, str) or not asked.strip():
            problems.append({"source": "request", "issue": f"city name {asked!r} is not usable"})
            continue
        key = _fold(asked)
        hits = [k for k in by_key if k == key] or [k for k in by_key if k.startswith(key)]
        if len(hits) == 1:
            record = by_key[hits[0]]
            if all(record is not c for c in chosen):
                chosen.append(record)
        elif not hits:
            problems.append({"source": "request", "issue": f"no candidate matches {asked!r}"})
        else:
            problems.append({"source": "request", "issue": f"{asked!r} is ambiguous: it matches {sorted(hits)}"})
    return chosen, problems


OFFICIAL_LIMITS = {"rent_cap_eur": RENT_CAP_EUR, "competitor_cap": COMPETITOR_CAP,
                   "income_min_eur": INCOME_MIN_EUR, "demand_upside": DEMAND_UPSIDE}


def _assess(record: dict, limits: dict | None = None) -> tuple[list, list]:
    lim = {**OFFICIAL_LIMITS, **(limits or {})}
    rent_cap, comp_cap = lim["rent_cap_eur"], lim["competitor_cap"]
    income_min, demand_up = lim["income_min_eur"], lim["demand_upside"]
    rent, comps = record["monthly_rent_eur"], record["competitor_count"]
    income, demand = record["median_disposable_income"], record["demand_score"]
    breaches = []
    if rent > rent_cap:
        breaches.append({"constraint": "monthly_rent_eur", "value": rent, "limit": rent_cap,
                         "over_by": rent - rent_cap,
                         "over_pct": round((rent - rent_cap) / rent_cap * 100, 2)})
    if comps > comp_cap:
        breaches.append({"constraint": "competitor_count", "value": comps, "limit": comp_cap,
                         "over_by": comps - comp_cap})
    if income < income_min:
        breaches.append({"constraint": "median_disposable_income", "value": income, "limit": income_min,
                         "under_by": income_min - income,
                         "under_pct": round((income_min - income) / income_min * 100, 2)})
    upside = []
    if demand >= demand_up:
        upside.append(f"demand_score {demand} is at or above {demand_up}")
    if comps == ZERO_COMPETITORS_UPSIDE:
        upside.append("no competitor within 2 km")
    return breaches, upside


def screen_cities(city_names: list | None = None, data_path: Path | str = DATA_PATH, *,
                  limits: dict | None = None) -> str:
    """Screen candidates and return a JSON string.

    status "ok": approved (ranked by demand_score, highest first, then name), rejected
    (with every breach), handoff_required and handoff_cases (upside plus at least one breach).
    status "needs_input": problems, and nothing is screened.
    status "error": the candidate data could not be read.

    data_path is not offered to the model; the agent harness binds it.
    limits is not offered to the model either: only the office app's exploration panel
    passes it, and None (the default) means the official limits.
    """
    if city_names is not None and not isinstance(city_names, list):
        return _json({"status": "needs_input",
                      "problems": [{"source": "request", "issue": "city_names must be a list of names or null"}]})
    try:
        records = json.loads(Path(data_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _json({"status": "error", "message": f"candidate data could not be read: {exc}"})
    if not isinstance(records, list):
        return _json({"status": "error", "message": "candidate data must be a JSON list"})

    if city_names is None:
        selected, problems = list(records), []
    elif not city_names:
        selected, problems = [], [{"source": "request", "issue": "no cities were requested"}]
    else:
        selected, problems = match_names(city_names, records)

    for record in selected:  # collect every problem before deciding anything
        label = record.get("city_name", "<unnamed record>") if isinstance(record, dict) else "<bad record>"
        problems.extend({"source": label, "issue": issue} for issue in record_problems(record))
    if problems:
        return _json({"status": "needs_input", "problems": problems})

    approved, rejected, handoff = [], [], []
    for record in selected:
        breaches, upside = _assess(record, limits)
        row = {k: record[k] for k in ("city_name", *NUMERIC_FIELDS)}
        if breaches and upside:  # Rule A: never silently drop or approve an upside conflict
            handoff.append({**row, "upside": upside, "breaches": breaches})
        elif breaches:
            rejected.append({**row, "breaches": breaches})
        else:
            approved.append(row)
    approved.sort(key=lambda r: (-r["demand_score"], r["city_name"]))
    return _json({"status": "ok", "approved": approved, "rejected": rejected,
                  "handoff_required": bool(handoff), "handoff_cases": handoff})
