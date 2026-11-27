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
            deadlines = [S.deadline_status({"kind": None}, today, sc.get("permanent", False))]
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
        elif not link:
            score -= 10
            why.append("no official application link found (-10)")
        if conf["level"] == "LOW":
            score -= 15
            why.append("thin or unofficial information (-15)")
        if a.get("source_conflict"):
            score -= 5
            why.append("official sources disagree (-5)")
        out.append({"scheme": sc, "assessment": a, "confidence": conf, "deadlines": deadlines,
                    "link": link, "documents": docs, "score": score, "rank_reasons": why})
    out.sort(key=lambda x: (-x["score"], x["scheme"].get("name", "")))
    return out


SENSITIVE_FIELDS = {"disability", "disability_percent", "category", "minority", "gender", "marital_status",
                    "pregnant_or_lactating", "religion", "caste", "caste_category", "social_category",
                    "obc_subcategory", "caste_subcategory", "community", "tribe"}


def why_relevant(r, lang="en"):
    sc = r["scheme"]
    if sc.get("why_relevant"):
        return sc["why_relevant"]
    met = [row["label"] for row in r["assessment"]["breakdown"] if row["result"] == R.MATCH and not row.get("exclusion")
           and row.get("group_result", R.MATCH) == R.MATCH]
    bits = []
    if met:
        bits.append(t("you_meet", lang) + ": " + ", ".join(met))
    if "matches what you asked for (+10)" in r["rank_reasons"]:
        bits.append(t("asked_category", lang))
    if not bits:
        bits.append("found while researching your situation; none of its rules are confirmed for you yet")
    text = "; ".join(bits)
    return text[:1].upper() + text[1:] + "."


def question_leverage(results):
    """Questions ranked by how many still-open schemes they would settle."""
    c, text, sens = Counter(), {}, set(SENSITIVE_FIELDS)
    for r in results:
        if r["assessment"]["status"] in (R.NEEDS_MORE_INFORMATION,):
            for q in r["assessment"]["questions"]:
                c[q["field"]] += 1
                text.setdefault(q["field"], q["question"])
                if q.get("sensitive"):
                    sens.add(q["field"])
    return [{"field": f, "question": text[f], "schemes": n, "sensitive": f in sens}
            for f, n in sorted(c.items(), key=lambda kv: (kv[0] in sens, -kv[1]))]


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
    gov = _gov(juris.get("level"), lang)
    if juris.get("state"):
        gov += f" ({juris['state']})"
    ben = sc.get("benefit") or {}
    lines = [f"### {sc.get('name', sc.get('id'))}", ""]
    lines.append(f"- **{t('government', lang)}:** {gov}")
    lines.append(f"- **{t('department', lang)}:** {sc.get('department') or t('not_found', lang)}")
    if ben:
        btxt = " (".join(x for x in (ben.get("amount_text"), ben.get("summary")) if x) + (")" if ben.get("amount_text") and ben.get("summary") else "") or t("not_found", lang)
        kind = ben.get("type")
        lines.append(f"- **{t('benefit', lang)}:** {btxt}" + (f" ({kind}, {ben['frequency']})" if kind and ben.get("frequency") else (f" ({kind})" if kind else "")) +
                     ("" if ben.get("source_url") else f" [{t('not_found', lang)}]"))
    else:
        lines.append(f"- **{t('benefit', lang)}:** {t('not_found', lang)}")
    lines.append(f"- **{t('status', lang)}:** `{a['status']}`: {t(a['status'], lang)}")
    lines.append(f"- **{t('assessment', lang)}:**")
    last_group = None
    for row in a["breakdown"]:
        if row.get("exclusion"):
            mark = {"MATCH": "❌", "NO_MATCH": "✅", "UNKNOWN": "❔"}[row["result"]]
            word = {"MATCH": t("excl_yes", lang), "NO_MATCH": t("excl_no", lang), "UNKNOWN": t("UNKNOWN", lang)}[row["result"]]
            lines.append(f"  - {mark} {row['label']}: {word}")
            continue
        if row.get("group"):
            if row["group"] != last_group:
                gm = {"MATCH": "✅", "NO_MATCH": "❌", "UNKNOWN": "❔"}[row["group_result"]]
                lines.append(f"  - {gm} {t('one_of', lang)}:")
                last_group = row["group"]
            mark = {"MATCH": "✅", "NO_MATCH": "✖", "UNKNOWN": "❔"}[row["result"]]
            lines.append(f"    - {mark} {row['label']}: {t(row['result'], lang)}")
            continue
        last_group = None
        mark = {"MATCH": "✅", "NO_MATCH": "❌", "UNKNOWN": "❔"}[row["result"]]
        extra = f" ({t('condition_to_meet', lang)})" if row["conditional"] and row["result"] == "UNKNOWN" else ""
        lines.append(f"  - {mark} {row['label']}: {t(row['result'], lang)}{extra}")
    if not a["breakdown"]:
        lines.append(f"  - {t('not_found', lang)}")
    for n in a["notes"]:
        lines.append(f"  - ⚠️ {n}")
    if a["questions"]:
        lines.append(f"  - {t('to_settle', lang)}: " + " / ".join(q["question"] for q in a["questions"]))
    if a["conditions_to_meet"]:
        lines.append(f"  - {t('conditions_to_meet', lang)}: " + "; ".join(a["conditions_to_meet"]))
    lines.append(f"- **{t('why', lang)}:** " + why_relevant(r, lang))
    lines.append(f"- **{t('ranking', lang)}:** score {r['score']} = " + "; ".join(r["rank_reasons"]))
    lines.append(f"- **{t('documents', lang)}:**")
    for d in r["documents"]:
        box = "[x]" if d["held"] else "[ ]"
        tag = (t("mandatory", lang) if d["mandatory"] else t("optional", lang)) + ("" if d["applies"] == "yes" else f", {t('only_if', lang)}: {d['condition_text'] or '…'}")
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
    for mx in sc.get("mutually_exclusive_with") or []:
        lines.append(f"- ⚠️ **{t('not_with', lang)}:** {mx.get('scheme', mx) if isinstance(mx, dict) else mx}"
                     + (f" ({mx['note']})" if isinstance(mx, dict) and mx.get("note") else ""))
    lim = list(sc.get("limitations") or [])
    lines.append(f"- **{t('limitations', lang)}:** " + ("; ".join(lim) if lim else "none recorded"))
    if sc.get("unresolved"):
        lines.append(f"- **{t('unresolved', lang)}:** " + "; ".join(sc["unresolved"]))
    return "\n".join(lines)


