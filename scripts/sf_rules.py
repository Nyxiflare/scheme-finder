"""Scheme Finder eligibility engine (standard library only).

Three-valued logic: every criterion is MATCH, NO_MATCH or UNKNOWN.
Missing information is never treated as a match.

Rule tree nodes:
  {"all": [node, ...]}                 every child must match
  {"any": [node, ...]}                 at least one child must match (alternative conditions)
  {"not": node}                        inverts MATCH / NO_MATCH
  {"if": node, "then": node}           conditional requirement: "then" only applies when "if" matches
  {"field": "age", "op": "between", "value": [18, 25], "label": "...",
   "conditional": false, "ask": "...", "source": "https://..."}   leaf

Profile values can be:
  exact        25, "karnataka", true
  ranges       {"range": [0, 250000]} (either end may be null)
  lists        ["income_certificate", "bank_account"] for "has" / "any_of"
  unknown      missing, null, "unknown" or ""
"""

MATCH, NO_MATCH, UNKNOWN = "MATCH", "NO_MATCH", "UNKNOWN"

LIKELY_ELIGIBLE = "LIKELY_ELIGIBLE"
CONDITIONALLY_ELIGIBLE = "CONDITIONALLY_ELIGIBLE"
NEEDS_MORE_INFORMATION = "NEEDS_MORE_INFORMATION"
LIKELY_INELIGIBLE = "LIKELY_INELIGIBLE"
ELIGIBILITY_UNVERIFIED = "ELIGIBILITY_UNVERIFIED"
OFFICIALLY_CONFIRMED = "OFFICIALLY_CONFIRMED"

STATES = (OFFICIALLY_CONFIRMED, LIKELY_ELIGIBLE, CONDITIONALLY_ELIGIBLE,
          NEEDS_MORE_INFORMATION, ELIGIBILITY_UNVERIFIED, LIKELY_INELIGIBLE)

NUMERIC_OPS = {"lt", "lte", "gt", "gte", "between"}
TEXT_OPS = {"eq", "ne", "in", "not_in"}
LIST_OPS = {"has", "lacks", "any_of"}
BOOL_OPS = {"is_true", "is_false"}
ALL_OPS = NUMERIC_OPS | TEXT_OPS | LIST_OPS | BOOL_OPS

# Only an official process can confirm eligibility. The user reports it; the AI never infers it.
CONFIRMATION_SOURCES = {"official_portal", "department_letter", "sanction_order", "official_helpline"}

# Plain-language questions for common fields (the agent may override with a leaf's "ask").
FIELD_QUESTIONS = {
    "age": "What is the age (or age range) of the person applying?",
    "state": "Which state or union territory does the person live in?",
    "domicile_state": "Which state is the person a domicile (permanent resident) of?",
    "district": "Which district do they live in?",
    "area": "Do they live in a rural or urban area?",
    "income_annual": "Roughly what is the family's total yearly income? A range is fine.",
    "education_level": "What are they studying now, or what is their highest education?",
    "marks_percent": "Roughly what percentage did they get in their last exam?",
    "student": "Are they currently a student?",
    "occupation": "What is their main work or occupation?",
    "employment_status": "Are they employed, self-employed, unemployed or retired?",
    "gender": "Is this scheme search for a woman, a man or another gender? (Only asked because some schemes are gender-specific.)",
    "category": "Does a social category apply (SC, ST, OBC, EWS, general)? Only needed for category-specific schemes; you can skip it.",
    "minority": "Do they belong to a notified minority community? Only needed for minority schemes; you can skip it.",
    "disability": "Does the person have a disability? Only needed for disability schemes; you can skip it.",
    "disability_percent": "If they have a disability certificate, what percentage does it state?",
    "farmer": "Do they farm, or own or cultivate agricultural land?",
    "land_hectares": "Roughly how much agricultural land is held (in acres or hectares)?",
    "business_owner": "Do they run a business or self-employment activity?",
    "udyam_registered": "Is the business registered on Udyam (MSME registration)?",
    "owns_pucca_house": "Does the family already own a pucca (permanent) house anywhere in India?",
    "marital_status": "What is their marital status? Only asked because some schemes depend on it.",
    "receiving_benefits": "Are they already receiving any government benefit (pension, scholarship, subsidy)?",
    "income_tax_payer": "Does anyone in the family pay income tax?",
    "government_employee": "Is anyone in the family a government employee?",
    "ration_card": "Does the family hold a ration card, and which type?",
    "household_size": "How many people are in the household?",
    "pregnant_or_lactating": "Is the applicant pregnant or a new mother?",
    "institution_type": "Is the college or school government, aided or private?",
}


