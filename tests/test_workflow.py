"""End-to-end workflow tests: ranking, checklists, report, compare, hand-off, languages, CLI."""
import datetime as dt
import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import scheme_finder as CLI  # noqa: E402
import sf_report as REP  # noqa: E402
import sf_rules as R  # noqa: E402
from sf_i18n import LANGS, STRINGS  # noqa: E402

FIX = os.path.join(HERE, "fixtures", "synthetic_schemes.json")
SCHEMES = json.load(open(FIX, encoding="utf-8"))["schemes"]
TODAY = dt.date(2026, 11, 27)
STUDENT_PROFILE = {"country": "IN", "state": "Karnataka", "domicile_state": "Karnataka", "age": {"range": [18, 22]},
                   "education_level": "ug", "income_annual": {"range": [0, 200000]}, "category": "general",
                   "goals": ["scholarships_education"], "documents_held": ["marks_card"], "receiving_benefits": []}


def by_id(results):
    return {r["scheme"]["id"]: r for r in results}


class Ranking(unittest.TestCase):
    def setUp(self):
        self.res = REP.assess_all(STUDENT_PROFILE, SCHEMES, TODAY)
        self.ids = by_id(self.res)

    def test_statuses(self):
        self.assertEqual(self.ids["syn-student-grant"]["assessment"]["status"], R.NEEDS_MORE_INFORMATION)  # marks unknown
        self.assertEqual(self.ids["syn-pension-blog"]["assessment"]["status"], R.ELIGIBILITY_UNVERIFIED)

    def test_ranked_by_fit_not_benefit(self):
        self.assertEqual(self.res[0]["scheme"]["id"], "syn-student-grant")
        self.assertTrue(all("rank_reasons" in r and r["rank_reasons"] for r in self.res))

    def test_bad_link_penalised(self):
        self.assertTrue(any("not verified official" in w for w in self.ids["syn-housing-scam"]["rank_reasons"]))

    def test_question_leverage(self):
        q = REP.question_leverage(self.res)
        self.assertIn("marks_percent", [x["field"] for x in q])


class Checklist(unittest.TestCase):
    def test_programme_specific_and_conditional(self):
        res = by_id(REP.assess_all(STUDENT_PROFILE, SCHEMES, TODAY))["syn-student-grant"]
        names = [d["name"] for d in res["documents"]]
        self.assertNotIn("Caste certificate", names)  # general category: condition is NO_MATCH
        self.assertIn("Income certificate", names)
        held = {d["name"]: d["held"] for d in res["documents"]}
        self.assertTrue(held["Previous year marks card"])
        unver = {d["name"]: d["verified"] for d in res["documents"]}
        self.assertFalse(unver["Bank passbook (Aadhaar-seeded account)"])  # no source_url
        md = REP.render_checklist(res)
        self.assertIn("unverified: confirm on the official portal", md)
        self.assertIn("Accepted alternatives: DigiLocker copy", md)

    def test_category_unknown_keeps_conditional_doc_as_maybe(self):
        p = dict(STUDENT_PROFILE)
        p.pop("category")
        res = by_id(REP.assess_all(p, SCHEMES, TODAY))["syn-student-grant"]
        caste = [d for d in res["documents"] if d["name"] == "Caste certificate"][0]
        self.assertEqual(caste["applies"], "maybe")

    def test_document_leverage(self):
        lev = REP.document_leverage(REP.assess_all(STUDENT_PROFILE, SCHEMES, TODAY))
        names = [d["document"] for d in lev]
        self.assertIn("Income certificate", names)
        self.assertNotIn("Previous year marks card", names)  # already held


class Report(unittest.TestCase):
    def setUp(self):
        self.res = REP.assess_all(STUDENT_PROFILE, SCHEMES, TODAY)
        self.md = REP.render_report(STUDENT_PROFILE, self.res)

    def test_sections_present(self):
        for h in ("## Your situation", "## Potentially relevant schemes", "## Recommended next steps", "Official application link",
                  "Last verification date", "Limitations", "Eligibility status"):
            self.assertIn(h, self.md)

    def test_unofficial_link_marked(self):
        self.assertIn("https://pmay-gov-apply.com/form (Not verified. Do not submit details here.)", self.md)

    def test_unsourced_deadline_not_presented_as_fact(self):
        housing = REP.render_scheme(by_id(self.res)["syn-housing-scam"])
        self.assertIn("treat it as unverified", housing)

    def test_no_invented_benefit(self):
        pension = REP.render_scheme(by_id(self.res)["syn-pension-blog"])
        self.assertIn("Benefit:** Could not be verified", pension)

    def test_sensitive_values_not_echoed(self):
        self.assertNotIn("documents_held", self.md)

    def test_compare_and_handoff(self):
        cmp_md = REP.render_compare(self.res)
        self.assertIn("| Scheme | Government | Status |", cmp_md)
        self.assertIn("never converted", cmp_md)
        h = REP.render_handoff(STUDENT_PROFILE, self.res)
        self.assertIn("1930", h)
        self.assertNotIn("Synthetic Old Age Pension (TEST, blog-only)\n- Eligibility status: at least", h)


class Languages(unittest.TestCase):
    def test_every_language_has_every_key(self):
        keys = set(STRINGS["en"])
        for lang in LANGS:
            self.assertEqual(set(STRINGS[lang]), keys, lang)

    def test_status_codes_stay_english(self):
        res = REP.assess_all(STUDENT_PROFILE, SCHEMES, TODAY)
        for lang in LANGS:
            md = REP.render_report(STUDENT_PROFILE, res, lang)
            self.assertIn("`NEEDS_MORE_INFORMATION`", md)
            self.assertIn(STRINGS[lang]["situation"], md)
            self.assertIn("Synthetic Student Grant (TEST)", md)  # names never translated


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = CLI.main(list(args))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def test_validate(self):
        code, out, _ = self.run_cli("validate", "--schemes", FIX, "--today", "2026-11-27")
        self.assertEqual(code, 0)
        self.assertIn("no official source covers eligibility", out)
        self.assertIn("pmay-gov-apply.com/form is suspicious", out)

    def test_report_inline_profile(self):
        code, out, _ = self.run_cli("report", "--profile", json.dumps(STUDENT_PROFILE), "--schemes", FIX, "--today", "2026-11-27", "--lang", "kn")
        self.assertEqual(code, 0)
        self.assertIn("ನಿಮ್ಮ ಪರಿಸ್ಥಿತಿ", out)

    def test_profile_with_aadhaar_refused(self):
        code, _, err = self.run_cli("report", "--profile", '{"aadhaar":"234567890123"}', "--schemes", FIX)
        self.assertEqual(code, 3)
        self.assertIn("privacy", err)

    def test_link_and_scam_exit_codes(self):
        self.assertEqual(self.run_cli("link", "https://scholarships.gov.in")[0], 0)
        self.assertEqual(self.run_cli("link", "https://pmkisan-gov.in")[0], 2)
        self.assertEqual(self.run_cli("scam", "--text", "share OTP now")[0], 2)

    def test_assess_json(self):
        code, out, _ = self.run_cli("assess", "--profile", json.dumps(STUDENT_PROFILE), "--schemes", FIX, "--today", "2026-11-27", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)[0]["id"], "syn-student-grant")


if __name__ == "__main__":
    unittest.main()