def render_report(profile, results, lang="en", situation=None, max_schemes=None):
    main = [r for r in results if r["assessment"]["status"] != R.LIKELY_INELIGIBLE]
    out_ = [r for r in results if r["assessment"]["status"] == R.LIKELY_INELIGIBLE]
    if max_schemes:
        main = main[:max_schemes]
    L = [f"# {t('title', lang)}", "", f"> {t('disclaimer', lang)}", "", f"## {t('situation', lang)}", ""]
    L.append(situation or _situation(profile, lang))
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
            L.append(f"   - {q['question']} ({t('settles', lang)}: {q['schemes']}" + (f"; {t('optional', lang)}" if q["sensitive"] else "") + ")")
    if dl:
        L.append(f"{step}. {t('doc_leverage', lang)}:")
        step += 1
        for d in dl[:5]:
            L.append(f"   - {d['document']} ({t('needed_by', lang)}: {d['schemes']})")
    clashes = []
    for r in main:
        for mx in r["scheme"].get("mutually_exclusive_with") or []:
            other = mx.get("scheme") if isinstance(mx, dict) else mx
            pair = tuple(sorted([r["scheme"]["name"], other]))
            if pair not in clashes:
                clashes.append(pair)
    if clashes:
        L.append(f"{step}. {t('choose_between', lang)}: " + "; ".join(f"{a} / {b}" for a, b in clashes))
        step += 1
    L.append(f"{step}. {t('apply_warning', lang)}")
    if out_:
        L += ["", f"## {t('ineligible', lang)}", ""]
        for r in out_:
            why = "; ".join(r["assessment"]["disqualifiers"]) or "see breakdown"
            L.append(f"- {r['scheme']['name']}: {why}")
    shown = {r["scheme"].get("name", "").lower() for r in main}
    alt_lines = []
    for r in out_ + main:
        alts = [a for a in (r["scheme"].get("alternatives") or []) if a.lower() not in shown]
        if alts:
            alt_lines.append(f"- {t('instead_of', lang)} {r['scheme']['name']}: " + "; ".join(alts))
    if alt_lines or out_:
        L += ["", f"## {t('alternatives', lang)}", ""]
        L += alt_lines or ["- Not researched yet: ask the skill to look for alternatives to the schemes above."]
    return "\n".join(L) + "\n"


SITUATION_FIELDS = [("state", "f_state"), ("area", "f_area"), ("age", "f_age"), ("education_level", "f_education"),
                    ("occupation", "f_occupation"), ("employment_status", "f_work"), ("income_annual", "f_income"),
                    ("farmer", "f_farmer"), ("business_owner", "f_business"), ("domicile_state", "f_domicile"),
                    ("institution_type", "f_institution"), ("marks_percent", "f_marks")]
CODE_WORDS = {"ug": "UG (degree)", "pg": "PG (postgraduate)", "class_9_10": "Class 9–10", "class_11_12": "Class 11–12 / PUC",
              "diploma": "Diploma", "phd": "PhD", "rural": "rural", "urban": "urban"}


