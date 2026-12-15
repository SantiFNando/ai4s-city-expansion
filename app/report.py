"""Build a one-page HTML screening report from the JSONL audit log. No model call.

Everything in the report is read from the audit log of one session: the request, the
settings, the tool's own result, the stop and any human decision. Nothing is generated.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import screen_cities as sc


def session_events(log_path: Path, session_id: str) -> list[dict]:
    events = []
    for line in Path(log_path).read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("session_id") == session_id:
            events.append(row)
    return events


def _e(value) -> str:
    return html.escape(str(value))


def _photo(city, photos, width) -> str:
    """A small linked photo with its credit; empty when there is none."""
    p = (photos or {}).get(city)
    if not p:
        return ""
    lic = (f'<a href="{_e(p["license_url"])}">{_e(p["license"])}</a>' if p.get("license_url") else _e(p["license"]))
    return (f'<figure style="margin:0;width:{width}px"><img src="{_e(p["image_url"])}" alt="{_e(p["shows"])}" '
            f'width="{width}" style="display:block"><figcaption class="credit">{_e(p["shows"])}. Photo: '
            f'{_e(p["author"])}, {lic}, <a href="{_e(p["source_page"])}">Wikimedia Commons</a></figcaption></figure>')


def _rows(rows, breaches=False, places=None, photos=None) -> str:
    if not rows:
        return "<p><em>None.</em></p>"
    head = ["District", "Demand score", "Rent (EUR/month)", "Competitors (2 km)", "Median income (EUR)"]
    places = places or {}
    if any(places.get(r["city_name"]) for r in rows):
        head.append("Notable places")
    if breaches:
        head.append("Breached limits")
    with_photos = any((photos or {}).get(r["city_name"]) for r in rows)
    out = ["<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + ("<th>Photo</th>" if with_photos else "") + "</tr>"]
    for r in rows:
        cells = [r["city_name"], r["demand_score"], f"{r['monthly_rent_eur']:,}", r["competitor_count"],
                 f"{r['median_disposable_income']:,}"]
        if "Notable places" in head:
            cells.append(", ".join(places.get(r["city_name"]) or []))
        if breaches:
            cells.append("; ".join(f"{b['constraint']} {b['value']:,} vs limit {b['limit']:,}" for b in r.get("breaches", [])))
        photo = f"<td>{_photo(r['city_name'], photos, 120)}</td>" if with_photos else ""
        out.append("<tr>" + "".join(f"<td>{_e(c)}</td>" for c in cells) + photo + "</tr>")
    return "\n".join(out) + "</table>"


def build_report_html(log_path: Path, session_id: str, places: dict | None = None,
                      photos: dict | None = None) -> str:
    events = session_events(log_path, session_id)
    if not events:
        raise ValueError(f"no audit events for session {session_id}")
    start = next((e for e in events if e["event"] == "start"), {})
    stop = next((e for e in reversed(events) if e["event"] == "stop"), {})
    tool = next((e for e in reversed(events) if e["event"] == "tool"), {})
    result = tool.get("output") or {}
    decisions = {}
    for e in events:  # the latest decision per city wins; a real decision replaces "pending"
        if e["event"] == "human_decision":
            decisions[e["city_name"]] = e
    status = stop.get("status", "not finished")

    parts = [f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Screening report {_e(session_id)}</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;max-width:900px;margin:2em auto;color:#222}}
table{{border-collapse:collapse;width:100%;margin:.5em 0 1em}}th,td{{border:1px solid #bbb;padding:4px 8px;text-align:left}}
th{{background:#eee}}.note{{color:#555;font-size:.9em}}.box{{border:2px solid #a33;padding:.6em 1em;margin:1em 0}}.credit{{font-size:.7em;color:#666}}td{{vertical-align:top}}</style>
</head><body>
<h1>City expansion screening report</h1>
<p class="note">All district figures are simulated for this assignment. Built from the audit log; nothing in this report was written by the AI model.</p>
<table>
<tr><th>Session</th><td>{_e(session_id)}</td></tr>
<tr><th>Started (UTC)</th><td>{_e(start.get('at', 'not recorded'))}</td></tr>
<tr><th>Request</th><td>{_e(start.get('request', 'not recorded'))}</td></tr>
<tr><th>Model and settings</th><td>{_e(json.dumps(start.get('settings', {})))}</td></tr>
<tr><th>Outcome</th><td><strong>{_e(status)}</strong>{(' (owner: ' + _e(stop['owner']) + ')') if stop.get('owner') else ''}</td></tr>
<tr><th>Tokens and time</th><td>{_e(json.dumps(stop.get('usage', {})))}, {_e(stop.get('latency_s', 'n/a'))} s</td></tr>
</table>
<h2>Screening rules applied</h2>
<ul><li>Rent at most EUR {sc.RENT_CAP_EUR:,} per month</li><li>At most {sc.COMPETITOR_CAP} competitors within 2 km</li>
<li>Median disposable income at least EUR {sc.INCOME_MIN_EUR:,}</li>
<li>Strategic upside: demand score {sc.DEMAND_UPSIDE} or more, or no competitor within 2 km. A district with upside that breaks a rule goes to the Head of Retail Expansion.</li></ul>
"""]
    if tool:
        parts.append(f"<p class='note'>Tool call: screen_cities({_e(json.dumps(tool.get('arguments', {})))})</p>")
    if result.get("status") == "ok":
        parts.append("<h2>Approved, ranked by demand score</h2>" + _rows(result.get("approved", []), places=places, photos=photos))
        parts.append("<h2>Rejected</h2>" + _rows(result.get("rejected", []), breaches=True, places=places, photos=photos))
        for case in result.get("handoff_cases", []):
            d = decisions.get(case["city_name"], {})
            decided = d.get("decision", "pending")
            who = d.get("by", "not yet decided")
            when = d.get("at", "") if decided != "pending" else ""
            lines = "".join(f"<li>{_e(b['constraint'])}: {b['value']:,} vs limit {b['limit']:,}"
                            f"{' (+' + str(b['over_pct']) + '%)' if 'over_pct' in b else ''}"
                            f"{' (-' + str(b['under_pct']) + '%)' if 'under_pct' in b else ''}</li>"
                            for b in case["breaches"])
            parts.append(f"""<div class="box"><h2>Decision by the Head of Retail Expansion: {_e(case['city_name'])}</h2>
{_photo(case['city_name'], photos, 200)}
<p>Strategic upside: {_e('; '.join(case['upside']))}</p><p>Breached limits:</p><ul>{lines}</ul>
<p><strong>Decision: {_e(decided)}</strong>. By: {_e(who)}. {('Time (UTC): ' + _e(when)) if when else ''}</p></div>""")
    elif result.get("status") == "needs_input":
        items = "".join(f"<li>{_e(p['source'])}: {_e(p['issue'])}</li>" for p in result.get("problems", []))
        parts.append(f"<h2>Stopped: data needs checking</h2><ul>{items}</ul><p>Nothing was screened or ranked.</p>")
    if status in ("tool_error", "model_error", "step_limit"):
        parts.append(f"<h2>Stopped: {_e(status)}</h2><p>{_e(stop.get('reason', ''))}</p>"
                     "<p>No ranking or recommendation was produced.</p>")
    narrowing = next((e for e in reversed(events) if e["event"] == "narrowing"), None)
    if narrowing:
        changed = "; ".join(f"{k} {narrowing['official_limits'][k]:,} to {v:,}"
                            for k, v in narrowing["limits"].items() if v != narrowing["official_limits"].get(k))
        dropped = "".join(f"<li>{_e(d['city_name'])}: " + _e("; ".join(
            f"{b['constraint']} {b['value']:,} vs your limit {b['limit']:,}" for b in d.get("breaches", []))) + "</li>"
            for d in narrowing.get("dropped", []))
        parts.append(f"""<h2>Shortlist refined with stricter limits (what-if, not official)</h2>
<p class="note">Applied by the user at {_e(narrowing['at'])} (UTC) to the approved list above, in code only.
It does not change the official result or any decision.</p>
<p>Limits changed: {_e(changed or 'none (official limits)')}</p>
<p>Still approved: {_e(', '.join(narrowing.get('kept', [])) or 'none')}</p>
<p>Dropped:</p><ul>{dropped or '<li>none</li>'}</ul>""")
    if status == "answered" and not tool:
        parts.append("<p>The request needed no screening; no tool was called.</p>")
    parts.append("</body></html>")
    return "\n".join(parts)
