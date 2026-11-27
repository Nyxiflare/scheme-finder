"""Eligibility engine tests (synthetic data only)."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import sf_rules as R  # noqa: E402

SCHEMES = {s["id"]: s for s in json.load(open(os.path.join(HERE, "fixtures", "synthetic_schemes.json"), encoding="utf-8"))["schemes"]}
STUDENT = SCHEMES["syn-student-grant"]


def status(scheme, profile, auth=True):
    return R.assess(scheme, profile, auth)["status"]


class TriState(unittest.TestCase):
    def test_unknown_never_becomes_eligible(self):
        self.assertEqual(status(STUDENT, {}), R.NEEDS_MORE_INFORMATION)

    def test_missing_one_field_is_not_a_match(self):
        p = {"domicile_state": "Karnataka", "income_annual": 100000, "education_level": "UG"}
        a = R.assess(STUDENT, p)
        self.assertEqual(a["status"], R.NEEDS_MORE_INFORMATION)
        self.assertIn("marks_percent", [q["field"] for q in a["questions"]])

    def test_all_known_and_matching(self):
        p = {"domicile_state": "karnataka", "income_annual": {"range": [0, 200000]}, "education_level": "ug",
             "marks_percent": 72, "receiving_benefits": []}
        self.assertEqual(status(STUDENT, p), R.LIKELY_ELIGIBLE)

    def test_mandatory_condition_fails(self):
        p = {"domicile_state": "Kerala", "income_annual": 100000, "education_level": "ug", "marks_percent": 80}
        a = R.assess(STUDENT, p)
        self.assertEqual(a["status"], R.LIKELY_INELIGIBLE)
        self.assertIn("Karnataka domicile", a["disqualifiers"])

    def test_known_failure_beats_unknowns(self):
        self.assertEqual(status(STUDENT, {"domicile_state": "Kerala"}), R.LIKELY_INELIGIBLE)

    def test_exclusion_is_respected(self):
        p = {"domicile_state": "Karnataka", "income_annual": 100000, "education_level": "pg", "marks_percent": 65,
             "receiving_benefits": ["state_scholarship"]}
        a = R.assess(STUDENT, p)
        self.assertEqual(a["status"], R.LIKELY_INELIGIBLE)
        self.assertTrue(any("Exclusion" in d for d in a["disqualifiers"]))

    def test_unknown_exclusion_blocks_likely_eligible(self):
        farmer = SCHEMES["syn-farmer-support"]
        a = R.assess(farmer, {"farmer": True, "land_hectares": 1})
        self.assertEqual(a["status"], R.NEEDS_MORE_INFORMATION)
        self.assertEqual({q["field"] for q in a["questions"]}, {"income_tax_payer", "government_employee"})
        a = R.assess(farmer, {"farmer": True, "land_hectares": 1, "income_tax_payer": False, "government_employee": False})
        self.assertEqual(a["status"], R.LIKELY_ELIGIBLE)


class Ranges(unittest.TestCase):
    leaf = {"field": "income_annual", "op": "lt", "value": 250000}

    def test_range_entirely_below(self):
        self.assertEqual(R.eval_leaf(self.leaf, {"income_annual": {"range": [0, 200000]}}), R.MATCH)

    def test_range_straddles_threshold_is_unknown(self):
        self.assertEqual(R.eval_leaf(self.leaf, {"income_annual": {"range": [200000, 300000]}}), R.UNKNOWN)

    def test_range_entirely_above(self):
        self.assertEqual(R.eval_leaf(self.leaf, {"income_annual": {"range": [300000, None]}}), R.NO_MATCH)

    def test_open_upper_end_unknown(self):
        self.assertEqual(R.eval_leaf(self.leaf, {"income_annual": {"range": [100000, None]}}), R.UNKNOWN)

    def test_boundary_lt_vs_lte(self):
        self.assertEqual(R.eval_leaf(self.leaf, {"income_annual": 250000}), R.NO_MATCH)
        self.assertEqual(R.eval_leaf(dict(self.leaf, op="lte"), {"income_annual": 250000}), R.MATCH)

    def test_between(self):
        leaf = {"field": "age", "op": "between", "value": [18, 25]}
        self.assertEqual(R.eval_leaf(leaf, {"age": {"range": [18, 20]}}), R.MATCH)
        self.assertEqual(R.eval_leaf(leaf, {"age": {"range": [24, 30]}}), R.UNKNOWN)
        self.assertEqual(R.eval_leaf(leaf, {"age": 40}), R.NO_MATCH)

    def test_unknown_words(self):
        for v in (None, "", "unknown", "Don't know"):
            self.assertEqual(R.eval_leaf(self.leaf, {"income_annual": v}), R.UNKNOWN)

    def test_text_for_numeric_is_unknown(self):
        self.assertEqual(R.eval_leaf(self.leaf, {"income_annual": "low"}), R.UNKNOWN)


class Logic(unittest.TestCase):
    def test_alternative_conditions(self):
        pension = SCHEMES["syn-pension-blog"]
        rule = pension["eligibility"]
        self.assertEqual(R.evaluate(rule, {"age": 65, "income_annual": 500000, "ration_card": "bpl"})[0], R.MATCH)
        self.assertEqual(R.evaluate(rule, {"age": 65, "income_annual": 500000, "ration_card": "apl"})[0], R.NO_MATCH)
        res, _, unk, _ = R.evaluate(rule, {"age": 65, "income_annual": 500000})
        self.assertEqual(res, R.UNKNOWN)
        self.assertEqual([u["field"] for u in unk], ["ration_card"])

    def test_satisfied_alternative_drops_irrelevant_questions(self):
        rule = {"any": [{"field": "a", "op": "is_true"}, {"field": "b", "op": "is_true"}]}
        res, _, unk, _ = R.evaluate(rule, {"a": True})
        self.assertEqual((res, unk), (R.MATCH, []))

    def test_conditional_requirement(self):
        rule = {"if": {"field": "category", "op": "in", "value": ["sc", "st"]},
                "then": {"field": "caste_certificate", "op": "is_true"}}
        self.assertEqual(R.evaluate(rule, {"category": "general"})[0], R.MATCH)
        self.assertEqual(R.evaluate(rule, {"category": "sc", "caste_certificate": False})[0], R.NO_MATCH)
        self.assertEqual(R.evaluate(rule, {"category": "sc"})[0], R.UNKNOWN)
        self.assertEqual(R.evaluate(rule, {})[0], R.UNKNOWN)

    def test_not(self):
        rule = {"not": {"field": "government_employee", "op": "is_true", "label": "Government employee"}}
        res, _, _, fail = R.evaluate(rule, {"government_employee": True})
        self.assertEqual(res, R.NO_MATCH)
        self.assertTrue(fail[0]["label"].startswith("Not allowed"))
        self.assertEqual(R.evaluate(rule, {})[0], R.UNKNOWN)

    def test_conditional_leaf_gives_conditionally_eligible(self):
        d = SCHEMES["syn-disability-skill"]
        a = R.assess(d, {"disability": True, "disability_percent": {"range": [40, 60]}})
        self.assertEqual(a["status"], R.CONDITIONALLY_ELIGIBLE)
        self.assertEqual(a["questions"], [])
        self.assertTrue(a["conditions_to_meet"])

    def test_list_ops(self):
        self.assertEqual(R.eval_leaf({"field": "x", "op": "any_of", "value": ["a", "b"]}, {"x": ["B", "c"]}), R.MATCH)
        self.assertEqual(R.eval_leaf({"field": "x", "op": "lacks", "value": "a"}, {"x": ["b"]}), R.MATCH)


class Honesty(unittest.TestCase):
    def test_unofficial_source_is_unverified_even_if_matching(self):
        pension = SCHEMES["syn-pension-blog"]
        a = R.assess(pension, {"age": 70, "income_annual": 50000}, authoritative_eligibility_source=False)
        self.assertEqual(a["status"], R.ELIGIBILITY_UNVERIFIED)

    def test_no_rules_is_unverified(self):
        self.assertEqual(status({"id": "x"}, {"age": 30}), R.ELIGIBILITY_UNVERIFIED)

    def test_computed_match_is_never_officially_confirmed(self):
        p = {"domicile_state": "Karnataka", "income_annual": 1, "education_level": "ug", "marks_percent": 99, "receiving_benefits": []}
        self.assertNotEqual(status(STUDENT, p), R.OFFICIALLY_CONFIRMED)

    def test_official_confirmation_needs_official_process(self):
        p = {"confirmations": {"syn-student-grant": {"by": "friend_said_so", "date": "2026-11-01"}}}
        self.assertNotEqual(status(STUDENT, p), R.OFFICIALLY_CONFIRMED)
        p = {"confirmations": {"syn-student-grant": {"by": "sanction_order", "date": "2026-11-01"}}}
        self.assertEqual(status(STUDENT, p), R.OFFICIALLY_CONFIRMED)


class Validation(unittest.TestCase):
    def test_bad_rules(self):
        for bad in ({"field": "age", "op": "approx", "value": 1}, {"all": []}, {"field": "age", "op": "between", "value": 5},
                    {"if": {"field": "a", "op": "is_true"}}, {"foo": 1}, {"field": "a", "op": "in", "value": "x"}):
            with self.assertRaises(R.RuleError):
                R.validate_rule(bad)

    def test_fixture_rules_are_valid(self):
        for s in SCHEMES.values():
            R.validate_rule(s["eligibility"])


if __name__ == "__main__":
    unittest.main()
