# Example: housing, with a fake application link caught

> **Synthetic example.**

**User (Malayalam):** വീട് വയ്ക്കാൻ സഹായം കിട്ടുമോ? ഞങ്ങൾ കൊച്ചിയിൽ വാടകയ്ക്കാണ്. (Can we get help to build a house? We rent in Kochi.)

**Skill:** asks whether anyone in the family owns a pucca house anywhere in India, and the rough income range. It explains that most housing schemes exclude families who already own one.

**User:** ഇല്ല. വരുമാനം 3 ലക്ഷത്തിൽ താഴെ. (No. Income under 3 lakh.)

**Research:** one candidate's "apply" link from a forwarded message pointed to `pmay-gov-apply.com`.

```bash
python scripts/scheme_finder.py link https://pmay-gov-apply.com/form
```

```
SUSPICIOUS           https://pmay-gov-apply.com/form
   - Looks like a government site (gov, pmay) but is not on an official government domain.
   safe to enter personal details: NO
```

**Result (excerpt, synthetic):**

```
### Synthetic Housing Help (TEST, bad link)
- Eligibility status: `LIKELY_ELIGIBLE`
  - ✅ No pucca house owned by the family
- Deadline: Application: a date (2027-01-15) was seen but it has no official source and check date, so treat it as unverified.
- Official application link: https://pmay-gov-apply.com/form (Not verified. Do not submit details here.)
- Information confidence: LOW
```

What the skill says:
- "Don't use that link."
- "The real urban housing portal is pmay-urban.gov.in. I'll check the current scheme there."
- It also checks the state housing scheme on Kerala's official pages, and the urban local body's role in applications.
