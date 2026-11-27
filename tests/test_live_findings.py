"""Regression tests for problems found in live end-to-end runs (synthetic data only)."""
import datetime as dt
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import sf_report as REP  # noqa: E402
import sf_rules as R  # noqa: E402
import sf_scam as SC  # noqa: E402
import sf_sources as S  # noqa: E402

TODAY = dt.date(2026, 11, 27)
OFFICIAL = {"url": "https://synthetic-pension.tn.gov.in/x", "level": 2, "checked": "2026-11-27",
            "covers": ["eligibility", "documents", "application", "benefit"]}


def scheme(**kw):
    base = {"id": "s", "name": "Synthetic (TEST)", "jurisdiction": {"level": "central", "country": "IN"},
            "sources": [OFFICIAL], "eligibility": {"field": "age", "op": "gte", "value": 60, "label": "60+"}}
    base.update(kw)
    return base


class RankingHonesty(unittest.TestCase):
    def test_thin_record_does_not_outrank_well_sourced_one(self):
        thin = scheme(id="thin", sources=[{"url": "https://news.example.com", "level": 6, "checked": "2026-11-27", "covers": ["eligibility"]},
                                          {"url": "https://x.gov.in/faq", "level": 2, "checked": "2026-11-27", "covers": ["eligibility"]}],
                      categories=["pensions"])
        solid = scheme(id="solid", application={"url": "https://www.tnesevai.tn.gov.in/"},
                       documents=[{"name": "Photo", "source_url": OFFICIAL["url"], "issuer": "self"}])
        res = REP.assess_all({"age": 67, "goals": ["pensions"]}, [thin, solid], TODAY)
        self.assertEqual(res[0]["scheme"]["id"], "solid")
        self.assertTrue(any("no official application link" in w for w in res[1]["rank_reasons"]))

    def test_benefit_line_keeps_published_amount(self):
        sc = scheme(benefit={"type": "monetary", "amount_text": "Rs.1,200 per month", "summary": "state + central share", "source_url": OFFICIAL["url"]})
        md = REP.render_scheme(REP.assess_all({"age": 67}, [sc], TODAY)[0])
        self.assertIn("Rs.1,200 per month", md)
        self.assertIn("state + central share", md)

    def test_no_deadline_line_has_no_fake_kind(self):
        r = REP.assess_all({"age": 67}, [scheme(permanent=True)], TODAY)[0]
        self.assertTrue(r["deadlines"][0]["text"].startswith("Scheme existence is verified"))


class Residence(unittest.TestCase):
    def test_state_scheme_checks_residence(self):
        sc = scheme(jurisdiction={"level": "state", "state": "Tamil Nadu", "country": "IN"})
        self.assertEqual(R.assess(sc, {"age": 67, "state": "Karnataka"})["status"], R.LIKELY_INELIGIBLE)
        self.assertEqual(R.assess(sc, {"age": 67, "state": "tamil nadu"})["status"], R.LIKELY_ELIGIBLE)
        self.assertEqual(R.assess(sc, {"age": 67})["status"], R.NEEDS_MORE_INFORMATION)

    def test_explicit_domicile_rule_not_duplicated(self):
        sc = scheme(jurisdiction={"level": "state", "state": "Tamil Nadu"},
                    eligibility={"field": "domicile_state", "op": "eq", "value": "Tamil Nadu"})
        self.assertEqual(R.assess(sc, {"domicile_state": "Tamil Nadu", "state": "Karnataka"})["status"], R.LIKELY_ELIGIBLE)


class Conflicts(unittest.TestCase):
    def test_disagreeing_official_rules_are_not_resolved_silently(self):
        sc = scheme(eligibility={"field": "age", "op": "between", "value": [40, 79], "label": "40-79 (portal)"},
                    conflicting_rules=[{"source": "https://district.nic.in/x", "note": "district page (2021)",
                                        "eligibility": {"field": "age", "op": "between", "value": [40, 59], "label": "40-59"}}])
        a = R.assess(sc, {"age": 67})
        self.assertEqual(a["status"], R.NEEDS_MORE_INFORMATION)
        self.assertTrue(a.get("source_conflict"))
        self.assertTrue(any("Official sources disagree" in n for n in a["notes"]))

    def test_agreeing_versions_keep_status(self):
        sc = scheme(conflicting_rules=[{"source": "x", "eligibility": {"field": "age", "op": "gte", "value": 65}}])
        self.assertEqual(R.assess(sc, {"age": 70})["status"], R.LIKELY_ELIGIBLE)

    def test_all_versions_ineligible(self):
        sc = scheme(conflicting_rules=[{"source": "x", "eligibility": {"field": "age", "op": "gte", "value": 65}}])
        self.assertEqual(R.assess(sc, {"age": 50})["status"], R.LIKELY_INELIGIBLE)