class RuleError(ValueError):
    pass


def validate_rule(node, path="eligibility"):
    """Raise RuleError for malformed rule trees. Returns the number of leaves."""
    if not isinstance(node, dict):
        raise RuleError(f"{path}: rule must be an object")
    keys = set(node)
    if "all" in keys or "any" in keys:
        op = "all" if "all" in keys else "any"
        kids = node[op]
        if not isinstance(kids, list) or not kids:
            raise RuleError(f"{path}.{op}: must be a non-empty list")
        return sum(validate_rule(k, f"{path}.{op}[{i}]") for i, k in enumerate(kids))
    if "not" in keys:
        return validate_rule(node["not"], f"{path}.not")
    if "if" in keys:
        if "then" not in keys:
            raise RuleError(f"{path}: 'if' needs 'then'")
        return validate_rule(node["if"], f"{path}.if") + validate_rule(node["then"], f"{path}.then")
    if "field" in keys:
        op = node.get("op")
        if op not in ALL_OPS:
            raise RuleError(f"{path}: unknown op {op!r}")
        if op not in BOOL_OPS and "value" not in node:
            raise RuleError(f"{path}: op {op!r} needs a value")
        if op == "between":
            v = node["value"]
            if not (isinstance(v, list) and len(v) == 2):
                raise RuleError(f"{path}: between needs [low, high]")
        if op in {"in", "not_in", "any_of"} and not isinstance(node["value"], list):
            raise RuleError(f"{path}: {op} needs a list")
        return 1
    raise RuleError(f"{path}: node needs all/any/not/if/field")


def _is_unknown(v):
    return v is None or (isinstance(v, str) and v.strip().lower() in {"", "unknown", "not sure", "dont know", "don't know"})


def _as_range(v):
    """Return (lo, hi) for a numeric profile value, or None if not numeric."""
    if isinstance(v, dict) and "range" in v:
        lo, hi = v["range"]
        return (lo, hi)
    if isinstance(v, dict) and "value" in v:
        v = v["value"]
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return (v, v)
    return None


def _norm_text(v):
    if isinstance(v, dict) and "value" in v:
        v = v["value"]
    return v.strip().lower() if isinstance(v, str) else v


def _cmp_numeric(op, rng, target):
    lo, hi = rng
    if op == "between":
        a, b = target
        if lo is not None and hi is not None and lo >= a and hi <= b:
            return MATCH
        if (hi is not None and hi < a) or (lo is not None and lo > b):
            return NO_MATCH
        return UNKNOWN
    if op == "lt":
        if hi is not None and hi < target:
            return MATCH
        if lo is not None and lo >= target:
            return NO_MATCH
    elif op == "lte":
        if hi is not None and hi <= target:
            return MATCH
        if lo is not None and lo > target:
            return NO_MATCH
    elif op == "gt":
        if lo is not None and lo > target:
            return MATCH
        if hi is not None and hi <= target:
            return NO_MATCH
    elif op == "gte":
        if lo is not None and lo >= target:
            return MATCH
        if hi is not None and hi < target:
            return NO_MATCH
    return UNKNOWN


