#!/usr/bin/env python3
"""Scheme Finder command line (standard library only, Python 3.8+).

  python scripts/scheme_finder.py validate  --schemes schemes.json
  python scripts/scheme_finder.py check-profile --profile '{"state":"Karnataka","age":19}'
  python scripts/scheme_finder.py report    --profile profile.json --schemes schemes.json [--lang kn] [--out report.md]
  python scripts/scheme_finder.py assess    --profile ... --schemes ... [--json]
  python scripts/scheme_finder.py compare   --profile ... --schemes ... [--ids a,b]
  python scripts/scheme_finder.py checklist --profile ... --schemes ... --id scheme-id [--lang xx]
  python scripts/scheme_finder.py handoff   --profile ... --schemes ... [--lang ta]
  python scripts/scheme_finder.py questions --profile ... --schemes ...
  python scripts/scheme_finder.py link URL [URL ...]      (exit 0 official, 1 third-party, 2 suspicious/invalid)
  python scripts/scheme_finder.py scam --text "..."   (or --file msg.txt)
  python scripts/scheme_finder.py redact --text "..."
  python scripts/scheme_finder.py track add|stage|doc|note|list|ics ...

--profile accepts a file path, inline JSON, or "-" for stdin, so a profile never has to touch disk.
"""

import argparse
import datetime as _dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sf_privacy as P  # noqa: E402
import sf_report as REP  # noqa: E402
import sf_rules as R  # noqa: E402
import sf_scam as SC  # noqa: E402
import sf_sources as S  # noqa: E402
import sf_tracker as T  # noqa: E402
from sf_i18n import LANGS  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _load_json(arg):
    if arg == "-":
        return json.load(sys.stdin)
    if arg.strip().startswith(("{", "[")):
        return json.loads(arg)
    with open(arg, encoding="utf-8") as fh:
        return json.load(fh)


def _schemes(arg):
    data = _load_json(arg)
    return data["schemes"] if isinstance(data, dict) and "schemes" in data else data


def _today(a):
    return _dt.date.fromisoformat(a.today) if getattr(a, "today", None) else _dt.date.today()