def _gov(level, lang):
    return {"central": t("central", lang), "state": t("state_lbl", lang), "local": t("local", lang),
            "district": t("local", lang)}.get(level, level or "?")


def _fmt(v, lang="en"):
    if isinstance(v, dict) and "range" in v:
        lo, hi = v["range"]
        if lo is None:
            return f"up to {hi:,}"
        if hi is None:
            return f"{lo:,} or more"
        return f"{lo:,}–{hi:,}"
    if isinstance(v, bool):
        return t("yes", lang) if v else t("no", lang)
    return CODE_WORDS.get(str(v).lower(), str(v))


def _situation(profile, lang="en"):
    parts = [f"- {t(key, lang)}: {_fmt(profile[k], lang)}" for k, key in SITUATION_FIELDS if profile.get(k) not in (None, "", "unknown")]
    if profile.get("helper_mode"):
        parts.append(f"- {t('helper_note', lang)}")
    return "\n".join(parts) or "- …"


def render_compare(results, lang="en"):
    cols = ["Scheme", "Government", "Status", "Benefit", "Type", "Frequency", "Deadline", "Mandatory docs", "Official portal", "Confidence"]
    L = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in results:
        sc, ben = r["scheme"], r["scheme"].get("benefit") or {}
        juris = sc.get("jurisdiction") or {}
        portal = "verified" if r["link"] and r["link"]["kind"] in SAFE_KINDS else "not verified"
        L.append("| " + " | ".join([
            sc.get("name", ""), _gov(juris.get("level"), lang), r["assessment"]["status"],
            (ben.get("amount_text") or ben.get("summary") or "not verified").replace("|", "/"),
            ben.get("type") or "not verified", ben.get("frequency") or "not verified",
            "; ".join(d["state"] for d in r["deadlines"]),
            str(sum(1 for d in r["documents"] if d["mandatory"] and d["applies"] == "yes")),
            portal, r["confidence"]["level"]]) + " |")
    L.append("")
    L.append("Monetary and non-monetary benefits are shown as published; in-kind benefits are never converted to an invented cash value.")
    return "\n".join(L) + "\n"


def _dmy(iso):
    y, m, d = iso.split("-")
    return f"{d}-{m}-{y}"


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
        L.append(f"- {t('status', lang)}: `{a['status']}`: {t(a['status'], lang)}")
        need = [d["name"] for d in r["documents"] if d["mandatory"] and d["applies"] == "yes" and not d["held"]]
        if need:
            L.append(f"- {t('documents', lang)}: " + ", ".join(need))
        dates = [d for d in sc.get("deadlines") or [] if d.get("date") and d.get("source_url") and d.get("verified_on")]
        if dates:
            L.append(f"- {t('deadline', lang)}: " + "; ".join(f"{d.get('kind', 'application').replace('_', ' ')} {_dmy(d['date'])}" for d in dates))
        else:
            L.append(f"- {t('deadline', lang)}: {t('not_found', lang)}")
        if a["questions"]:
            L.append(f"- {t('to_settle', lang)}: " + " / ".join(q["question"] for q in a["questions"]))
        if a["conditions_to_meet"]:
            L.append(f"- {t('conditions_to_meet', lang)}: " + "; ".join(a["conditions_to_meet"]))
        for mx in sc.get("mutually_exclusive_with") or []:
            L.append(f"- ⚠️ {t('not_with', lang)}: {mx.get('scheme', mx) if isinstance(mx, dict) else mx}")
        L.append(f"- {t('apply_link', lang)}: {_link_line(app, r['link'], lang)}")
        L.append("")
    L.append(t("handoff_footer", lang))
    return "\n".join(L) + "\n"


def render_checklist(r, lang="en"):
    sc = r["scheme"]
    L = [f"# {t('documents', lang)}: {sc.get('name')}", ""]
    for d in r["documents"]:
        box = "[x]" if d["held"] else "[ ]"
        L.append(f"- {box} **{d['name']}** ({t('mandatory', lang) if d['mandatory'] else t('optional', lang)}"
                 + ("" if d["applies"] == "yes" else f"; {t('only_if', lang)}: {d['condition_text'] or '…'}") + ")")
        for label, key in (("Why", "why"), (t("issued_by", lang), "issuer"), (t("how_get", lang), "how"), (t("link", lang), "url")):
            if d.get(key):
                L.append(f"  - {label}: {d[key]}")
        if d["alternatives"]:
            L.append(f"  - {t('alternatives_ok', lang)}: " + ", ".join(d["alternatives"]))
        L.append(f"  - {t('verification', lang)}: " + (t("verif_official", lang) if d["verified"] else t("verif_unverified", lang)))
    if not r["documents"]:
        L.append("No document list could be verified for this scheme. Check the official portal before collecting anything.")
    return "\n".join(L) + "\n"
