"""Assess, rank and render Scheme Finder results (standard library only)."""

import datetime as _dt
from collections import Counter

import sf_rules as R
import sf_sources as S
from sf_i18n import t

STATUS_WEIGHT = {R.OFFICIALLY_CONFIRMED: 100, R.LIKELY_ELIGIBLE: 90, R.CONDITIONALLY_ELIGIBLE: 70,
                 R.NEEDS_MORE_INFORMATION: 50, R.ELIGIBILITY_UNVERIFIED: 30, R.LIKELY_INELIGIBLE: 0}
CONF_WEIGHT = {"HIGH": 10, "MEDIUM": 5, "LOW": 0}
SAFE_KINDS = ("official_government", "official_registry")
GOV_LABEL = {"central": "Central", "state": "State", "local": "Local", "district": "District"}


def _docs_for(scheme, profile):
    """Programme-specific checklist rows. Conditional documents are kept only if they may apply."""
    held = {d.lower() for d in (profile.get("documents_held") or [])}
    rows = []
    for d in scheme.get("documents") or []:
        cond = d.get("condition")
        applies = "yes"
        if cond:
            r = R.evaluate(cond, profile)[0]
            if r == R.NO_MATCH:
                continue
            applies = "yes" if r == R.MATCH else "maybe"
        src = d.get("source_url")
        lvl = S.effective_level({"url": src, "level": d.get("source_level", 2)})[0] if src else 7
        rows.append({
            "name": d["name"], "key": (d.get("key") or d["name"]).lower(),
            "mandatory": bool(d.get("mandatory", True)), "applies": applies,
            "condition_text": d.get("condition_text"), "why": d.get("why"),
            "issuer": d.get("issuer"), "how": d.get("how"), "url": d.get("url"),
            "alternatives": d.get("alternatives") or [], "verified": bool(src) and lvl <= 5,
            "held": (d.get("key") or d["name"]).lower() in held,
        })
    return rows


def assess_all(profile, schemes, today=None, country=None):
    today = today or _dt.date.today()
    country = country or profile.get("country") or "IN"
    out = []
    for sc in schemes:
        auth = S.eligibility_is_authoritative(sc, today, country)
        a = R.assess(sc, profile, auth)
        conf = S.info_confidence(sc, today, country)
        deadlines = [S.deadline_status(d, today, sc.get("permanent", False)) for d in sc.get("deadlines") or []]
        if not deadlines:
            deadlines = [S.deadline_status({"kind": "application"}, today, sc.get("permanent", False))]
        app = (sc.get("application") or {}).get("url")
        link = S.classify_url(app, country) if app else None
        docs = _docs_for(sc, profile)
        mand = [d for d in docs if d["mandatory"] and d["applies"] == "yes"]
        ready = (sum(d["held"] for d in mand) / len(mand)) if mand else None

        score, why = STATUS_WEIGHT[a["status"]], [f"status {a['status']} (+{STATUS_WEIGHT[a['status']]})"]
        goals = {g.lower() for g in profile.get("goals") or []}
        if goals & {c.lower() for c in sc.get("categories") or []}:
            score += 10
            why.append("matches what you asked for (+10)")
        juris = sc.get("jurisdiction") or {}
        if juris.get("level") in ("state", "district", "local") and juris.get("state") and \
                str(juris.get("state")).lower() == str(profile.get("state", "")).lower():
            score += 5
            why.append("for your state (+5)")
        states = {d["state"] for d in deadlines}
        if "CLOSED" in states and not ({"OPEN", "ROLLING", "CLOSING_SOON"} & states):
            score -= 30
            why.append("application window looks closed (-30)")
        elif "CLOSING_SOON" in states:
            score += 8
            why.append("deadline soon (+8)")
        elif states & {"OPEN", "ROLLING"}:
            score += 4
            why.append("applications appear open (+4)")
        score += CONF_WEIGHT[conf["level"]]
        why.append(f"information confidence {conf['level']} (+{CONF_WEIGHT[conf['level']]})")
        if ready is not None:
            bonus = round(6 * ready)
            score += bonus
            if bonus:
                why.append(f"you already hold {round(ready * 100)}% of the mandatory documents (+{bonus})")
            if len(mand) > 8:
                score -= 3
                why.append("long document list (-3)")
        if link and link["kind"] not in SAFE_KINDS:
            score -= 10
            why.append("application link is not verified official (-10)")
        out.append({"scheme": sc, "assessment": a, "confidence": conf, "deadlines": deadlines,
                    "link": link, "documents": docs, "score": score, "rank_reasons": why})
    out.sort(key=lambda x: (-x["score"], x["scheme"].get("name", "")))
    return out