def eval_leaf(leaf, profile):
    op, field = leaf["op"], leaf["field"]
    raw = profile.get(field)
    if _is_unknown(raw):
        return UNKNOWN
    target = leaf.get("value")
    if op in NUMERIC_OPS:
        rng = _as_range(raw)
        return UNKNOWN if rng is None else _cmp_numeric(op, rng, target)
    if op in BOOL_OPS:
        val = raw.get("value") if isinstance(raw, dict) else raw
        if not isinstance(val, bool):
            return UNKNOWN
        return MATCH if val == (op == "is_true") else NO_MATCH
    if op in LIST_OPS:
        items = raw if isinstance(raw, list) else [raw]
        items = {_norm_text(i) for i in items}
        if op == "has":
            return MATCH if _norm_text(target) in items else NO_MATCH
        if op == "lacks":
            return NO_MATCH if _norm_text(target) in items else MATCH
        return MATCH if items & {_norm_text(t) for t in target} else NO_MATCH
    # text ops
    val = _norm_text(raw)
    if isinstance(raw, dict) and "range" in raw:
        return UNKNOWN
    if op == "eq":
        return MATCH if val == _norm_text(target) else NO_MATCH
    if op == "ne":
        return NO_MATCH if val == _norm_text(target) else MATCH
    opts = {_norm_text(t) for t in target}
    if op == "in":
        return MATCH if val in opts else NO_MATCH
    return NO_MATCH if val in opts else MATCH  # not_in


def _leaf_row(node, out):
    return {
        "field": node["field"],
        "label": node.get("label") or f"{node['field']} {node['op']} {node.get('value', '')}".strip(),
        "result": out,
        "conditional": bool(node.get("conditional")),
        "sensitive": bool(node.get("sensitive")),
        "ask": node.get("ask") or FIELD_QUESTIONS.get(node["field"]),
        "source": node.get("source"),
    }


def _matched_leaves(node, profile):
    """Leaves that currently MATCH under a node (used to explain a NOT that fails)."""
    if "field" in node:
        return [_leaf_row(node, MATCH)] if eval_leaf(node, profile) == MATCH else []
    out = []
    for key in ("all", "any"):
        for k in node.get(key, []):
            out += _matched_leaves(k, profile)
    for key in ("not", "if", "then"):
        if key in node:
            out += _matched_leaves(node[key], profile)
    return out


def _eval(node, profile, trail):
    """Return (result, relevant_unknown_rows, failing_rows)."""
    if "all" in node:
        parts = [_eval(k, profile, trail) for k in node["all"]]
        res = [p[0] for p in parts]
        if NO_MATCH in res:
            return NO_MATCH, [], [f for p in parts if p[0] == NO_MATCH for f in p[2]]
        if UNKNOWN in res:
            return UNKNOWN, [u for p in parts if p[0] == UNKNOWN for u in p[1]], []
        return MATCH, [], []
    if "any" in node:
        start = len(trail)
        parts = [_eval(k, profile, trail) for k in node["any"]]
        res = [p[0] for p in parts]
        out = MATCH if MATCH in res else (UNKNOWN if UNKNOWN in res else NO_MATCH)
        gid = f"g{start}-{len(trail)}"
        for row in trail[start:]:
            if "group" not in row:
                row["group"], row["group_result"] = gid, out
        if out == MATCH:
            return MATCH, [], []
        if out == UNKNOWN:
            return UNKNOWN, [u for p in parts if p[0] == UNKNOWN for u in p[1]], []
        labels = [f["label"] for p in parts for f in p[2]]
        combined = dict(parts[0][2][0]) if parts and parts[0][2] else {"field": "?", "conditional": False, "ask": None, "source": None}
        combined.update(label="None of these applies: " + " / ".join(labels), result=NO_MATCH)
        return NO_MATCH, [], [combined]
    if "not" in node:
        r, unk, _ = _eval(node["not"], profile, trail)
        if r == MATCH:
            rows = _matched_leaves(node["not"], profile)
            for row in rows:
                row["label"] = "Not allowed: " + row["label"]
                row["result"] = NO_MATCH
            return NO_MATCH, [], rows
        if r == NO_MATCH:
            return MATCH, [], []
        return UNKNOWN, unk, []
    if "if" in node:
        c, cu, _ = _eval(node["if"], profile, trail)
        t, tu, tf = _eval(node["then"], profile, trail)
        if c == NO_MATCH:
            return MATCH, [], []
        if c == MATCH:
            return t, tu, tf
        return (MATCH, [], []) if t == MATCH else (UNKNOWN, cu + tu, [])
    out = eval_leaf(node, profile)
    if out == NO_MATCH and node.get("conditional"):
        out = UNKNOWN  # something the person can still do (open an account, get an OTR number): not a disqualifier
        row = _leaf_row(node, out)
        row["not_yet"] = True
        trail.append(row)
        return out, [row], []
    row = _leaf_row(node, out)
    trail.append(row)
    return out, ([row] if out == UNKNOWN else []), ([row] if out == NO_MATCH else [])


