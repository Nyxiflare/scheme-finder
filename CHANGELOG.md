# Changelog

## 1.1.0 (2026-11-27)

Fixes from two live end-to-end runs on official portals (a Karnataka scholarship case and a Tamil Nadu widow pension case).

**Eligibility engine**
- A "not yet" answer to something the person can still do (OTR number, bank account) stays a condition to meet. It no longer makes them ineligible.
- Either/or rules are shown grouped ("One of these is enough"). A failed group gives one clear reason. "Why relevant" no longer claims an unknown branch is met.
- State schemes check residence automatically.
- `conflicting_rules`: when official versions disagree on the outcome, the result becomes `NEEDS_MORE_INFORMATION` with an "Official sources disagree" note.
- `mutually_exclusive_with`: the report warns that two schemes can't be held together and asks the family to choose before applying.

**Sources and ranking**
- Sources can record the page's own `published` date. A page last updated more than a year ago counts as stale.
- Ranking penalises a missing application link (−10), thin or unofficial information (−15) and source conflicts (−5).
- The benefit line always shows the published amount.
- An empty deadline list no longer prints a fake "Application:" prefix.

**Scam checks and links**
- Scam checks now catch unsolicited "approved" or "sanctioned" messages and fee words in Tamil, Malayalam, Telugu and Kannada.
- They also advise comparing a claimed amount against the official amount.
- `link` accepts bare SMS domains, and its wording now says "official domain" instead of "safe".

**Languages and output**
- Reports, checklists and hand-offs are now fully translated.
- The hand-off shows the status code, deadlines as DD-MM-YYYY, the open questions and the "can't be held together" warnings.
- `limitations` and `unresolved` are shown separately.

**Validate and data**
- Sensitive rules (`"sensitive": true`, plus caste and sub-category fields) are always offered as optional.
- `validate` now warns about missing benefits, documents with no issuer, non-standard field names without an `ask`, and partial conflict versions.
- Registry: added cra.tn.gov.in and nsap.dord.gov.in.
- Docs: destitute and priority-ration-card cautions, label-splitting rules, JavaScript-loaded pages, inferring profile facts.
- 95 tests.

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
