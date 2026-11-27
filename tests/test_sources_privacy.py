"""Source verification, link safety, scam and privacy tests."""
import datetime as dt
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import sf_privacy as P  # noqa: E402
import sf_scam as SC  # noqa: E402
import sf_sources as S  # noqa: E402
import sf_tracker as T  # noqa: E402

TODAY = dt.date(2026, 11, 27)


class Links(unittest.TestCase):
    def kind(self, u, country="IN"):
        return S.classify_url(u, country)["kind"]

    def test_official_domains(self):
        for u in ("https://scholarships.gov.in", "https://pmkisan.gov.in/x", "https://edistrict.delhigovt.nic.in", "https://www.india.gov.in"):
            self.assertEqual(self.kind(u), "official_government", u)
            self.assertTrue(S.classify_url(u)["safe_to_submit"])

    def test_registry_official_non_gov(self):
        self.assertEqual(self.kind("https://www.jansamarth.in/home"), "official_registry")

    def test_lookalikes(self):
        for u in ("https://pmkisan-gov.in", "https://pmkisan.gov.in.verify-now.com", "https://gov-in-scholarship.online",
                  "https://ayushmancard-apply.com", "https://sarkariyojana.xyz/apply"):
            self.assertEqual(self.kind(u), "suspicious", u)

    def test_shortener_ip_punycode_apk_free_host(self):
        for u in ("https://bit.ly/abc", "http://192.168.1.4/form", "https://xn--pmkisn-9ua.com",
                  "https://scholarships.gov.in/app.apk", "https://kisanhelp.blogspot.com", "https://mysite.wixsite.com/a"):
            self.assertEqual(self.kind(u), "suspicious", u)

    def test_http_official_not_safe_to_submit(self):
        c = S.classify_url("http://scholarships.gov.in")
        self.assertEqual(c["kind"], "official_government")
        self.assertFalse(c["safe_to_submit"])

    def test_third_party(self):
        self.assertEqual(self.kind("https://www.thehindu.com/news"), "third_party")
        self.assertFalse(S.classify_url("https://www.thehindu.com/news")["safe_to_submit"])

    def test_invalid(self):
        self.assertEqual(self.kind("javascript:alert(1)"), "invalid")
        self.assertEqual(self.kind("not a url"), "invalid")

    def test_other_countries(self):
        self.assertEqual(self.kind("https://www.benefits.gov", "US"), "official_government")
        self.assertEqual(self.kind("https://www.gov.uk/browse/benefits", "GB"), "official_government")
        self.assertEqual(self.kind("https://www.canada.ca/en/services/benefits.html", "CA"), "official_government")


class SourceLevels(unittest.TestCase):
    def test_declared_official_on_blog_is_downgraded(self):
        lvl, _ = S.effective_level({"url": "https://yojana-updates.example.com", "level": 1})
        self.assertGreaterEqual(lvl, 6)

    def test_blog_cannot_settle_eligibility(self):
        sc = {"sources": [{"url": "https://news.example.com/x", "level": 1, "checked": "2026-11-20", "covers": ["eligibility"]}]}
        self.assertFalse(S.eligibility_is_authoritative(sc, TODAY))

    def test_official_settles_and_dates_recorded(self):
        sc = {"sources": [{"url": "https://x.gov.in/a", "level": 2, "checked": "2026-11-20", "covers": ["eligibility", "documents", "application"]}]}
        self.assertTrue(S.eligibility_is_authoritative(sc, TODAY))
        best = S.best_source(sc, "eligibility", TODAY)
        self.assertEqual(best["checked"], "2026-11-20")
        self.assertEqual(S.info_confidence(sc, TODAY)["level"], "HIGH")

    def test_undated_source_is_stale(self):
        sc = {"sources": [{"url": "https://x.gov.in/a", "level": 2, "covers": ["eligibility", "documents", "application"]}]}
        self.assertTrue(S.best_source(sc, "eligibility", TODAY)["stale"])
        self.assertEqual(S.info_confidence(sc, TODAY)["level"], "MEDIUM")

    def test_missing_topics_low_confidence(self):
        sc = {"sources": [{"url": "https://x.gov.in/a", "level": 2, "checked": "2026-11-20", "covers": ["eligibility"]}]}
        self.assertEqual(S.info_confidence(sc, TODAY)["level"], "LOW")