SENSITIVE_FIELDS = {"disability", "disability_percent", "category", "minority", "gender", "marital_status",
                    "pregnant_or_lactating", "religion", "caste"}


def why_relevant(r):
    sc = r["scheme"]
    if sc.get("why_relevant"):
        return sc["why_relevant"]
    met = [row["label"] for row in r["assessment"]["breakdown"] if row["result"] == R.MATCH and not row.get("exclusion")]
    bits = []
    if met:
        bits.append("you meet: " + ", ".join(met))
    if "matches what you asked for (+10)" in r["rank_reasons"]:
        bits.append("it is in a category you asked about")
    if not bits:
        bits.append("found while researching your situation; none of its rules are confirmed for you yet")
    text = "; ".join(bits)
    return text[:1].upper() + text[1:] + "."


def question_leverage(results):
    """Questions ranked by how many still-open schemes they would settle."""
    c, text = Counter(), {}
    for r in results:
        if r["assessment"]["status"] in (R.NEEDS_MORE_INFORMATION,):
            for q in r["assessment"]["questions"]:
                c[q["field"]] += 1
                text.setdefault(q["field"], q["question"])
    return [{"field": f, "question": text[f], "schemes": n, "sensitive": f in SENSITIVE_FIELDS}
            for f, n in sorted(c.items(), key=lambda kv: (kv[0] in SENSITIVE_FIELDS, -kv[1]))]


def document_leverage(results):
    """Documents ranked by how many possible schemes need them, skipping ones already held."""
    c, names = Counter(), {}
    for r in results:
        if r["assessment"]["status"] == R.LIKELY_INELIGIBLE:
            continue
        for d in r["documents"]:
            if d["mandatory"] and d["applies"] == "yes" and not d["held"]:
                c[d["key"]] += 1
                names.setdefault(d["key"], d["name"])
    return [{"document": names[k], "schemes": n} for k, n in c.most_common() if n >= 1]


def _link_line(url, link, lang):
    if not url:
        return t("not_found", lang)
    if link and link["kind"] in SAFE_KINDS and link["safe_to_submit"]:
        return url
    return f"{url} ({t('unverified_link', lang)})"


