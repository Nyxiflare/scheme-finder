"""Source, link and deadline checks for Scheme Finder (standard library only).

Source hierarchy (lower is stronger):
  1 official application portal      2 ministry / department site
  3 notification or gazette          4 official programme documentation
  5 government-supported info portal 6 reliable secondary source
  7 news article or unofficial site
Levels 1-4 can settle eligibility, documents and deadlines. Level 5 can settle them with a
"confirm on the department page" note. Levels 6-7 are for discovery only.
"""

import datetime as _dt
import ipaddress
import json
import os
import re
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY_PATH = os.path.join(HERE, "..", "references", "portal-registry.json")

# Country rules make international expansion a data change, not a rewrite.
COUNTRY_RULES = {
    "IN": {"suffixes": [".gov.in", ".nic.in"], "exact": ["gov.in", "nic.in"]},
    "US": {"suffixes": [".gov", ".mil"], "exact": ["usa.gov"]},
    "GB": {"suffixes": [".gov.uk"], "exact": ["gov.uk"]},
    "CA": {"suffixes": [".gc.ca"], "exact": ["canada.ca"]},
    "AU": {"suffixes": [".gov.au"], "exact": ["gov.au"]},
    "NZ": {"suffixes": [".govt.nz"], "exact": []},
    "SG": {"suffixes": [".gov.sg"], "exact": []},
}

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "rb.gy", "is.gd", "shorturl.at",
              "tiny.cc", "ow.ly", "buff.ly", "s.id", "t.ly", "rebrand.ly", "shorturl.com"}
FREE_HOSTS = ("blogspot.", "wordpress.com", "wixsite.com", "weebly.com", "sites.google.com",
              "github.io", "netlify.app", "vercel.app", "000webhostapp.com", "carrd.co")
# Words that make a non-government host look official. Lookalike = has one of these but isn't official.
GOV_BAIT = ("gov", "sarkar", "sarkari", "yojana", "yojna", "scheme", "scholarship", "pmkisan", "kisan",
            "ayushman", "pmay", "awas", "pension", "nsp", "subsidy", "ministry", "digitalindia", "aadhaar",
            "uidai", "mygov", "umang", "digilocker")

STALE_DAYS = {"eligibility": 120, "documents": 120, "benefit": 120, "application": 60, "deadline": 30}
OFFICIAL_LEVELS = {1, 2, 3, 4}
PAGE_OLD_DAYS = 365  # a page whose own 'last updated' date is older than this is treated as stale


def load_registry(path=REGISTRY_PATH):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"portals": []}


def _host(url):
    try:
        p = urlparse(url.strip())
    except ValueError:
        return None, None
    return p, (p.hostname or "").lower().rstrip(".")


def classify_url(url, country="IN", registry=None):
    """Classify a link before anyone is told to use it.

    kind: official_government | official_registry | third_party | suspicious | invalid
    """
    registry = registry if registry is not None else load_registry()
    reasons = []
    if isinstance(url, str) and url.strip() and "://" not in url and not url.strip().lower().startswith(("javascript:", "mailto:", "data:")) \
            and re.match(r"^[\w.-]+\.[a-z]{2,}(/|$)", url.strip(), re.I):
        url = "https://" + url.strip()  # links in SMS/WhatsApp usually have no scheme
    p, host = _host(url)
    if not p or not host or p.scheme not in ("http", "https"):
        return {"url": url, "host": host, "kind": "invalid", "safe_to_submit": False,
                "reasons": ["Not a web address (needs http:// or https:// and a domain)."]}
    rules = COUNTRY_RULES.get(country.upper(), {"suffixes": [], "exact": []})
    reg_hosts = {e["host"].lower(): e for e in registry.get("portals", [])}
    bare = host[4:] if host.startswith("www.") else host

    try:
        ipaddress.ip_address(host)
        return {"url": url, "host": host, "kind": "suspicious", "safe_to_submit": False,
                "reasons": ["The link is a raw IP address; government portals use named domains."]}
    except ValueError:
        pass
    if "xn--" in host:
        return {"url": url, "host": host, "kind": "suspicious", "safe_to_submit": False,
                "reasons": ["The domain uses look-alike characters (punycode)."]}
    if bare in SHORTENERS:
        return {"url": url, "host": host, "kind": "suspicious", "safe_to_submit": False,
                "reasons": ["Shortened link: it hides where it really goes. Ask for the full address."]}
    if p.path.lower().endswith(".apk"):
        reasons.append("It downloads an Android app file (.apk) outside the Play Store, a common way to steal OTPs and bank details.")

    official = bare in rules["exact"] or any(bare.endswith(s) for s in rules["suffixes"])
    if official:
        kind = "official_government"
    elif bare in reg_hosts or host in reg_hosts:
        kind = "official_registry"
        reasons.append("Not a government domain, but listed in the skill's portal registry as official: "
                       + (reg_hosts.get(bare) or reg_hosts.get(host))["name"])
    else:
        labels = re.split(r"[.\-]", bare)
        joined = bare.replace("-", "").replace(".", "")
        bait = [w for w in GOV_BAIT if w in joined]
        if bait or any(l == "gov" for l in labels):
            kind = "suspicious"
            reasons.append("Looks like a government site (" + ", ".join(sorted(set(bait)) or ["gov"]) +
                           ") but is not on an official government domain.")
        elif any(f in bare for f in FREE_HOSTS):
            kind = "suspicious"
            reasons.append("Hosted on a free website builder; never submit personal details here.")
        else:
            kind = "third_party"
            reasons.append("Third-party site: fine for reading, never the place to apply or pay.")
    if p.scheme == "http":
        reasons.append("Not encrypted (http, not https). Do not type personal details on it.")
    if reasons and any(".apk" in r for r in reasons):
        kind = "suspicious"
    safe = kind in ("official_government", "official_registry") and p.scheme == "https" and kind != "suspicious"
    return {"url": url, "host": host, "kind": kind, "safe_to_submit": safe, "reasons": reasons}