def evaluate(node, profile, trail=None):
    """Evaluate a rule tree.

    Returns (result, trail, relevant_unknowns, failing) where trail lists every leaf outcome,
    relevant_unknowns are only the unknown leaves that could still change the result, and
    failing are the leaves that make it fail.
    """
    trail = [] if trail is None else trail
    res, unk, fail = _eval(node, profile, trail)
    return res, trail, unk, fail


def _confirmed(scheme, profile):
    conf = (profile.get("confirmations") or {}).get(scheme.get("id"))
    return bool(conf and conf.get("by") in CONFIRMATION_SOURCES and conf.get("date"))


def _mentions(node, fields):
    if "field" in node:
        return node["field"] in fields
    kids = list(node.get("all", [])) + list(node.get("any", []))
    kids += [node[k] for k in ("not", "if", "then") if k in node]
    return any(_mentions(k, fields) for k in kids)


def with_residence_rule(scheme):
    """State/district schemes get an implicit residence criterion unless the rules already test it."""
    juris = scheme.get("jurisdiction") or {}
    state = juris.get("state")
    rule = scheme.get("eligibility")
    if juris.get("level") not in ("state", "district", "local") or not state or not rule:
        return rule
    if _mentions(rule, {"state", "domicile_state"}):
        return rule
    leaf = {"field": "state", "op": "eq", "value": state,
            "label": f"Lives in {state} (this is a {state} scheme; domicile rules may also apply)",
            "ask": FIELD_QUESTIONS["state"]}
    return {"all": [leaf, rule]}


CONSERVATIVE = [LIKELY_INELIGIBLE, NEEDS_MORE_INFORMATION, ELIGIBILITY_UNVERIFIED, CONDITIONALLY_ELIGIBLE, LIKELY_ELIGIBLE]


def assess(scheme, profile, authoritative_eligibility_source=True):
    """Assess a scheme, including any conflicting official rule versions.

    scheme["conflicting_rules"] = [{"source": url, "note": "...", "eligibility": tree, "exclusions": [...]}]
    When official versions disagree on the outcome, the result is NEEDS_MORE_INFORMATION (or
    LIKELY_INELIGIBLE if every version says so) and the disagreement is reported.
    """
    base = _assess_one(dict(scheme, eligibility=with_residence_rule(scheme)), profile, authoritative_eligibility_source)
    alts = scheme.get("conflicting_rules") or []
    if not alts or base["status"] == OFFICIALLY_CONFIRMED:
        return base
    outcomes = [(base["status"], "main rules")]
    for c in alts:
        variant = dict(scheme, eligibility=c.get("eligibility", scheme.get("eligibility")),
                       exclusions=c.get("exclusions", scheme.get("exclusions")))
        variant["eligibility"] = with_residence_rule(variant)
        a = _assess_one(variant, profile, authoritative_eligibility_source)
        outcomes.append((a["status"], c.get("note") or c.get("source") or "another official source"))
        for q in a["questions"]:
            if q["field"] not in {x["field"] for x in base["questions"]}:
                base["questions"].append(q)
    statuses = {s for s, _ in outcomes}
    if len(statuses) > 1:
        base["notes"].append("Official sources disagree: " + "; ".join(f"{n} → {s}" for s, n in outcomes)
                             + ". Ask the office which rule applies before relying on this.")
        if statuses == {LIKELY_INELIGIBLE}:
            base["status"] = LIKELY_INELIGIBLE
        elif ELIGIBILITY_UNVERIFIED in statuses and len(statuses - {ELIGIBILITY_UNVERIFIED}) == 0:
            base["status"] = ELIGIBILITY_UNVERIFIED
        else:
            base["status"] = NEEDS_MORE_INFORMATION
        base["source_conflict"] = True
    return base