def render_scheme(r, lang="en"):
    sc, a, conf = r["scheme"], r["assessment"], r["confidence"]
    juris = sc.get("jurisdiction") or {}
    gov = GOV_LABEL.get(juris.get("level"), juris.get("level") or "?")
    if juris.get("state"):
        gov += f" ({juris['state']})"
    ben = sc.get("benefit") or {}
    lines = [f"### {sc.get('name', sc.get('id'))}", ""]
    lines.append(f"- **{t('government', lang)}:** {gov}")
    lines.append(f"- **{t('department', lang)}:** {sc.get('department') or t('not_found', lang)}")
    if ben:
        btxt = ben.get("summary") or ben.get("amount_text") or t("not_found", lang)
        kind = ben.get("type")
        lines.append(f"- **{t('benefit', lang)}:** {btxt}" + (f" ({kind}, {ben['frequency']})" if kind and ben.get("frequency") else (f" ({kind})" if kind else "")) +
                     ("" if ben.get("source_url") else f" [{t('not_found', lang)}]"))
    else:
        lines.append(f"- **{t('benefit', lang)}:** {t('not_found', lang)}")
    lines.append(f"- **{t('status', lang)}:** `{a['status']}`: {t(a['status'], lang)}")
    lines.append(f"- **{t('assessment', lang)}:**")
    for row in a["breakdown"]:
        if row.get("exclusion"):
            mark = {"MATCH": "❌", "NO_MATCH": "✅", "UNKNOWN": "❔"}[row["result"]]
            word = {"MATCH": t("excl_yes", lang), "NO_MATCH": t("excl_no", lang), "UNKNOWN": t("UNKNOWN", lang)}[row["result"]]
            lines.append(f"  - {mark} {row['label']}: {word}")
            continue
        mark = {"MATCH": "✅", "NO_MATCH": "❌", "UNKNOWN": "❔"}[row["result"]]
        extra = " (condition to meet)" if row["conditional"] and row["result"] == "UNKNOWN" else ""
        lines.append(f"  - {mark} {row['label']}: {t(row['result'], lang)}{extra}")
    if not a["breakdown"]:
        lines.append(f"  - {t('not_found', lang)}")
    for n in a["notes"]:
        lines.append(f"  - ⚠️ {n}")
    if a["questions"]:
        lines.append("  - To settle it: " + " / ".join(q["question"] for q in a["questions"]))
    if a["conditions_to_meet"]:
        lines.append("  - Conditions to meet: " + "; ".join(a["conditions_to_meet"]))
    lines.append(f"- **{t('why', lang)}:** " + why_relevant(r))
    lines.append(f"- **Ranking:** score {r['score']} = " + "; ".join(r["rank_reasons"]))
    lines.append(f"- **{t('documents', lang)}:**")
    for d in r["documents"]:
        box = "[x]" if d["held"] else "[ ]"
        tag = ("mandatory" if d["mandatory"] else "optional") + ("" if d["applies"] == "yes" else f", only if {d['condition_text'] or 'a condition applies'}")
        ver = "" if d["verified"] else f", {t('not_found', lang).lower()}"
        lines.append(f"  - {box} {d['name']} ({tag}{ver})")
    if not r["documents"]:
        lines.append(f"  - {t('not_found', lang)}")
    steps = (sc.get("application") or {}).get("steps") or []
    lines.append(f"- **{t('steps', lang)}:**" + ("" if steps else f" {t('not_found', lang)}"))
    for i, s in enumerate(steps, 1):
        lines.append(f"  {i}. {s}")
    lines.append(f"- **{t('deadline', lang)}:** " + " ".join(d["text"] for d in r["deadlines"]))
    app = (sc.get("application") or {}).get("url")
    lines.append(f"- **{t('apply_link', lang)}:** {_link_line(app, r['link'], lang)}")
    es = conf["sources"].get("eligibility")
    lines.append(f"- **{t('source', lang)}:** " + (f"{es['url']} (level {es['level']})" if es else t("not_found", lang)))
    checked = sorted({s["checked"] for s in conf["sources"].values() if s and s.get("checked")})
    lines.append(f"- **{t('verified', lang)}:** " + (checked[-1] if checked else t("not_found", lang)))
    lines.append(f"- **{t('confidence', lang)}:** {conf['level']}" + (f" ({'; '.join(conf['why'])})" if conf["why"] else ""))
    lim = list(sc.get("limitations") or []) + list(sc.get("unresolved") or [])
    lines.append(f"- **{t('limitations', lang)}:** " + ("; ".join(lim) if lim else "none recorded"))
    return "\n".join(lines)


def render_report(profile, results, lang="en", situation=None, max_schemes=None):
    main = [r for r in results if r["assessment"]["status"] != R.LIKELY_INELIGIBLE]
    out_ = [r for r in results if r["assessment"]["status"] == R.LIKELY_INELIGIBLE]
    if max_schemes:
        main = main[:max_schemes]
    L = [f"# {t('title', lang)}", "", f"> {t('disclaimer', lang)}", "", f"## {t('situation', lang)}", ""]
    L.append(situation or _situation(profile))
    L += ["", f"## {t('schemes', lang)}", ""]
    for r in main:
        L += [render_scheme(r, lang), ""]
    if not main:
        L += ["None of the researched schemes look like a match yet.", ""]
    ql, dl = question_leverage(results), document_leverage(results)
    L += [f"## {t('next', lang)}", ""]
    step = 1
    for r in main:
        for d in r["deadlines"]:
            if d["state"] == "CLOSING_SOON":
                L.append(f"{step}. {r['scheme']['name']}: {d['text']}")
                step += 1
    if ql:
        L.append(f"{step}. {t('questions', lang)}:")
        step += 1
        for q in ql[:5]:
            L.append(f"   - {q['question']} (settles {q['schemes']}" + ("; optional, sensitive" if q["sensitive"] else "") + ")")
    if dl:
        L.append(f"{step}. {t('doc_leverage', lang)}:")
        step += 1
        for d in dl[:5]:
            L.append(f"   - {d['document']} (needed by {d['schemes']})")
    L.append(f"{step}. Apply only through the official link for each scheme. Never pay an agent, and never share an OTP.")
    if out_:
        L += ["", f"## {t('ineligible', lang)}", ""]
        for r in out_:
            why = "; ".join(r["assessment"]["disqualifiers"]) or "see breakdown"
            L.append(f"- {r['scheme']['name']}: {why}")
    alts = [a for r in results for a in (r["scheme"].get("alternatives") or [])]
    if alts or out_:
        L += ["", f"## {t('alternatives', lang)}", ""]
        for a in dict.fromkeys(alts):
            L.append(f"- {a}")
        if not alts:
            L.append("- Not researched yet: ask the skill to look for alternatives to the schemes above.")
    return "\n".join(L) + "\n"


