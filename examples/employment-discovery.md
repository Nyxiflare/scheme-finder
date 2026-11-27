# Example: job seeker plus a scam check

> **Synthetic example.**

**User (Telugu):** నాకు ఉద్యోగం లేదు, ITI చేశాను. ఏదైనా scheme ఉందా? ఈ మెసేజ్ కూడా వచ్చింది: "Govt Job Scheme! Pay Rs 999 registration fee and share OTP. Apply at http://govt-jobs-yojana.online within 24 hours"

(Translation: "I don't have a job and I've done ITI. Is there any scheme? I also got this message…")

**Skill (scam check first):**

```bash
python scripts/scheme_finder.py scam --text "Govt Job Scheme! Pay Rs 999 registration fee and share OTP. Apply at http://govt-jobs-yojana.online within 24 hours"
```

```
Risk: HIGH
  - Asks for an OTP. No government scheme ever needs your OTP over a call, SMS or chat.
  - Asks you to pay a fee, charge or deposit to receive a benefit or scholarship.
  - Pressure to act immediately.
  - Suspicious link govt-jobs-yojana.online: Looks like a government site (gov, yojana) but is not on an official government domain. Not encrypted (http, not https)...
```

The skill explains the red flags in Telugu. It tells the user not to pay or share the OTP, and to
report the message at 1930 or cybercrime.gov.in.

**Then discovery:**
- asks about age range, state, trade, and whether they want an apprenticeship, a job, training or self-employment
- researches Apprenticeship India, National Career Service, Skill India Digital and the state skill mission, opening each official page
- presents results with stipend and age rules as published
