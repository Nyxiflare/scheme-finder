"""Privacy guard for Scheme Finder: find, redact and refuse sensitive data (standard library only).

Discovery never needs identity numbers, bank details, passwords or OTPs. This module makes sure
none of them end up in a saved profile, tracker or report.
"""

import re

# (type, pattern, explanation). Patterns are deliberately broad: a false alarm costs a re-type;
# a miss leaks an identity number into a file.
PATTERNS = [
    ("aadhaar", re.compile(r"(?<!\d)[2-9]\d{3}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"), "12-digit Aadhaar-like number"),
    ("vid", re.compile(r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"), "16-digit number (Aadhaar VID or card number)"),
    ("pan", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "PAN-like number"),
    ("ifsc", re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b"), "bank IFSC code"),
    ("voter_id", re.compile(r"\b[A-Z]{3}\d{7}\b"), "voter ID (EPIC)-like number"),
    ("passport", re.compile(r"\b[A-PR-WY][1-9]\d\s?\d{4}[1-9]\b"), "passport-like number"),
    ("bank_account", re.compile(r"(?i)\b(?:a/?c|account|acct|khata)\s*(?:no\.?|number|#)?\s*[:\-]?\s*\d{9,18}\b"), "bank account number"),
    ("upi", re.compile(r"\b[\w.\-]{2,}@(?:ok\w+|ybl|ibl|axl|upi|paytm|apl|yapl|icici|sbi|hdfcbank|axisbank|kotak|barodampay)\b", re.I), "UPI ID"),
    ("otp", re.compile(r"(?i)\b(?:otp|one[\s-]?time[\s-]?password|ओटीपी)\b\D{0,15}\d{4,8}\b"), "OTP"),
    ("password", re.compile(r"(?i)\b(?:password|passwd|pwd|pin|mpin|पासवर्ड)\b\s*(?:is|:|=|-)\s*\S+"), "password or PIN"),
    ("card", re.compile(r"(?<!\d)(?:\d{4}[\s-]?){3}\d{4}(?!\d)"), "card-like number"),
    ("phone", re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"), "Indian mobile number"),
    ("email", re.compile(r"\b[\w.+\-]+@[\w\-]+\.[\w.\-]+\b"), "email address"),
]

# Never accepted as profile fields, whatever their value.
FORBIDDEN_FIELDS = {
    "aadhaar", "aadhar", "aadhaar_number", "uid", "vid", "pan", "pan_number", "bank_account",
    "account_number", "ifsc", "upi", "upi_id", "otp", "password", "pin", "mpin", "card_number",
    "cvv", "passport", "passport_number", "voter_id", "epic", "ration_card_number", "phone",
    "mobile", "email", "full_name", "name", "address", "date_of_birth", "dob", "photo",
    "medical_records", "diagnosis",
}

# Discovery-level fields the skill may hold (ranges preferred). Anything else is allowed only if it
# is a scheme-specific yes/no or range and passes the pattern scan.
ALLOWED_HINT = (
    "country, state, domicile_state, district, area, age, gender, education_level, student, course, "
    "institution_type, marks_percent, occupation, employment_status, income_annual, household_size, "
    "category, minority, disability, disability_percent, farmer, land_hectares, business_owner, "
    "business_type, udyam_registered, owns_pucca_house, marital_status, pregnant_or_lactating, "
    "receiving_benefits, income_tax_payer, government_employee, ration_card, documents_held, goals, "
    "language, helper_mode, confirmations"
)


def find_sensitive(text):
    """Return a list of {type, match, why}. Overlapping matches keep the first (most specific) type."""
    if not isinstance(text, str) or not text:
        return []
    hits, taken = [], []
    for kind, rx, why in PATTERNS:
        for m in rx.finditer(text):
            span = m.span()
            if any(span[0] < b and a < span[1] for a, b in taken):
                continue
            taken.append(span)
            hits.append({"type": kind, "match": m.group(0), "why": why})
    return hits


def redact(text):
    """Replace sensitive values with [REDACTED-type]."""
    if not isinstance(text, str):
        return text
    spans = []
    for kind, rx, _ in PATTERNS:
        for m in rx.finditer(text):
            a, b = m.span()
            if not any(a < y and x < b for x, y, _ in spans):
                spans.append((a, b, kind))
    for a, b, kind in sorted(spans, reverse=True):
        text = text[:a] + f"[REDACTED-{kind}]" + text[b:]
    return text


def _walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk(v, f"{path}[{i}]")
    else:
        yield path, obj


def check_profile(profile):
    """Return {"ok": bool, "errors": [...], "warnings": [...]} for a discovery profile."""
    errors, warnings = [], []
    if not isinstance(profile, dict):
        return {"ok": False, "errors": ["Profile must be a JSON object."], "warnings": []}
    for key in profile:
        if key.lower() in FORBIDDEN_FIELDS:
            errors.append(f"Field '{key}' is never needed for discovery. Remove it.")
    for path, val in _walk(profile):
        if isinstance(val, (int, float)) and not isinstance(val, bool) and len(str(int(val))) >= 9:
            errors.append(f"{path}: a long number looks like an ID or account number. Use a range instead.")
        for hit in find_sensitive(str(val)) if isinstance(val, str) else []:
            errors.append(f"{path}: contains a {hit['why']}. Remove it.")
    inc = profile.get("income_annual")
    if isinstance(inc, (int, float)) and not isinstance(inc, bool):
        warnings.append("income_annual is exact; a range (for example {\"range\": [0, 250000]}) is enough for discovery.")
    if isinstance(profile.get("age"), (int, float)) and not isinstance(profile.get("age"), bool):
        warnings.append("age is exact; that's fine, but a range also works if the person prefers.")
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def assert_clean(obj, what="data"):
    """Raise ValueError if any string inside obj contains sensitive data."""
    for path, val in _walk(obj):
        if isinstance(val, str):
            hits = find_sensitive(val)
            if hits:
                raise ValueError(f"Refusing to save {what}: {path} contains a {hits[0]['why']}.")
