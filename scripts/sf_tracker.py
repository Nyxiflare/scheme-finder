"""Opt-in application-preparation tracker and calendar export (standard library only).

Stores only scheme names, official links, document check-offs, stage and verified deadlines.
Every write is scanned by sf_privacy and refused if it contains identity numbers, bank details,
OTPs, phone numbers or emails.
"""

import datetime as _dt
import json
import os
import uuid

from sf_privacy import assert_clean

STAGES = ["researching", "gathering_documents", "ready_to_apply", "submitted", "acknowledged",
          "under_verification", "approved", "rejected", "benefit_received", "renewal_due"]
DEFAULT_DIR = "scheme-finder-data"


def _path(data_dir):
    return os.path.join(data_dir or DEFAULT_DIR, "tracker.json")


def load(data_dir=None):
    p = _path(data_dir)
    if not os.path.exists(p):
        return {"version": 1, "items": []}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def save(data, data_dir=None):
    assert_clean(data, "the tracker")
    p = _path(data_dir)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, p)


def _find(data, sid):
    for it in data["items"]:
        if it["scheme_id"] == sid:
            return it
    raise KeyError(f"No tracked scheme with id {sid!r}")


def add(scheme, data_dir=None, today=None):
    data = load(data_dir)
    if any(i["scheme_id"] == scheme["id"] for i in data["items"]):
        return _find(data, scheme["id"])
    today = (today or _dt.date.today()).isoformat()
    item = {
        "scheme_id": scheme["id"], "name": scheme.get("name"),
        "official_url": (scheme.get("application") or {}).get("url"),
        "stage": "researching", "history": [{"stage": "researching", "date": today}],
        "documents": {d["name"]: False for d in scheme.get("documents") or [] if d.get("mandatory", True)},
        "deadlines": [d for d in scheme.get("deadlines") or [] if d.get("date") and d.get("source_url") and d.get("verified_on")],
        "notes": [],
    }
    data["items"].append(item)
    save(data, data_dir)
    return item


def set_stage(sid, stage, data_dir=None, today=None):
    if stage not in STAGES:
        raise ValueError(f"stage must be one of: {', '.join(STAGES)}")
    data = load(data_dir)
    it = _find(data, sid)
    it["stage"] = stage
    it["history"].append({"stage": stage, "date": (today or _dt.date.today()).isoformat()})
    save(data, data_dir)
    return it


def check_doc(sid, doc, done=True, data_dir=None):
    data = load(data_dir)
    it = _find(data, sid)
    if doc not in it["documents"]:
        it["documents"][doc] = done
    else:
        it["documents"][doc] = done
    save(data, data_dir)
    return it


def note(sid, text, data_dir=None):
    data = load(data_dir)
    it = _find(data, sid)
    it["notes"].append(text)
    save(data, data_dir)  # refuses if the note holds sensitive data
    return it


def summary(data_dir=None):
    data = load(data_dir)
    lines = []
    for it in data["items"]:
        docs = it["documents"]
        done = sum(docs.values())
        lines.append(f"- {it['name']}: {it['stage']}; documents {done}/{len(docs)}"
                     + (f"; next deadline {min(d['date'] for d in it['deadlines'])}" if it["deadlines"] else ""))
        missing = [k for k, v in docs.items() if not v]
        if missing:
            lines.append("  - still needed: " + ", ".join(missing))
    return "\n".join(lines) or "Nothing tracked yet."


def _ics_escape(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def to_ics(data_dir=None, remind_days=7):
    """Calendar file with only verified deadlines (each has a date, an official source and a check date)."""
    data = load(data_dir)
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Scheme Finder//EN", "CALSCALE:GREGORIAN"]
    stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    n = 0
    for it in data["items"]:
        for d in it["deadlines"]:
            day = _dt.date.fromisoformat(d["date"])
            out += ["BEGIN:VEVENT", f"UID:{uuid.uuid5(uuid.NAMESPACE_URL, it['scheme_id'] + d['date'] + d.get('kind', ''))}",
                    f"DTSTAMP:{stamp}", f"DTSTART;VALUE=DATE:{day.strftime('%Y%m%d')}",
                    f"DTEND;VALUE=DATE:{(day + _dt.timedelta(days=1)).strftime('%Y%m%d')}",
                    "SUMMARY:" + _ics_escape(f"{d.get('kind', 'application').replace('_', ' ').title()} deadline: {it['name']}"),
                    "DESCRIPTION:" + _ics_escape(f"Source: {d['source_url']} (checked {d['verified_on']}). Re-check the official portal before relying on this date."),
                    "BEGIN:VALARM", f"TRIGGER:-P{remind_days}D", "ACTION:DISPLAY", "DESCRIPTION:Scheme deadline coming up", "END:VALARM",
                    "END:VEVENT"]
            n += 1
    out.append("END:VCALENDAR")
    return "\r\n".join(out) + "\r\n", n
