# Changelog

## 1.0.0 (2026-11-27)

First release.

**The skill**
- Workflow for discovery, research, structuring, assessment, gap closing, checklists, links, alternatives, hand-off and tracking.
- Three-valued eligibility engine (`all`/`any`/`not`/`if`→`then`, exclusions, conditional criteria, ranges). It asks only the questions that can still change a result.
- Six result states. `OFFICIALLY_CONFIRMED` comes only from a user-reported official process.

**Sources and links**
- Source hierarchy (levels 1–7). An "official" level claimed for an unofficial host is downgraded.
- Information confidence (HIGH, MEDIUM, LOW) and stale-data thresholds.
- Deadline handling: none, unsourced, closed, closing soon, rolling and stale, with deadline kinds kept separate.
- Link classifier: official domains for 7 countries, a portal registry, and detection of look-alikes, shorteners, IP addresses, punycode, `.apk` files and free hosts.

**Safety and privacy**
- Scam checker for OTP, PIN, fee, APK and screen-share requests, guarantees, urgency, agents, QR codes and suspicious links, including some Indian-language keywords.
- Privacy guard that detects and redacts Aadhaar, VID, PAN, IFSC, voter ID, passport, account, UPI, OTP, password, card, phone and email data, and rejects such fields in profiles.

**Reports and tracking**
- Report, compare, checklist, hand-off and question-leverage outputs.
- Ranking with an explanation for every scheme.
- Six languages: en, hi, ta, ml, te, kn.
- Opt-in tracker that refuses sensitive data, plus an `.ics` export of verified deadlines only.

**Data and tests**
- Portal registry of 32 official portals, checked 2026-11-27.
- 9 reference guides, 6 examples and 78 tests.
