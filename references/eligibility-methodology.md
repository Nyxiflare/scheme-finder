# Eligibility methodology

Scheme Finder never decides eligibility "by feel". Each published rule becomes a criterion, and
the engine (`scripts/sf_rules.py`) evaluates it against what the person has told you.

## Three values per criterion

| Value | Meaning |
|---|---|
| `MATCH` | What we know satisfies the rule (for example, a range of 0–2 lakh against "below 2.5 lakh") |
| `NO_MATCH` | What we know breaks the rule |
| `UNKNOWN` | Not known, or the known range straddles the threshold (1–3 lakh against "below 2.5 lakh") |

How they combine:
- **`all`** (required conditions): any `NO_MATCH` → `NO_MATCH`; otherwise any `UNKNOWN` → `UNKNOWN`; otherwise `MATCH`.
- **`any`** (alternative conditions): any `MATCH` → `MATCH`; otherwise any `UNKNOWN` → `UNKNOWN`; otherwise `NO_MATCH`.
- **`not`**: inverts `MATCH` and `NO_MATCH`; `UNKNOWN` stays `UNKNOWN`.
- **`if` → `then`** (conditional requirement): if the condition fails, the requirement doesn't apply (`MATCH`). If the condition holds, the requirement decides. If the condition is unknown, the result is `MATCH` only when the requirement is already met.
- **Exclusions** are a separate list, for example "no family member is an income-tax payer". If any exclusion matches, the person is `LIKELY_INELIGIBLE`. If an exclusion is unknown, it blocks `LIKELY_ELIGIBLE`.

Only the unknowns that could still change the result become questions. Once one alternative has
matched, the others are not asked about.

## The six result states

| State | When |
|---|---|
| `LIKELY_ELIGIBLE` | Every required rule matches and no exclusion is unknown |
| `CONDITIONALLY_ELIGIBLE` | The only open items are things the person *can do*: criteria marked `"conditional": true` (enrol in a course, open a bank account, register on Udyam) |
| `NEEDS_MORE_INFORMATION` | Some rule can't be decided yet. The questions that would decide it are listed |
| `LIKELY_INELIGIBLE` | A known fact breaks a required rule, or an exclusion applies. The failing rule is shown |
| `ELIGIBILITY_UNVERIFIED` | No rules were captured, or they come only from a level 6–7 source |
| `OFFICIALLY_CONFIRMED` | Only when the user reports an official confirmation (`official_portal`, `department_letter`, `sanction_order`, `official_helpline`) with a date. A computed match never produces this state |

## Writing rules from an official page

1. **One criterion per published condition**, and label it in the scheme's own words: "Annual family income from all sources not exceeding ₹2,50,000".
2. **Use the threshold exactly as published.** Watch "less than" against "not exceeding" (`lt` vs `lte`), and whose income counts: the applicant's, the parent's, or the family's.
3. **Alternatives become `any`**, for example "BPL card holder OR income below X".
4. **Conditional requirements become `if`/`then`**, for example "if applying under a reserved category, a caste certificate is needed".
5. **Mark things the applicant can still do as `"conditional": true`** (get an NSP OTR number, open an
   Aadhaar-seeded account, enrol in a course). A "not yet" answer keeps them as a condition to meet; it never
   makes the person ineligible. Mark questions about caste, sub-category, disability, religion and similar
   topics `"sensitive": true`, so they are always shown as optional.
6. **Use exclusions for "not eligible if …" lists.**
7. **Add an `"ask"` question when the field is scheme-specific**, for example "Is the course approved by AICTE?".
8. **Put criteria you can't express as data in `limitations`.** Don't drop them.
9. **Label only what the rule tests.** If a page says "destitute widow", split it into two
   criteria (`marital_status eq widowed` and the destitution test, or an `unresolved` note). Never label
   the widowhood check "must be a destitute widow", because the report would then show ✅ for a part that
   was never tested.
10. **When official sources disagree** (for example a district page says ages 40–59 and the state portal
    says 40+), keep the stricter or more recent version in `eligibility` and put each other version in
    `conflicting_rules` with its `source` and a short `note`. The engine evaluates every version. If they
    give different results, the status becomes `NEEDS_MORE_INFORMATION` and the report says "Official
    sources disagree", so nobody quietly picks the friendlier rule.
11. **Residence is automatic for state schemes.** If `jurisdiction.level` is state, district or local and
    the rules don't already test `state` or `domicile_state`, the engine adds "Lives in <state>". Add an
    explicit `domicile_state` rule when the scheme requires domicile rather than current residence.
12. **Never fill in a threshold from memory.** If the page doesn't state it, leave the criterion out and add it to `unresolved`.

## Field conventions

- **Income:** `income_annual` is the family's yearly income in rupees. If the scheme uses
  monthly income, convert the threshold and note it in the label.
- **Ranges:** `{"range": [lo, hi]}`, inclusive. Use `null` for an open end.
- **Text:** compared case-insensitively. Use consistent lower-case codes: `ug`, `pg`,
  `class_9_10`, `class_11_12`, `diploma`, `phd`; `rural`, `urban`; `sc`, `st`, `obc`, `ews`,
  `general`.
- **Lists:** use `has`/`lacks`/`any_of` for list fields such as `receiving_benefits` and `documents_held`.
- **Ops:** `lt`, `lte`, `gt`, `gte`, `between`, `eq`, `ne`, `in`, `not_in`, `has`, `lacks`,
  `any_of`, `is_true`, `is_false`.

## Ranking

Ranking is never by popularity or by benefit size; in-kind and cash benefits can't be compared fairly. The score is:

| Factor | Points |
|---|---|
| Base, by status | CONFIRMED 100, LIKELY 90, CONDITIONAL 70, NEEDS_INFO 50, UNVERIFIED 30, INELIGIBLE 0 |
| In a category the person asked about | +10 |
| Scheme from the person's own state | +5 |
| Deadline within 14 days | +8 |
| Applications open | +4 |
| Application window closed | −30 |
| Information confidence | HIGH +10, MEDIUM +5 |
| Mandatory documents already held | up to +6 |
| Very long document list | −3 |
| Application link not verified, or none found | −10 |
| Information confidence LOW (thin or unofficial) | −15 |
| Official sources disagree | −5 |

The report prints this breakdown for every scheme, so the order can always be explained.