def validate_schemes(schemes, today=None):
    """Structural checks plus honesty checks. Returns (errors, warnings)."""
    today = today or _dt.date.today()
    errors, warnings = [], []
    seen = set()
    for i, sc in enumerate(schemes):
        where = sc.get("id") or f"schemes[{i}]"
        for key in ("id", "name", "jurisdiction", "sources"):
            if not sc.get(key):
                errors.append(f"{where}: missing '{key}'")
        if sc.get("id") in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(sc.get("id"))
        try:
            if sc.get("eligibility"):
                R.validate_rule(sc["eligibility"])
            else:
                warnings.append(f"{where}: no eligibility rules captured; it will show as ELIGIBILITY_UNVERIFIED")
            for j, ex in enumerate(sc.get("exclusions") or []):
                R.validate_rule(ex, f"exclusions[{j}]")
        except R.RuleError as e:
            errors.append(f"{where}: {e}")
        for src in sc.get("sources") or []:
            if not src.get("url"):
                errors.append(f"{where}: a source has no url")
                continue
            lvl, c = S.effective_level(src, (sc.get("jurisdiction") or {}).get("country", "IN"))
            if src.get("level") and int(src["level"]) <= 4 and lvl > 4:
                warnings.append(f"{where}: {src['url']} was marked level {src['level']} but is not an official domain; treated as level {lvl}")
            if not (src.get("checked") or src.get("retrieved")):
                warnings.append(f"{where}: source {src['url']} has no 'checked' date; it counts as stale")
        if not S.eligibility_is_authoritative(sc, today):
            warnings.append(f"{where}: no official source covers eligibility")
        for d in sc.get("deadlines") or []:
            if d.get("date") and not (d.get("source_url") and d.get("verified_on")):
                warnings.append(f"{where}: deadline {d['date']} has no source_url/verified_on; it will be shown as unverified")
        app = (sc.get("application") or {}).get("url")
        if app:
            c = S.classify_url(app, (sc.get("jurisdiction") or {}).get("country", "IN"))
            if c["kind"] not in ("official_government", "official_registry"):
                warnings.append(f"{where}: application url {app} is {c['kind']}; it will be flagged as not verified")
        else:
            warnings.append(f"{where}: no official application url captured")
        if not sc.get("documents"):
            warnings.append(f"{where}: no documents captured; the checklist will say none could be verified")
        if not any("documents" in (s.get("covers") or []) for s in sc.get("sources") or []):
            warnings.append(f"{where}: no source 'covers' documents")
        juris = sc.get("jurisdiction") or {}
        if juris.get("level") in ("state", "district", "local") and not juris.get("state"):
            warnings.append(f"{where}: a {juris.get('level')} scheme without jurisdiction.state; residence can't be checked")
        if not sc.get("benefit"):
            warnings.append(f"{where}: no benefit captured; the report will say it could not be verified")
        known = set(R.FIELD_QUESTIONS) | {"confirmations", "documents_held", "goals", "receiving_benefits", "helper_mode", "language", "country"}
        def _leaves(n):
            if "field" in n:
                yield n
            for k in ("all", "any"):
                for c in n.get(k, []):
                    yield from _leaves(c)
            for k in ("not", "if", "then"):
                if k in n:
                    yield from _leaves(n[k])
        trees = [sc.get("eligibility")] + list(sc.get("exclusions") or []) + [c.get("eligibility") for c in sc.get("conflicting_rules") or []]
        for tree in [x for x in trees if x]:
            for lf in _leaves(tree):
                if lf["field"] not in known and not lf.get("ask"):
                    warnings.append(f"{where}: field '{lf['field']}' is not a standard field and has no 'ask'; add an 'ask' question (and use the same name everywhere)")
        main_n = sum(1 for _ in _leaves(sc["eligibility"])) if sc.get("eligibility") else 0
        for c in sc.get("conflicting_rules") or []:
            if c.get("eligibility") and sum(1 for _ in _leaves(c["eligibility"])) < main_n:
                warnings.append(f"{where}: a conflicting_rules version has fewer criteria than the main rules; copy the full tree and change only the disputed criterion")
            try:
                if c.get("eligibility"):
                    R.validate_rule(c["eligibility"], "conflicting_rules")
            except R.RuleError as e:
                errors.append(f"{where}: {e}")
            if not c.get("source"):
                warnings.append(f"{where}: a conflicting rule has no source")
        for d in sc.get("documents") or []:
            if not (d.get("issuer") or d.get("how")):
                warnings.append(f"{where}: document '{d.get('name')}' has no issuer/how; the checklist can't say how to get it")
            if not d.get("source_url"):
                warnings.append(f"{where}: document '{d.get('name')}' has no source_url; it will be marked unverified")
            if d.get("condition"):
                try:
                    R.validate_rule(d["condition"], f"document {d.get('name')}")
                except R.RuleError as e:
                    errors.append(f"{where}: {e}")
    return errors, warnings


def _profile(a):
    prof = _load_json(a.profile) if a.profile else {}
    chk = P.check_profile(prof)
    if not chk["ok"]:
        print("Profile refused (privacy):", file=sys.stderr)
        for e in chk["errors"]:
            print("  -", e, file=sys.stderr)
        sys.exit(3)
    return prof


def _results(a):
    prof = _profile(a)
    schemes = _schemes(a.schemes)
    errs, _ = validate_schemes(schemes, _today(a))
    if errs:
        print("Scheme file has errors; run `validate` first:", file=sys.stderr)
        for e in errs:
            print("  -", e, file=sys.stderr)
        sys.exit(2)
    return prof, REP.assess_all(prof, schemes, _today(a))


