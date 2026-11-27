# Data model

V1 needs **no database**. The agent researches live and writes one `schemes.json` per session.
That file holds public scheme facts only and never any personal data. The person's profile is passed
inline to the script and isn't saved.

## `schemes.json` (what the scripts read)

```jsonc
{
  "schemes": [{
    "id": "ka-example-scholarship",              // stable slug
    "name": "Name exactly as published",
    "scheme_code": "optional official identifier",
    "jurisdiction": {"level": "central|state|district|local", "state": "Karnataka", "country": "IN"},
    "department": "…", "ministry": "…",
    "categories": ["scholarships_education"],       // taxonomy below
    "permanent": true,                               // ongoing programme (vs one-off call)
    "benefit": {"type": "monetary|in_kind|service|insurance|loan|interest_subsidy|subsidy|fee_waiver",
                "amount_text": "as published", "frequency": "yearly", "duration": "…",
                "summary": "plain words", "source_url": "https://…"},
    "sources": [{"url": "https://…", "level": 1, "title": "…", "checked": "YYYY-MM-DD",
                 "published": "YYYY-MM-DD",   // the page's own "last updated" date, if shown; >365 days old = stale
                 "covers": ["eligibility", "documents", "deadline", "benefit", "application"]}],
    "eligibility": { "all": [ {"field": "income_annual", "op": "lte", "value": 250000,
                               "label": "published wording", "source": "https://…"} ] },
    "exclusions": [ {"field": "income_tax_payer", "op": "is_true", "label": "…"} ],
    "conflicting_rules": [ {"source": "https://…", "note": "district page, 2021",
                            "eligibility": { … }, "exclusions": [ … ]} ],   // other official versions
    "documents": [{"name": "Income certificate", "key": "income_certificate", "mandatory": true,
                   "condition": null, "condition_text": null, "why": "…", "issuer": "…",
                   "how": "…", "url": "https://…", "alternatives": ["…"], "source_url": "https://…"}],
    "deadlines": [{"kind": "application|registration|document_submission|verification|renewal",
                   "date": "YYYY-MM-DD", "rolling": false, "source_url": "https://…", "verified_on": "YYYY-MM-DD"}],
    "application": {"url": "https://…", "mode": "online|offline|both", "steps": ["…"], "offline_where": "…"},
    "renewal": "as published",
    "mutually_exclusive_with": [{"scheme": "Other scheme name", "note": "guideline clause"}],  // can't be held together
    "why_relevant": "optional override",
    "limitations": ["published limits, e.g. 'only for the first two children'"],
    "unresolved": ["things you couldn't settle, e.g. 'percentile cut-off not published'"],
    "alternatives": ["Other scheme names (verified)"]
  }]
}
```

`python scripts/scheme_finder.py validate --schemes schemes.json` catches:
- malformed rules and duplicate ids
- sources without a date
- "official" levels claimed for unofficial hosts
- deadlines without a source
- suspicious application links
- documents without a source

## Profile (in memory only)

The profile holds ranges and yes/no answers, for example:

```json
{
  "country": "IN",
  "state": "Karnataka",
  "age": {"range": [18, 22]},
  "income_annual": {"range": [0, 250000]},
  "education_level": "ug",
  "goals": ["scholarships_education"],
  "documents_held": ["marks_card"],
  "helper_mode": true
}
```

`check-profile` rejects identity numbers, bank details, OTPs, passwords and contact details.
See `privacy.md`.

### Field names

Use the names in `FIELD_QUESTIONS` (`scripts/sf_rules.py`) where they fit. For a scheme-specific field, give
the leaf an `"ask"` question, and use exactly the same name in every scheme and in the profile; a misspelled
field stays unknown forever. `validate` warns about non-standard fields that have no `ask`. Common student
extras: `seat_type`, `study_mode` (regular/distance/evening), `year_repeater`, `has_nsp_otr`,
`board_percentile`, `hostel_resident`, `distance_km_from_college`.

### Standard codes for `receiving_benefits`

Use the scheme `id` of another record in the same file, or one of: `old_age_pension`,
`widow_pension`, `disability_pension`, `state_scholarship`, `central_scholarship`, `farmer_income_support`,
`housing_assistance`, `health_cover`, `food_grain_scheme`. Then a rule such as
`{"field": "receiving_benefits", "op": "lacks", "value": "old_age_pension"}` expresses "not already receiving".

## Category taxonomy (extensible)

| Group | Category codes |
|---|---|
| Education | `scholarships_education`, `student_financial_assistance`, `school_college_programmes` |
| Work and skills | `employment`, `skill_development`, `self_employment` |
| Business | `entrepreneurship`, `startup_support`, `business_subsidies` |
| Farming and rural | `agriculture`, `farmer_assistance`, `rural_development` |
| Housing | `housing`, `rental_housing_support` |
| Health | `healthcare`, `medical_assistance` |
| Disability | `disability_assistance` |
| Older people and families | `pensions`, `senior_citizen_support`, `widow_family_assistance`, `child_welfare` |
| Women | `women`, `maternity_assistance` |
| Welfare and subsidies | `social_welfare`, `food_assistance`, `utility_subsidies`, `electricity_subsidies`, `transport_assistance` |
| Urban and community | `urban_welfare`, `minority_welfare`, `community_welfare`, `tribal_welfare` |
| Finance, insurance and disasters | `financial_inclusion`, `government_insurance`, `disaster_assistance` |
| Anything else | `other_entitlements` |

To add a category, add its code here and a section in `category-workflows.md`.

## Future database entities (not built in V1)

When a maintained dataset is worth it, use these tables. Each one maps to a part of the JSON above.

| Entity | Key fields | Maps from |
|---|---|---|
| Scheme | id, name, scheme_code, permanent, categories | top level |
| SchemeVariant | scheme_id, variant (state edition, year, category), overrides | per-state or per-year versions |
| SchemeCategory | code, parent, label_i18n | taxonomy |
| GovernmentJurisdiction | country, level, state, district | `jurisdiction` |
| GovernmentDepartment | id, name, ministry, jurisdiction_id, website | department, ministry |
| EligibilityRule | scheme_id, kind (eligibility, exclusion), tree JSON, version | `eligibility`, `exclusions` |
| EligibilityCriterion | rule_id, field, op, value, label, conditional, source_id | leaves |
| Benefit | scheme_id, type, amount_text, frequency, duration, source_id | `benefit` |
| RequiredDocument | scheme_id, name, key, mandatory, condition, issuer, alternatives, source_id | `documents` |
| ApplicationProcedure | scheme_id, url, mode, steps, offline_where | `application` |
| ApplicationDeadline | scheme_id, kind, date, rolling, source_id, verified_on | `deadlines` |
| OfficialSource | id, url, level, title, publisher | `sources` |
| VerificationRecord | source_id, checked_on, http_status, content_hash, checker | `checked` dates |
| SchemeApplicationStatus | tracker_item_id, stage, date | `sf_tracker` history |
| UserProfile | ephemeral; never persisted by default | in-memory profile |
| DiscoverySession | id, created, country, scheme_ids, no personal data | one run |

`VerificationRecord.content_hash` lets a re-check job detect when an official page changed, and
re-queue the scheme for review.