class PageDates(unittest.TestCase):
    def test_old_official_page_is_stale(self):
        sc = {"sources": [dict(OFFICIAL, published="2021-10-02")]}
        conf = S.info_confidence(sc, TODAY)
        self.assertEqual(conf["level"], "MEDIUM")
        self.assertTrue(any("2021-10-02" in w for w in conf["why"]))


class ScamGaps(unittest.TestCase):
    def test_unsolicited_approval(self):
        r = SC.check_message("TN Govt Pension Scheme: your pension of Rs 3000 approved.")
        self.assertIn("approved", " ".join(f["reason"] for f in r["flags"]))

    def test_indian_language_fee_words(self):
        for msg in ("ரூ.200 கட்டணம் செலுத்தி பெறவும்", "₹200 ಶುಲ್ಕ ಪಾವತಿಸಿ", "రూ.200 రుసుము చెల్లించండి", "200 രൂപ ഫീസ് അടയ്ക്കുക"):
            self.assertEqual(SC.check_message(msg)["risk"], "HIGH", msg)

    def test_bare_sms_domain_is_classified(self):
        self.assertEqual(S.classify_url("tnpension-gov.in/pay")["kind"], "suspicious")
        self.assertEqual(S.classify_url("scholarships.gov.in")["kind"], "official_government")


CATEGORY_RULE = {"all": [
    {"field": "domicile_state", "op": "eq", "value": "Karnataka"},
    {"any": [
        {"all": [{"field": "obc_subcategory", "op": "eq", "value": "cat_1", "label": "Category-1", "sensitive": True, "ask": "Which category?"},
                 {"field": "income_annual", "op": "lte", "value": 250000, "label": "Cat-1 income up to 2.5 lakh"}]},
        {"all": [{"field": "obc_subcategory", "op": "in", "value": ["2a", "3a", "3b"], "label": "Category 2A/3A/3B", "sensitive": True, "ask": "Which category?"},
                 {"field": "income_annual", "op": "lte", "value": 100000, "label": "2A/3A/3B income up to 1 lakh"}]}]},
    {"field": "has_nsp_otr", "op": "is_true", "label": "Has an NSP OTR number", "conditional": True}]}


class StudentRun(unittest.TestCase):
    def sc(self, **kw):
        return scheme(eligibility=CATEGORY_RULE, jurisdiction={"level": "state", "state": "Karnataka"}, **kw)

    def test_not_yet_done_condition_is_not_a_disqualifier(self):
        a = R.assess(self.sc(), {"domicile_state": "Karnataka", "obc_subcategory": "cat_1", "income_annual": 180000, "has_nsp_otr": False})
        self.assertEqual(a["status"], R.CONDITIONALLY_ELIGIBLE)
        self.assertIn("Has an NSP OTR number", a["conditions_to_meet"])

    def test_either_or_failure_gives_one_reason(self):
        a = R.assess(self.sc(), {"domicile_state": "Karnataka", "obc_subcategory": "3b", "income_annual": 180000})
        self.assertEqual(a["status"], R.LIKELY_INELIGIBLE)
        self.assertEqual(len(a["disqualifiers"]), 1)
        self.assertTrue(a["disqualifiers"][0].startswith("None of these applies"))

    def test_unknown_branch_not_claimed_as_met(self):
        res = REP.assess_all({"domicile_state": "Karnataka", "income_annual": 180000}, [self.sc()], TODAY)
        why = REP.why_relevant(res[0])
        self.assertNotIn("Cat-1 income", why)
        md = REP.render_scheme(res[0])
        self.assertIn("One of these is enough", md)

    def test_sensitive_leaf_questions_are_optional(self):
        res = REP.assess_all({"domicile_state": "Karnataka", "income_annual": 180000}, [self.sc()], TODAY)
        q = {x["field"]: x for x in REP.question_leverage(res)}
        self.assertTrue(q["obc_subcategory"]["sensitive"])

    def test_mutually_exclusive_warning_and_handoff_dates(self):
        a = self.sc(id="a", name="Scheme A (TEST)", mutually_exclusive_with=[{"scheme": "Scheme B (TEST)", "note": "guideline 4.2"}],
                    deadlines=[{"kind": "application", "date": "2026-11-30", "source_url": OFFICIAL["url"], "verified_on": "2026-11-27"}])
        res = REP.assess_all({"domicile_state": "Karnataka", "obc_subcategory": "cat_1", "income_annual": 1, "has_nsp_otr": True}, [a], TODAY)
        md = REP.render_report({}, res)
        self.assertIn("Can't be held together with", md)
        self.assertIn("Choose before applying", md)
        h = REP.render_handoff({}, res)
        self.assertIn("30-11-2026", h)
        self.assertNotIn("day(s) left", h)


if __name__ == "__main__":
    unittest.main()