SITUATION_FIELDS = [("state", "State"), ("area", "Area"), ("age", "Age"), ("education_level", "Education"),
                    ("occupation", "Occupation"), ("employment_status", "Work"), ("income_annual", "Family income / year"),
                    ("farmer", "Farmer"), ("business_owner", "Runs a business"), ("helper_mode", "Applying on behalf of someone")]


def _fmt(v):
    if isinstance(v, dict) and "range" in v:
        lo, hi = v["range"]
        if lo is None:
            return f"up to {hi:,}"
        if hi is None:
            return f"{lo:,} or more"
        return f"{lo:,}–{hi:,}"
    if isinstance(v, bool):
        return "yes" if v else "no"
    return str(v)


def _situation(profile):
    parts = [f"- {label}: {_fmt(profile[k])}" for k, label in SITUATION_FIELDS if profile.get(k) not in (None, "", "unknown")]
    return "\n".join(parts) or "- Not much known yet."


def render_compare(results, lang="en"):
    cols = ["Scheme", "Government", "Status", "Benefit", "Type", "Frequency", "Deadline", "Mandatory docs", "Official portal", "Confidence"]
    L = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in results:
        sc, ben = r["scheme"], r["scheme"].get("benefit") or {}
        juris = sc.get("jurisdiction") or {}
        portal = "verified" if r["link"] and r["link"]["kind"] in SAFE_KINDS else "not verified"
        L.append("| " + " | ".join([
            sc.get("name", ""), GOV_LABEL.get(juris.get("level"), "?"), r["assessment"]["status"],
            (ben.get("amount_text") or ben.get("summary") or "not verified").replace("|", "/"),
            ben.get("type") or "?", ben.get("frequency") or "?",
            "; ".join(d["state"] for d in r["deadlines"]),
            str(sum(1 for d in r["documents"] if d["mandatory"] and d["applies"] == "yes")),
            portal, r["confidence"]["level"]]) + " |")
    L.append("")
    L.append("Monetary and non-monetary benefits are shown as published; in-kind benefits are never converted to an invented cash value.")
    return "\n".join(L) + "\n"


def render_handoff(profile, results, lang="en"):
    """A one-page summary a helper can hand to the beneficiary (no sensitive data)."""
    L = [f"# {t('handoff', lang)}", "", f"> {t('disclaimer', lang)}", ""]
    for r in results:
        a = r["assessment"]
        if a["status"] == R.LIKELY_INELIGIBLE:
            continue
        sc = r["scheme"]
        app = (sc.get("application") or {}).get("url")
        L.append(f"## {sc.get('name')}")
        L.append(f"- {t('status', lang)}: {t(a['status'], lang)}")
        need = [d["name"] for d in r["documents"] if d["mandatory"] and d["applies"] == "yes" and not d["held"]]
        if need:
            L.append(f"- {t('documents', lang)}: " + ", ".join(need))
        L.append(f"- {t('deadline', lang)}: " + " ".join(d["text"] for d in r["deadlines"]))
        L.append(f"- {t('apply_link', lang)}: {_link_line(app, r['link'], lang)}")
        L.append("")
    L.append("Never share OTPs, PINs or passwords. Never pay an agent to be 'selected'. Fraud helpline (India): 1930, https://cybercrime.gov.in")
    return "\n".join(L) + "\n"


def render_checklist(r, lang="en"):
    sc = r["scheme"]
    L = [f"# {t('documents', lang)}: {sc.get('name')}", ""]
    for d in r["documents"]:
        box = "[x]" if d["held"] else "[ ]"
        L.append(f"- {box} **{d['name']}** ({'mandatory' if d['mandatory'] else 'optional'}"
                 + ("" if d["applies"] == "yes" else f"; only if {d['condition_text'] or 'a condition applies'}") + ")")
        for label, key in (("Why", "why"), ("Issued by", "issuer"), ("How to get it", "how"), ("Official link", "url")):
            if d.get(key):
                L.append(f"  - {label}: {d[key]}")
        if d["alternatives"]:
            L.append("  - Accepted alternatives: " + ", ".join(d["alternatives"]))
        L.append("  - Verification: " + ("from the official scheme source" if d["verified"] else "unverified: confirm on the official portal"))
    if not r["documents"]:
        L.append("No document list could be verified for this scheme. Check the official portal before collecting anything.")
    return "\n".join(L) + "\n"