class Deadlines(unittest.TestCase):
    def test_no_date(self):
        self.assertEqual(S.deadline_status({}, TODAY)["text"], "Application deadline could not be verified.")

    def test_permanent_scheme_no_window(self):
        txt = S.deadline_status({"kind": "application"}, TODAY, scheme_permanent=True)["text"]
        self.assertIn("scheme existence is verified, but current application availability is unverified", txt)

    def test_unsourced_date_is_unverified(self):
        r = S.deadline_status({"date": "2027-01-15"}, TODAY)
        self.assertEqual(r["state"], "UNVERIFIED")

    def test_closed_soon_open_stale(self):
        base = {"source_url": "https://x.gov.in", "verified_on": "2026-11-20"}
        self.assertEqual(S.deadline_status(dict(base, date="2026-11-01"), TODAY)["state"], "CLOSED")
        self.assertEqual(S.deadline_status(dict(base, date="2026-12-05"), TODAY)["state"], "CLOSING_SOON")
        self.assertEqual(S.deadline_status(dict(base, date="2027-03-01"), TODAY)["state"], "OPEN")
        self.assertEqual(S.deadline_status(dict(base, date="2027-03-01", verified_on="2026-08-01"), TODAY)["state"], "STALE")

    def test_kinds_are_distinguished(self):
        base = {"source_url": "https://x.gov.in", "verified_on": "2026-11-20", "date": "2027-03-01"}
        self.assertTrue(S.deadline_status(dict(base, kind="renewal"), TODAY)["text"].startswith("Renewal"))
        self.assertTrue(S.deadline_status(dict(base, kind="document_submission"), TODAY)["text"].startswith("Document submission"))

    def test_rolling(self):
        r = S.deadline_status({"rolling": True, "source_url": "https://x.gov.in", "verified_on": "2026-11-20"}, TODAY)
        self.assertEqual(r["state"], "ROLLING")


class Scam(unittest.TestCase):
    def test_classic_scam(self):
        msg = ("Congratulations! You are selected for PM Scholarship Rs 50000. Pay Rs 499 registration fee "
               "and share OTP to verify. Apply now at http://pm-scholarship-gov.online within 24 hours")
        r = SC.check_message(msg)
        self.assertEqual(r["risk"], "HIGH")
        reasons = " ".join(f["reason"] for f in r["flags"])
        for word in ("OTP", "fee", "Suspicious link", "immediately"):
            self.assertIn(word, reasons)

    def test_apk_and_screen_share(self):
        self.assertEqual(SC.check_message("Download kisan-help.apk and install AnyDesk")["risk"], "HIGH")

    def test_hindi_otp(self):
        self.assertEqual(SC.check_message("अपना ओटीपी बताइए")["risk"], "HIGH")

    def test_official_notice_low(self):
        r = SC.check_message("Applications for the scholarship are open. Apply at https://scholarships.gov.in")
        self.assertEqual(r["risk"], "LOW")
        self.assertIn("doesn't prove", r["advice"][0])


class Privacy(unittest.TestCase):
    def test_detects_ids(self):
        txt = "My aadhaar 2345 6789 0123, PAN ABCDE1234F, a/c no 123456789012, IFSC SBIN0001234, OTP is 482913, call 9876543210"
        kinds = {h["type"] for h in P.find_sensitive(txt)}
        for k in ("aadhaar", "pan", "bank_account", "ifsc", "otp", "phone"):
            self.assertIn(k, kinds)

    def test_redact(self):
        out = P.redact("Aadhaar 234567890123 and PAN ABCDE1234F")
        self.assertNotIn("234567890123", out)
        self.assertNotIn("ABCDE1234F", out)
        self.assertIn("[REDACTED-aadhaar]", out)

    def test_income_numbers_not_flagged(self):
        self.assertEqual(P.find_sensitive("Family income is about 250000 a year, age 19, 72%"), [])

    def test_profile_rejects_forbidden_fields(self):
        r = P.check_profile({"state": "Karnataka", "aadhaar": "234567890123", "otp": "1234"})
        self.assertFalse(r["ok"])
        self.assertEqual(len([e for e in r["errors"] if "never needed" in e]), 2)

    def test_profile_rejects_hidden_ids_in_values(self):
        self.assertFalse(P.check_profile({"notes": "pan ABCDE1234F"})["ok"])
        self.assertFalse(P.check_profile({"x": 123456789012})["ok"])

    def test_clean_profile_ok_with_range_hint(self):
        r = P.check_profile({"state": "Karnataka", "age": {"range": [18, 22]}, "income_annual": 200000})
        self.assertTrue(r["ok"])
        self.assertTrue(r["warnings"])

    def test_tracker_refuses_sensitive_notes(self):
        with tempfile.TemporaryDirectory() as d:
            T.add({"id": "syn", "name": "Synthetic (TEST)", "documents": [{"name": "Income certificate"}]}, d, TODAY)
            with self.assertRaises(ValueError):
                T.note("syn", "Aadhaar 234567890123", d)
            T.note("syn", "Income certificate applied at taluk office", d)
            self.assertIn("Synthetic", T.summary(d))

    def test_ics_only_verified_deadlines(self):
        with tempfile.TemporaryDirectory() as d:
            T.add({"id": "syn", "name": "Synthetic (TEST)", "deadlines": [
                {"kind": "application", "date": "2026-12-31", "source_url": "https://x.gov.in", "verified_on": "2026-11-20"},
                {"kind": "renewal", "date": "2027-06-30"}]}, d, TODAY)
            ics, n = T.to_ics(d)
            self.assertEqual(n, 1)
            self.assertIn("DTSTART;VALUE=DATE:20261231", ics)
            self.assertNotIn("20270630", ics)


if __name__ == "__main__":
    unittest.main()
