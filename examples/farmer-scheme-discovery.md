# Example: farmer scheme discovery

> **Synthetic example.** Scheme names, rules and links are invented. Real runs use official pages.

**User (Hindi):** मेरे पिताजी के पास 3 एकड़ ज़मीन है, महाराष्ट्र में। कौन सी सरकारी योजनाएँ मिल सकती हैं?

**Skill:** replies in Hindi and asks two things:
- Is the land in his own name?
- Does anyone in the family pay income tax or work in a government job?

It explains these two questions are asked because many farmer schemes exclude such families.

**User:** ज़मीन उनके नाम पर है। कोई टैक्स नहीं भरता, सरकारी नौकरी नहीं।

**Profile:**

```json
{"state": "Maharashtra", "farmer": true, "land_hectares": 1.2, "income_tax_payer": false, "government_employee": false, "goals": ["farmer_assistance"]}
```

3 acres is about 1.2 hectares. The skill says the land figure is approximate.

**Result (excerpt, synthetic):**

```
### Synthetic Farmer Income Support (TEST)
- Eligibility status: `LIKELY_ELIGIBLE`
  - ✅ Holds or cultivates farmland
  - ✅ Up to 2 hectares (TEST)
  - ✅ Exclusion: Family member paid income tax: does not apply
  - ✅ Exclusion: Family member is a government employee: does not apply
- Deadline: Application: scheme existence is verified, but current application availability is unverified.
```

The skill says the scheme runs all year, but it couldn't confirm that registrations are open now.
It suggests checking the registration page or the nearest CSC.

**Alternatives** researched from the state agriculture department:
- equipment and micro-irrigation subsidies on the state portal
- crop insurance, with its seasonal enrolment window shown with the verified date, or "could not be verified"