def _assess_one(scheme, profile, authoritative_eligibility_source=True):
    """Assess one scheme. `authoritative_eligibility_source` comes from sf_sources.

    Returns a dict with status, the per-criterion breakdown, questions and disqualifiers.
    """
    rule = scheme.get("eligibility")
    breakdown, excl_trail = [], []
    unknown_rows, failing = [], []
    if rule:
        result, breakdown, unknown_rows, failing = evaluate(rule, profile)
    else:
        result = UNKNOWN
    excluded, excl_unknown = False, False
    for ex in scheme.get("exclusions") or []:
        r, t, unk, _ = evaluate(ex, profile)
        for row in t:
            row["exclusion"] = True
            row["label"] = "Exclusion: " + row["label"]
        excl_trail.extend(t)
        if r == MATCH:
            excluded = True
            failing += [dict(row, result=NO_MATCH, label="Exclusion applies: " + row["label"]) for row in _matched_leaves(ex, profile)]
        elif r == UNKNOWN:
            excl_unknown = True
            unknown_rows += unk
    if result == MATCH:
        unknown_rows = [r for r in unknown_rows if r.get("exclusion")]
    notes = []
    if _confirmed(scheme, profile):
        status = OFFICIALLY_CONFIRMED
        notes.append("Eligibility reported as confirmed by an official process ("
                     f"{profile['confirmations'][scheme['id']]['by']}).")
    elif not rule:
        status = ELIGIBILITY_UNVERIFIED
        notes.append("The eligibility rules have not been captured from a source yet.")
    elif not authoritative_eligibility_source:
        status = ELIGIBILITY_UNVERIFIED
        notes.append("Eligibility comes only from an unofficial or secondary source; "
                     "confirm it on the official scheme page.")
        if result == NO_MATCH or excluded:
            notes.append("By that unofficial source, the person looks ineligible.")
    elif excluded or result == NO_MATCH:
        status = LIKELY_INELIGIBLE
    elif result == MATCH and not excl_unknown:
        status = LIKELY_ELIGIBLE
    elif unknown_rows and all(r["conditional"] for r in unknown_rows):
        status = CONDITIONALLY_ELIGIBLE
    else:
        status = NEEDS_MORE_INFORMATION

    questions, seen = [], set()
    for r in unknown_rows:
        if not r["conditional"] and r["field"] not in seen:
            seen.add(r["field"])
            questions.append({"field": r["field"], "question": r["ask"] or f"What is the {r['field']}?",
                              "sensitive": bool(r.get("sensitive"))})
    disqualifiers = [r["label"] for r in failing] if (excluded or result == NO_MATCH) else []
    return {
        "id": scheme.get("id"),
        "status": status,
        "breakdown": breakdown + excl_trail,
        "questions": questions,
        "conditions_to_meet": [r["label"] for r in unknown_rows if r["conditional"]],
        "disqualifiers": disqualifiers,
        "notes": notes,
    }