def _emit(text, a):
    if getattr(a, "out", None):
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Wrote {a.out}")
    else:
        sys.stdout.write(text)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="scheme_finder", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, profile=True):
        if profile:
            p.add_argument("--profile", help="file, inline JSON or '-' for stdin")
        p.add_argument("--schemes", required=True)
        p.add_argument("--today", help="YYYY-MM-DD (for tests)")
        p.add_argument("--lang", default="en", choices=LANGS)
        p.add_argument("--out")

    v = sub.add_parser("validate"); v.add_argument("--schemes", required=True); v.add_argument("--today")
    cp = sub.add_parser("check-profile"); cp.add_argument("--profile", required=True)
    for name in ("report", "assess", "compare", "checklist", "handoff", "questions"):
        p = sub.add_parser(name); common(p)
        if name == "assess":
            p.add_argument("--json", action="store_true")
        if name == "compare":
            p.add_argument("--ids")
        if name == "checklist":
            p.add_argument("--id", required=True)
        if name == "report":
            p.add_argument("--max", type=int)
    lk = sub.add_parser("link"); lk.add_argument("urls", nargs="+"); lk.add_argument("--country", default="IN")
    for name in ("scam", "redact"):
        p = sub.add_parser(name); p.add_argument("--text"); p.add_argument("--file")
    tr = sub.add_parser("track"); tr.add_argument("action", choices=["add", "stage", "doc", "undoc", "note", "list", "ics"])
    tr.add_argument("--schemes"); tr.add_argument("--id"); tr.add_argument("--value"); tr.add_argument("--dir"); tr.add_argument("--out")

    a = ap.parse_args(argv)

    if a.cmd == "validate":
        errs, warns = validate_schemes(_schemes(a.schemes), _today(a))
        for e in errs:
            print("ERROR  ", e)
        for w in warns:
            print("WARNING", w)
        print(f"{len(errs)} error(s), {len(warns)} warning(s)")
        return 1 if errs else 0
    if a.cmd == "check-profile":
        chk = P.check_profile(_load_json(a.profile))
        print(json.dumps(chk, indent=2, ensure_ascii=False))
        return 0 if chk["ok"] else 3
    if a.cmd in ("report", "assess", "compare", "checklist", "handoff", "questions"):
        prof, res = _results(a)
        if a.cmd == "report":
            _emit(REP.render_report(prof, res, a.lang, max_schemes=a.max), a)
        elif a.cmd == "assess":
            if a.json:
                slim = [{"id": r["scheme"]["id"], "name": r["scheme"].get("name"), "status": r["assessment"]["status"],
                         "score": r["score"], "rank_reasons": r["rank_reasons"], "confidence": r["confidence"]["level"],
                         "questions": r["assessment"]["questions"], "disqualifiers": r["assessment"]["disqualifiers"],
                         "deadlines": r["deadlines"]} for r in res]
                _emit(json.dumps(slim, indent=2, ensure_ascii=False) + "\n", a)
            else:
                _emit("".join(f"{r['score']:>4}  {r['assessment']['status']:<24} {r['scheme'].get('name')}\n" for r in res), a)
        elif a.cmd == "compare":
            if a.ids:
                keep = set(a.ids.split(","))
                res = [r for r in res if r["scheme"]["id"] in keep]
            _emit(REP.render_compare(res, a.lang), a)
        elif a.cmd == "checklist":
            hit = [r for r in res if r["scheme"]["id"] == a.id]
            if not hit:
                print(f"No scheme with id {a.id}", file=sys.stderr)
                return 2
            _emit(REP.render_checklist(hit[0], a.lang), a)
        elif a.cmd == "handoff":
            _emit(REP.render_handoff(prof, res, a.lang), a)
        else:
            ql = REP.question_leverage(res)
            _emit("".join(f"- {q['question']} (settles {q['schemes']})\n" for q in ql) or "No open questions.\n", a)
        return 0
    if a.cmd == "link":
        worst = 0
        for u in a.urls:
            c = S.classify_url(u, a.country)
            print(f"{c['kind'].upper():<20} {u}")
            for r in c["reasons"]:
                print("   -", r)
            print("   official government domain over https:", "yes (enter details only on its application or login page)" if c["safe_to_submit"] else "NO: do not enter personal details")
            worst = max(worst, {"official_government": 0, "official_registry": 0, "third_party": 1}.get(c["kind"], 2))
        return worst
    if a.cmd in ("scam", "redact"):
        text = a.text if a.text is not None else (open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read())
        if a.cmd == "redact":
            print(P.redact(text))
            return 0
        res = SC.check_message(text)
        print(f"Risk: {res['risk']}")
        for f in res["flags"]:
            print("  -", f["reason"])
        print("What to do:")
        for x in res["advice"]:
            print("  -", x)
        return {"LOW": 0, "MEDIUM": 1, "HIGH": 2}[res["risk"]]
    if a.cmd == "track":
        try:
            if a.action == "add":
                sch = {s["id"]: s for s in _schemes(a.schemes)}[a.id]
                it = T.add(sch, a.dir)
                print(f"Tracking {it['name']} ({it['stage']})")
            elif a.action == "stage":
                T.set_stage(a.id, a.value, a.dir); print(f"{a.id}: {a.value}")
            elif a.action in ("doc", "undoc"):
                T.check_doc(a.id, a.value, a.action == "doc", a.dir); print(f"{a.id}: {a.value} {'done' if a.action == 'doc' else 'not done'}")
            elif a.action == "note":
                T.note(a.id, a.value, a.dir); print("Note saved")
            elif a.action == "list":
                print(T.summary(a.dir))
            else:
                ics, n = T.to_ics(a.dir)
                path = a.out or "scheme-deadlines.ics"
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(ics)
                print(f"Wrote {path} with {n} verified deadline(s)")
        except (KeyError, ValueError) as e:
            print(f"Error: {e}", file=sys.stderr)
            return 2
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