def effective_level(source, country="IN", registry=None):
    """The level a source really earns. A declared official level on a non-official host is downgraded."""
    declared = int(source.get("level", 7))
    c = classify_url(source.get("url", ""), country, registry)
    if c["kind"] in ("official_government", "official_registry"):
        return declared, c
    if c["kind"] == "suspicious":
        return 7, c
    return max(declared, 6), c


def _parse_date(s):
    try:
        return _dt.date.fromisoformat(s) if s else None
    except (TypeError, ValueError):
        return None


def best_source(scheme, covers, today, country="IN", registry=None):
    """Strongest source covering a topic (eligibility, documents, deadline, benefit, application)."""
    best = None
    for src in scheme.get("sources") or []:
        if covers not in (src.get("covers") or []):
            continue
        lvl, c = effective_level(src, country, registry)
        checked = _parse_date(src.get("checked") or src.get("retrieved"))
        age = (today - checked).days if checked else None
        published = _parse_date(src.get("published") or src.get("last_updated"))
        old_page = bool(published and (today - published).days > PAGE_OLD_DAYS)
        cand = {"url": src.get("url"), "level": lvl, "declared_level": src.get("level"),
                "checked": checked.isoformat() if checked else None, "age_days": age,
                "published": published.isoformat() if published else None, "old_page": old_page,
                "stale": age is None or age > STALE_DAYS.get(covers, 120) or old_page,
                "kind": c["kind"], "title": src.get("title")}
        if best is None or (cand["level"], cand["stale"]) < (best["level"], best["stale"]):
            best = cand
    return best


def info_confidence(scheme, today, country="IN", registry=None):
    """HIGH / MEDIUM / LOW confidence in the scheme information itself (not in eligibility)."""
    topics = ("eligibility", "documents", "application")
    found = {t: best_source(scheme, t, today, country, registry) for t in topics}
    gaps = [t for t, s in found.items() if s is None]
    weak = [t for t, s in found.items() if s and s["level"] > 5]
    stale = [t for t, s in found.items() if s and s["stale"]]
    mid = [t for t, s in found.items() if s and s["level"] == 5]
    if gaps or weak:
        level = "LOW"
    elif stale or mid:
        level = "MEDIUM"
    else:
        level = "HIGH"
    why = []
    if gaps:
        why.append("no source for: " + ", ".join(gaps))
    if weak:
        why.append("only unofficial sources for: " + ", ".join(weak))
    if mid:
        why.append("information-portal level for: " + ", ".join(mid))
    if stale:
        why.append("needs re-checking (old or undated): " + ", ".join(stale))
    old = sorted({s["published"] for s in found.values() if s and s.get("old_page")})
    if old:
        why.append("official page itself last updated " + ", ".join(old))
    return {"level": level, "why": why, "sources": found}


def eligibility_is_authoritative(scheme, today, country="IN", registry=None):
    src = best_source(scheme, "eligibility", today, country, registry)
    return bool(src and src["level"] <= 5)


DEADLINE_KINDS = {"application": "Application", "registration": "Registration",
                  "document_submission": "Document submission", "renewal": "Renewal",
                  "verification": "Institute/office verification"}


def deadline_status(deadline, today, scheme_permanent=False):
    """Plain-language deadline status. Never invents or trusts an unsourced date."""
    raw_kind = deadline.get("kind", "application") or "application"
    kind = DEADLINE_KINDS.get(raw_kind, raw_kind.replace("_", " ").title())
    date = _parse_date(deadline.get("date"))
    verified = _parse_date(deadline.get("verified_on"))
    src = deadline.get("source_url")
    if deadline.get("kind", "application") is None:
        if scheme_permanent:
            return {"state": "UNVERIFIED", "text": "Scheme existence is verified, but current application availability is unverified."}
        return {"state": "UNVERIFIED", "text": "No deadline could be verified."}
    if deadline.get("rolling") and src and verified:
        return {"state": "ROLLING", "text": f"{kind}: open all year according to the official source (checked {verified})."}
    if not date:
        if scheme_permanent:
            return {"state": "UNVERIFIED", "text": f"{kind}: scheme existence is verified, but current application availability is unverified."}
        return {"state": "UNVERIFIED", "text": f"{kind} deadline could not be verified."}
    if not (src and verified):
        return {"state": "UNVERIFIED", "text": f"{kind}: a date ({date}) was seen but it has no official source and check date, so treat it as unverified."}
    age = (today - verified).days
    stale = age > STALE_DAYS["deadline"]
    tail = f" (checked {verified}{'; may be out of date, re-check' if stale else ''})"
    if date < today:
        return {"state": "CLOSED", "text": f"{kind} deadline {date} has passed{tail}. Check whether a new window or extension was announced."}
    left = (date - today).days
    if left <= 14:
        return {"state": "CLOSING_SOON", "text": f"{kind} deadline {date}: {left} day(s) left{tail}.", "days_left": left}
    return {"state": "STALE" if stale else "OPEN", "text": f"{kind} deadline {date}{tail}.", "days_left": left}
