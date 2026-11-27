# Example: student scholarship discovery (helper mode)

> **Synthetic example.** The scheme names, rules and links below are invented to show the workflow.
> In a real session every fact comes from an official page opened during the session.

**User (Kannada/English mix):** ನನ್ನ ತಮ್ಮ BCom first year, Mysuru. Any scholarship?

**Skill:** asks three questions, in the user's mix:
1. Is your brother a Karnataka domicile?
2. Roughly what is the family's yearly income? A range is fine.
3. What percentage did he get in 2nd PUC?

It adds that he can say whether he already gets any scholarship, and that category-specific
schemes can be checked too if he wants (optional).

**User:** Yes Karnataka. Income around 1.5 to 2 lakh. 74%. No other scholarship.

**Skill (research):**
- opens the state scholarship portal and the National Scholarship Portal (NSP)
- opens each candidate scheme's guidelines page
- writes `schemes.json` with each rule, document and deadline, its source URL and today's date

**Skill (assess):**

```bash
python scripts/scheme_finder.py report --profile '{"state":"Karnataka","domicile_state":"Karnataka","education_level":"ug","income_annual":{"range":[150000,200000]},"marks_percent":74,"receiving_benefits":[],"goals":["scholarships_education"],"helper_mode":true}' --schemes schemes.json --lang kn
```

**Result (excerpt, synthetic):**

```
### Synthetic Student Grant (TEST)
- ಸರ್ಕಾರ: State (Karnataka)
- ಅರ್ಹತೆಯ ಸ್ಥಿತಿ: `LIKELY_ELIGIBLE`: ನಿಮ್ಮ ಉತ್ತರಗಳು ಪ್ರಕಟಿತ ನಿಯಮಗಳನ್ನು ಪೂರೈಸುವಂತೆ ಕಾಣುತ್ತವೆ
  - ✅ Karnataka domicile
  - ✅ Family income below 2,50,000 a year
  - ✅ Studying UG or PG
  - ✅ At least 60% in the last exam
  - ✅ Exclusion: Already receives another state scholarship: ಅನ್ವಯಿಸುವುದಿಲ್ಲ (does not apply)
- ಅಗತ್ಯ ದಾಖಲೆಗಳು:
  - [ ] Income certificate (mandatory)
  - [ ] Caste certificate (mandatory, only if applying under a reserved category)
  - [ ] Previous year marks card (mandatory)
  - [ ] Bank passbook (Aadhaar-seeded account) (mandatory, could not be verified)
- ಕೊನೆಯ ದಿನಾಂಕ: Application deadline 2026-12-31 (checked 2026-11-20).
- ಅಧಿಕೃತ ಅರ್ಜಿ ಲಿಂಕ್: https://synthetic-scholarship.karnataka.gov.in/apply
```

(The caste certificate stays as "only if" because the category wasn't asked; it only matters if he applies under a reserved category.)

**Next steps the skill gives:**
1. Apply for the income certificate first, because it takes the longest.
2. Check that the bank account is Aadhaar-seeded.
3. After submitting, the college must verify the application, so tell the scholarship section.

The skill then offers `handoff --lang kn`, a one-page summary for the brother.
